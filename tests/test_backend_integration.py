import os
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg import sql
from psycopg.rows import dict_row

from src.backend.db import database
from src.backend.main import app
from src.backend.security import password_hash


@pytest.fixture
def client():
    dsn = os.environ.get("MAS_TEST_DATABASE_URL")
    if not dsn:
        pytest.skip("Set MAS_TEST_DATABASE_URL to run PostgreSQL integration tests")
    schema = "mas_test_" + uuid4().hex
    with psycopg.connect(dsn, autocommit=True) as connection:
        connection.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))

    def test_connection():
        with psycopg.connect(dsn, row_factory=dict_row, options=f"-c search_path={schema} -c timezone=UTC") as connection:
            yield connection

    try:
        with psycopg.connect(dsn, options=f"-c search_path={schema}") as connection:
            ddl = Path(__file__).resolve().parents[1] / "src" / "backend" / "schema.sql"
            connection.execute(ddl.read_text(encoding="utf-8"))
            for identifier, role in [("coord", "coordinator"), ("s1", "student"), ("s2", "student"), ("a", "supervisor"), ("b", "supervisor")]:
                connection.execute("INSERT INTO mas_accounts VALUES (%s, %s, %s, %s, %s)",
                                   (identifier, identifier, role, identifier, password_hash("test-password-123")))
        app.dependency_overrides[database] = test_connection
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(database, None)
        with psycopg.connect(dsn, autocommit=True) as connection:
            connection.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema)))


def test_cycle_from_proposals_to_publication(client, monkeypatch):
    def login(identity):
        response = client.post("/api/v1/auth/login", json={"username": identity, "password": "test-password-123"})
        assert response.status_code == 200, response.text
        return {"Authorization": "Bearer " + response.json()["access_token"]}

    coordinator, student, second, supervisor, zero = [login(value) for value in ("coord", "s1", "s2", "a", "b")]
    assert client.get("/api/v1/auth/me", headers=coordinator).json()["id"] == "coord"
    assert client.get("/api/v1/cycles/current").status_code == 401
    cycle = client.post("/api/v1/cycles", headers=coordinator,
                        json={"name": "Demo", "preference_deadline": (datetime.now(UTC) + timedelta(days=1)).isoformat(), "time_zone": "UTC"})
    assert cycle.status_code == 201, cycle.text
    base = "/api/v1/cycles/" + cycle.json()["id"]
    assert len(client.get("/api/v1/accounts?role=student", headers=coordinator).json()["items"]) == 2
    assert client.get("/api/v1/accounts", headers=student).status_code == 403
    for identity in ("s1", "s2", "a", "b"):
        assert client.post(base + "/enrollments", headers=coordinator, json={"account_id": identity}).status_code == 201
    assert client.post(base + "/enrollments", headers=coordinator, json={"account_id": "s1"}).status_code == 409
    assert len(client.get(base + "/enrollments", headers=coordinator).json()["items"]) == 4
    for headers, identity, capacity in [(supervisor, "a", 1), (zero, "b", 0)]:
        profile = {"research_areas": ["machine learning"], "publications_text": "Text classification", "proposed_capacity": capacity}
        assert client.put(base + "/supervisor-profile/me", headers=headers, json=profile).status_code == 200
        assert client.put(base + f"/supervisors/{identity}/capacity", headers=coordinator, json={"capacity": capacity}).status_code == 200
    assert len(client.get(base + "/supervisor-capacities", headers=coordinator).json()["items"]) == 2
    proposal = {"title": "Machine learning for texts", "abstract": "Semantic text analysis and classification. " * 4, "keywords": ["machine learning"]}
    for headers in (student, second):
        assert client.put(base + "/proposal/me", headers=headers, json=proposal).status_code == 200
        assert client.post(base + "/proposal/me/submit", headers=headers).status_code == 200
        response = client.put(base + "/preferences/me", headers=headers, json={"supervisor_ids": ["a"]})
        assert response.status_code == 200, response.text
    accepted = client.get(base + "/preferences/me", headers=student).json()
    assert client.put(base + "/preferences/me", headers=student, json={"supervisor_ids": ["b"]}).status_code == 422
    assert client.get(base + "/preferences/me", headers=student).json() == accepted
    assert client.get(base + "/recommendations/me", headers=student).json()["items"][0]["supervisor"]["id"] == "a"
    assert client.post(base + "/ranking-policy", headers=coordinator, json={"topic_weight": 0.6, "preference_weight": 0.4}).status_code == 201
    snapshot = client.post(base + "/snapshots", headers=coordinator)
    assert snapshot.status_code == 201
    snapshot_id = snapshot.json()["snapshot_id"]
    assert client.put(base + "/preferences/me", headers=student, json={"supervisor_ids": ["a"]}).status_code == 409
    response = client.post(base + "/runs", headers=coordinator)
    assert response.status_code == 202, response.text
    run = response.json()
    assert run["summary"]["assigned"] == 1
    assert run["summary"]["unmatched"] == 1
    assert client.post(base + "/runs", headers=coordinator).json()["run_id"] == run["run_id"]
    path = base + "/runs/" + run["run_id"]
    assert client.get(path, headers=student).status_code == 403
    assert client.get(base + "/result/me", headers=student).status_code == 409
    assert client.get(base + "/runs/current", headers=coordinator).json()["run_id"] == run["run_id"]
    original_snapshot = client.get(base + f"/snapshots/{snapshot_id}", headers=coordinator).json()
    assert client.post(base + "/reopen", headers=student).status_code == 403
    assert client.post(base + "/reopen", headers=coordinator).json()["status"] == "open"
    assert client.get(base + "/runs/current", headers=coordinator).status_code == 404
    assert client.post(path + "/publish", headers=coordinator).status_code == 409
    assert client.put(base + "/supervisors/a/capacity", headers=coordinator, json={"capacity": 2}).status_code == 200
    second_snapshot = client.post(base + "/snapshots", headers=coordinator).json()["snapshot_id"]
    assert second_snapshot != snapshot_id
    assert client.get(base + f"/snapshots/{snapshot_id}", headers=coordinator).json() == original_snapshot
    history = client.get(base + "/snapshots", headers=coordinator).json()["items"]
    assert [row["active"] for row in history] == [True, False]
    assert client.post(path + "/publish", headers=coordinator).status_code == 409
    from src.backend import pipeline
    real_run_matching = pipeline.run_matching

    def broken_match(_inputs):
        raise RuntimeError("Injected solver failure")

    monkeypatch.setattr(pipeline, "run_matching", broken_match)
    failed = client.post(base + "/runs", headers=coordinator).json()
    assert failed["status"] == "failed" and "summary" not in failed
    monkeypatch.setattr(pipeline, "run_matching", real_run_matching)
    recovered = client.post(base + "/runs", headers=coordinator).json()
    assert recovered["run_id"] == failed["run_id"]
    assert recovered["summary"]["assigned"] == 2
    current_path = base + "/runs/" + recovered["run_id"]
    published = client.post(current_path + "/publish", headers=coordinator)
    assert published.status_code == 200, published.text
    assert client.post(current_path + "/publish", headers=coordinator).json() == published.json()
    assert client.post(base + "/reopen", headers=coordinator).status_code == 409
    assert client.get(base + "/result/me", headers=student).json()["items"][0]["student_id"] == "s1"
    assert client.get(base + "/export.csv", headers=student).status_code == 403
    assert len(client.get(base + "/export.csv", headers=coordinator).text.splitlines()) == 3
