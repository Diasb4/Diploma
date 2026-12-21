import secrets
from contextlib import asynccontextmanager
from typing import Annotated, Literal
from uuid import uuid4

from fastapi import Depends, FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from psycopg import Connection
from psycopg.errors import UniqueViolation
from psycopg.types.json import Jsonb

from .db import database
from .schemas import (
    CapacityApproval, CycleCreate, Enrollment, Login, Preferences, Proposal,
    SupervisorProfileUpdate, RankingPolicy, RunRequest,
)
from .security import password_hash, token_hash, verify_password
from . import pipeline
from .topic_model import ModelUnavailable, topic_model


@asynccontextmanager
async def lifespan(_app):
    topic_model()
    yield


app = FastAPI(title="MAS Backend", version="0.1.0", lifespan=lifespan)
api = "/api/v1"
DB = Annotated[Connection, Depends(database, scope="function")]
bearer = HTTPBearer(auto_error=False)
DUMMY_PASSWORD_HASH = password_hash(secrets.token_urlsafe(32))


class APIError(Exception):
    def __init__(self, status, code, message, fields=None):
        self.status = status
        self.code = code
        self.message = message
        self.fields = fields or []


@app.exception_handler(APIError)
async def error_response(request: Request, exc: APIError):
    headers = {"WWW-Authenticate": "Bearer"} if exc.status == 401 else None
    return JSONResponse(
        status_code=exc.status,
        headers=headers,
        content={"error": {"code": exc.code, "message": exc.message,
                           "retryable": exc.status == 503, "fields": exc.fields}},
    )


@app.exception_handler(RequestValidationError)
async def validation_response(request: Request, exc: RequestValidationError):
    fields = [
        {"field": ".".join(str(part) for part in error["loc"][1:]),
         "code": error["type"], "message": error["msg"]}
        for error in exc.errors()
    ]
    return await error_response(request, APIError(422, "validation_failed", "Check the submitted fields.", fields))


def unauthorized():
    return APIError(401, "unauthorized", "A valid MAS session is required.")


def actor(db: DB, credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]):
    if credentials is None:
        raise unauthorized()
    account = db.execute(
        """SELECT a.id, a.name, a.role FROM mas_accounts a
           JOIN mas_sessions s ON a.id = s.account_id
           WHERE s.token_hash = %s AND s.expires_at > clock_timestamp()""",
        (token_hash(credentials.credentials),),
    ).fetchone()
    if account is None:
        raise unauthorized()
    return account


Actor = Annotated[dict, Depends(actor)]


def require_role(account, role):
    if account["role"] != role:
        raise APIError(403, "forbidden", "This operation is restricted to another role.")


def cycle_for(db, cycle_id, account, *, write=False, before_deadline=False, lock=False):
    query = "SELECT * FROM mas_cycles WHERE id = %s"
    if write or lock:
        query += " FOR UPDATE"
    cycle = db.execute(query, (cycle_id,)).fetchone()
    if cycle is None:
        raise APIError(404, "cycle_not_found", "Cycle not found.")
    if account["role"] != "coordinator":
        enrolled = db.execute(
            "SELECT 1 FROM mas_enrollments WHERE cycle_id = %s AND account_id = %s",
            (cycle_id, account["id"]),
        ).fetchone()
        if enrolled is None:
            raise APIError(403, "forbidden", "You are not enrolled in this cycle.")
    if write and cycle["status"] != "open":
        raise APIError(409, "inputs_frozen", "The cycle is closed for input changes.")
    if before_deadline:
        now = db.execute("SELECT clock_timestamp() AS now").fetchone()["now"]
        if now >= cycle["preference_deadline"]:
            raise APIError(409, "deadline_passed", "The deadline has passed. Your accepted data is unchanged.")
    return cycle


def public_cycle(cycle):
    return {**cycle, "inputs_frozen": cycle["status"] != "open"}


def audit(db, cycle_id, account, action, entity_type, entity_id, version=None):
    db.execute(
        """INSERT INTO mas_audit_events (cycle_id, actor_id, action, entity_type, entity_id, version)
           VALUES (%s, %s, %s, %s, %s, %s)""",
        (cycle_id, account["id"], action, entity_type, entity_id, version),
    )


@app.post(api + "/auth/login")
def login(body: Login, db: DB):
    account = db.execute(
        "SELECT * FROM mas_accounts WHERE username = %s", (body.username,)
    ).fetchone()
    stored = account["password_hash"] if account else DUMMY_PASSWORD_HASH
    valid = verify_password(body.password, stored)
    if not account or not valid:
        raise unauthorized()
    token = secrets.token_urlsafe(32)
    db.execute(
        """INSERT INTO mas_sessions (token_hash, account_id, expires_at)
           VALUES (%s, %s, clock_timestamp() + interval '12 hours')""",
        (token_hash(token), account["id"]),
    )
    return {"access_token": token, "token_type": "bearer", "expires_in": 43200,
            "account": {key: account[key] for key in ("id", "name", "role")}}


@app.post(api + "/auth/logout", status_code=204)
def logout(db: DB, account: Actor, credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer)]):
    db.execute("DELETE FROM mas_sessions WHERE token_hash = %s", (token_hash(credentials.credentials),))


@app.get(api + "/auth/me")
def current_account(account: Actor):
    return account


@app.post(api + "/cycles", status_code=201)
def create_cycle(body: CycleCreate, db: DB, account: Actor):
    require_role(account, "coordinator")
    now = db.execute("SELECT clock_timestamp() AS now").fetchone()["now"]
    if body.preference_deadline <= now:
        raise APIError(422, "validation_failed", "The deadline must be in the future.")
    try:
        cycle = db.execute(
            """INSERT INTO mas_cycles (id, name, preference_deadline, time_zone)
               VALUES (%s, %s, %s, %s) RETURNING *""",
            (uuid4().hex, body.name, body.preference_deadline, body.time_zone),
        ).fetchone()
    except UniqueViolation:
        raise APIError(409, "active_cycle_exists", "An active cycle already exists.") from None
    audit(db, cycle["id"], account, "cycle_created", "cycle", cycle["id"])
    return public_cycle(cycle)


@app.get(api + "/accounts")
def participant_accounts(db: DB, account: Actor,
                         role: Literal["student", "supervisor"] | None = None):
    require_role(account, "coordinator")
    rows = db.execute(
        """SELECT id, name, role FROM mas_accounts
           WHERE role IN ('student', 'supervisor') AND (%s::text IS NULL OR role = %s)
           ORDER BY role, name, id""", (role, role),
    ).fetchall()
    return {"items": rows}


@app.get(api + "/cycles/current")
def current_cycle(db: DB, account: Actor):
    cycle = db.execute(
        """SELECT * FROM mas_cycles WHERE (%s = 'coordinator' OR EXISTS (
               SELECT 1 FROM mas_enrollments e WHERE e.cycle_id = mas_cycles.id AND e.account_id = %s
           )) ORDER BY (status IN ('open', 'frozen')) DESC, preference_deadline DESC LIMIT 1""",
        (account["role"], account["id"]),
    ).fetchone()
    if cycle is None:
        raise APIError(404, "cycle_not_found", "No active cycle is available.")
    return public_cycle(cycle)


@app.post(api + "/cycles/{cycle_id}/enrollments", status_code=201)
def enroll(cycle_id: str, body: Enrollment, db: DB, account: Actor):
    require_role(account, "coordinator")
    cycle_for(db, cycle_id, account, write=True, before_deadline=True)
    participant = db.execute(
        "SELECT id, role FROM mas_accounts WHERE id = %s", (body.account_id,)
    ).fetchone()
    if participant is None or participant["role"] not in ("student", "supervisor"):
        raise APIError(422, "invalid_participant", "Choose an existing student or supervisor account.")
    try:
        db.execute("INSERT INTO mas_enrollments VALUES (%s, %s)", (cycle_id, body.account_id))
    except UniqueViolation:
        raise APIError(409, "already_enrolled", "The participant is already enrolled.") from None
    audit(db, cycle_id, account, "participant_enrolled", "account", body.account_id)
    return participant


@app.get(api + "/cycles/{cycle_id}/enrollments")
def enrollments(cycle_id: str, db: DB, account: Actor):
    require_role(account, "coordinator")
    cycle_for(db, cycle_id, account)
    rows = db.execute(
        """SELECT a.id, a.name, a.role FROM mas_enrollments e
           JOIN mas_accounts a ON e.account_id = a.id
           WHERE e.cycle_id = %s ORDER BY a.role, a.name, a.id""", (cycle_id,),
    ).fetchall()
    return {"items": rows}


@app.get(api + "/cycles/{cycle_id}/proposal/me")
def read_proposal(cycle_id: str, db: DB, account: Actor):
    require_role(account, "student")
    cycle_for(db, cycle_id, account)
    proposal = db.execute(
        "SELECT * FROM mas_proposals WHERE cycle_id = %s AND student_id = %s", (cycle_id, account["id"])
    ).fetchone()
    if proposal is None:
        raise APIError(404, "proposal_not_found", "No proposal has been saved.")
    proposal.pop("student_id")
    return proposal


@app.put(api + "/cycles/{cycle_id}/proposal/me")
def save_proposal(cycle_id: str, body: Proposal, db: DB, account: Actor):
    require_role(account, "student")
    cycle_for(db, cycle_id, account, write=True, before_deadline=True)
    proposal = db.execute(
        """INSERT INTO mas_proposals
               (cycle_id, student_id, title, abstract, keywords, status, updated_at)
           VALUES (%s, %s, %s, %s, %s, 'draft', clock_timestamp())
           ON CONFLICT (cycle_id, student_id) DO UPDATE
               SET title = EXCLUDED.title, abstract = EXCLUDED.abstract, keywords = EXCLUDED.keywords,
                   status = 'draft', submitted_at = NULL, updated_at = EXCLUDED.updated_at
           RETURNING *""",
        (cycle_id, account["id"], body.title, body.abstract, body.keywords),
    ).fetchone()
    proposal.pop("student_id")
    return proposal


@app.post(api + "/cycles/{cycle_id}/proposal/me/submit")
def submit_proposal(cycle_id: str, db: DB, account: Actor):
    require_role(account, "student")
    cycle_for(db, cycle_id, account, write=True, before_deadline=True)
    proposal = db.execute(
        """UPDATE mas_proposals SET status = 'submitted',
               submitted_at = COALESCE(submitted_at, clock_timestamp()), updated_at = clock_timestamp()
           WHERE cycle_id = %s AND student_id = %s RETURNING *""",
        (cycle_id, account["id"]),
    ).fetchone()
    if proposal is None:
        raise APIError(404, "proposal_not_found", "Save a valid proposal before submission.")
    audit(db, cycle_id, account, "proposal_submitted", "proposal", account["id"])
    proposal.pop("student_id")
    return proposal


@app.get(api + "/cycles/{cycle_id}/supervisor-profile/me")
def read_profile(cycle_id: str, db: DB, account: Actor):
    require_role(account, "supervisor")
    cycle_for(db, cycle_id, account)
    profile = db.execute(
        "SELECT * FROM mas_supervisor_profiles WHERE cycle_id = %s AND supervisor_id = %s", (cycle_id, account["id"])
    ).fetchone()
    if profile is None:
        raise APIError(404, "profile_not_found", "No profile has been saved.")
    return profile


@app.put(api + "/cycles/{cycle_id}/supervisor-profile/me")
def save_profile(cycle_id: str, body: SupervisorProfileUpdate, db: DB, account: Actor):
    require_role(account, "supervisor")
    cycle_for(db, cycle_id, account, write=True)
    profile = db.execute(
        """INSERT INTO mas_supervisor_profiles
               (cycle_id, supervisor_id, research_areas, publications_text, proposed_capacity)
           VALUES (%s, %s, %s, %s, %s)
           ON CONFLICT (cycle_id, supervisor_id) DO UPDATE
               SET research_areas = EXCLUDED.research_areas, publications_text = EXCLUDED.publications_text,
                   proposed_capacity = EXCLUDED.proposed_capacity
           RETURNING *""",
        (cycle_id, account["id"], body.research_areas, body.publications_text, body.proposed_capacity),
    ).fetchone()
    audit(db, cycle_id, account, "capacity_proposed", "supervisor", account["id"], str(body.proposed_capacity))
    return profile


@app.put(api + "/cycles/{cycle_id}/supervisors/{supervisor_id}/capacity")
def approve_capacity(cycle_id: str, supervisor_id: str, body: CapacityApproval, db: DB, account: Actor):
    require_role(account, "coordinator")
    cycle_for(db, cycle_id, account, write=True)
    profile = db.execute(
        """UPDATE mas_supervisor_profiles SET approved_capacity = %s
           WHERE cycle_id = %s AND supervisor_id = %s RETURNING *""",
        (body.capacity, cycle_id, supervisor_id),
    ).fetchone()
    if profile is None:
        raise APIError(404, "profile_not_found", "The supervisor must save a profile first.")
    audit(db, cycle_id, account, "capacity_approved", "supervisor", supervisor_id, str(body.capacity))
    return profile


def eligible_supervisors(db, cycle_id):
    return db.execute(
        """SELECT p.supervisor_id AS id, a.name, p.approved_capacity AS capacity
           FROM mas_supervisor_profiles p JOIN mas_accounts a ON a.id = p.supervisor_id
           WHERE p.cycle_id = %s AND p.approved_capacity > 0 ORDER BY p.supervisor_id""",
        (cycle_id,),
    ).fetchall()


def supervisor_profiles(db, cycle_id):
    return db.execute(
        """SELECT a.id AS supervisor_id, a.name, p.research_areas, p.publications_text, p.approved_capacity
           FROM mas_enrollments e JOIN mas_accounts a ON e.account_id = a.id
           LEFT JOIN mas_supervisor_profiles p ON p.cycle_id = e.cycle_id AND p.supervisor_id = a.id
           WHERE e.cycle_id = %s AND a.role = 'supervisor' ORDER BY a.id""", (cycle_id,),
    ).fetchall()


@app.get(api + "/cycles/{cycle_id}/supervisor-capacities")
def supervisor_capacities(cycle_id: str, db: DB, account: Actor):
    require_role(account, "coordinator")
    cycle_for(db, cycle_id, account)
    rows = db.execute(
        """SELECT a.id AS supervisor_id, a.name, p.proposed_capacity, p.approved_capacity
           FROM mas_enrollments e JOIN mas_accounts a ON e.account_id = a.id
           LEFT JOIN mas_supervisor_profiles p ON p.cycle_id = e.cycle_id AND p.supervisor_id = a.id
           WHERE e.cycle_id = %s AND a.role = 'supervisor' ORDER BY a.id""", (cycle_id,),
    ).fetchall()
    return {"items": rows}


def recommendations(db, cycle_id, account):
    proposal = db.execute(
        """SELECT * FROM mas_proposals WHERE cycle_id = %s AND student_id = %s AND status = 'submitted'""",
        (cycle_id, account["id"]),
    ).fetchone()
    if proposal is None:
        raise APIError(409, "proposal_not_submitted", "Submit a proposal first.")
    supervisors = [row for row in supervisor_profiles(db, cycle_id) if (row["approved_capacity"] or 0) > 0]
    try:
        model = topic_model()
        if not supervisors:
            return [], model.version
        scores = pipeline.semantic_scores([proposal], supervisors, model)
    except ValueError:
        raise APIError(422, "unsupported_input", "The proposal or research profile has no usable text.") from None
    except Exception:
        raise APIError(503, "semantic_service_unavailable", "Topic scoring is temporarily unavailable.") from None
    ranked = sorted(supervisors, key=lambda row: (-scores[(account["id"], row["supervisor_id"])], row["supervisor_id"]))
    items = [{"rank": i, "score": scores[(account["id"], row["supervisor_id"])],
             "capacity": row["approved_capacity"],
             "supervisor": {"id": row["supervisor_id"], "name": row["name"], "research_areas": row["research_areas"]}}
            for i, row in enumerate(ranked[:5], 1)]
    return items, model.version


@app.get(api + "/cycles/{cycle_id}/recommendations/me")
def get_recommendations(cycle_id: str, db: DB, account: Actor):
    require_role(account, "student")
    cycle_for(db, cycle_id, account)
    items, model_version = recommendations(db, cycle_id, account)
    return {"cycle_id": cycle_id, "state": "ok" if items else "no_candidates",
            "score_note": "Similarity score, not a probability of acceptance.",
            "model_version": model_version, "items": items}


@app.get(api + "/cycles/{cycle_id}/supervisors")
def list_supervisors(cycle_id: str, db: DB, account: Actor):
    require_role(account, "student")
    cycle_for(db, cycle_id, account)
    try:
        suggested, _ = recommendations(db, cycle_id, account)
    except APIError as exc:
        if exc.status not in (409, 422, 503):
            raise
        suggested = []
    scores = {row["supervisor"]["id"]: row["score"] for row in suggested}
    items = [{**row, "recommended": row["id"] in scores, "score": scores.get(row["id"])}
             for row in eligible_supervisors(db, cycle_id)]
    items.sort(key=lambda row: (not row["recommended"], -(row["score"] or 0), row["id"]))
    return {"items": items}


@app.get(api + "/cycles/{cycle_id}/preferences/me")
def read_preferences(cycle_id: str, db: DB, account: Actor):
    require_role(account, "student")
    cycle_for(db, cycle_id, account)
    return db.execute(
        "SELECT supervisor_ids, accepted_at FROM mas_preferences WHERE cycle_id = %s AND student_id = %s",
        (cycle_id, account["id"]),
    ).fetchone() or {"supervisor_ids": [], "accepted_at": None}


@app.put(api + "/cycles/{cycle_id}/preferences/me")
def save_preferences(cycle_id: str, body: Preferences, db: DB, account: Actor):
    require_role(account, "student")
    cycle_for(db, cycle_id, account, write=True, before_deadline=True)
    eligible = {row["id"] for row in eligible_supervisors(db, cycle_id)}
    invalid = [
        {"field": f"supervisor_ids[{index}]", "code": "supervisor_not_eligible",
         "message": "This supervisor is not eligible for selection."}
        for index, supervisor_id in enumerate(body.supervisor_ids) if supervisor_id not in eligible
    ]
    if invalid:
        raise APIError(422, "validation_failed", "The preference list was rejected.", invalid)
    preferences = db.execute(
        """INSERT INTO mas_preferences (cycle_id, student_id, supervisor_ids, accepted_at)
           VALUES (%s, %s, %s, clock_timestamp())
           ON CONFLICT (cycle_id, student_id) DO UPDATE
               SET supervisor_ids = EXCLUDED.supervisor_ids, accepted_at = EXCLUDED.accepted_at
           RETURNING supervisor_ids, accepted_at""",
        (cycle_id, account["id"], body.supervisor_ids),
    ).fetchone()
    audit(db, cycle_id, account, "preferences_submitted", "preferences", account["id"],
          preferences["accepted_at"].isoformat())
    return preferences


@app.get(api + "/cycles/{cycle_id}/audit-events")
def audit_events(cycle_id: str, db: DB, account: Actor,
                 page: Annotated[int, Query(ge=1)] = 1,
                 page_size: Annotated[int, Query(ge=1, le=100)] = 20):
    require_role(account, "coordinator")
    cycle_for(db, cycle_id, account)
    total = db.execute("SELECT count(*) AS total FROM mas_audit_events WHERE cycle_id = %s", (cycle_id,)).fetchone()
    items = db.execute(
        """SELECT id::text, actor_id, action, entity_type, entity_id, version, occurred_at
           FROM mas_audit_events WHERE cycle_id = %s ORDER BY id DESC LIMIT %s OFFSET %s""",
        (cycle_id, page_size, (page - 1) * page_size),
    ).fetchall()
    return {"page": page, "page_size": page_size, "total": total["total"], "items": items}


def active_policy(db, cycle_id):
    row = db.execute("SELECT policy FROM mas_policies WHERE cycle_id = %s ORDER BY version DESC LIMIT 1", (cycle_id,)).fetchone()
    return row["policy"] if row else None


@app.get(api + "/cycles/{cycle_id}/ranking-policy")
def read_policy(cycle_id: str, db: DB, account: Actor):
    require_role(account, "coordinator")
    cycle_for(db, cycle_id, account)
    policy = active_policy(db, cycle_id)
    if policy is None:
        raise APIError(404, "policy_not_found", "Create a ranking policy first.")
    return policy


@app.post(api + "/cycles/{cycle_id}/ranking-policy", status_code=201)
def save_policy(cycle_id: str, body: RankingPolicy, db: DB, account: Actor):
    require_role(account, "coordinator")
    cycle_for(db, cycle_id, account, write=True)
    if abs(body.topic_weight + body.preference_weight - 1) > 0.000001:
        raise APIError(422, "weights_sum_invalid", "Weights must add up to one.")
    version = db.execute("SELECT COALESCE(max(version), 0) + 1 AS version FROM mas_policies WHERE cycle_id = %s", (cycle_id,)).fetchone()["version"]
    policy = {**body.model_dump(), "version": f"v{version}", "approved": True, "gpa_approved": False,
              "normalization": {"topic": "(1 + cosine) / 2", "preference": "1 / list_position", "gpa": "disabled"},
              "numeric_precision": "float64", "tie_breaking": ["combined_score", "list_accepted_at", "student_id"]}
    db.execute("INSERT INTO mas_policies VALUES (%s, %s, %s)", (cycle_id, version, Jsonb(policy)))
    audit(db, cycle_id, account, "ranking_policy_approved", "policy", cycle_id, policy["version"])
    return policy


def students_for_snapshot(db, cycle_id, supervisors):
    eligible_supervisor_ids = {row["supervisor_id"] for row in supervisors if (row["approved_capacity"] or 0) > 0}
    rows = db.execute(
        """SELECT a.id AS student_id, p.title, p.abstract, p.keywords, p.status, p.submitted_at,
                  f.supervisor_ids, f.accepted_at
           FROM mas_enrollments e JOIN mas_accounts a ON e.account_id = a.id
           LEFT JOIN mas_proposals p ON p.cycle_id = e.cycle_id AND p.student_id = a.id
           LEFT JOIN mas_preferences f ON f.cycle_id = e.cycle_id AND f.student_id = a.id
           WHERE e.cycle_id = %s AND a.role = 'student' ORDER BY a.id""", (cycle_id,),
    ).fetchall()
    students, ineligible = [], []
    for row in rows:
        if row["status"] != "submitted":
            reason = "no_submitted_proposal"
        elif not row["supervisor_ids"]:
            reason = "no_submitted_preferences"
        elif not set(row["supervisor_ids"]).issubset(eligible_supervisor_ids):
            reason = "preferences_contain_ineligible_supervisor"
        else:
            row["submitted_at"] = row["submitted_at"].isoformat()
            row["accepted_at"] = row["accepted_at"].isoformat(timespec="microseconds")
            students.append(row)
            continue
        ineligible.append({"student_id": row["student_id"], "reason": reason})
    return students, ineligible


def active_snapshot(db, cycle_id):
    return db.execute(
        """SELECT s.* FROM mas_snapshots s JOIN mas_cycles c ON c.id = s.cycle_id
           WHERE c.id = %s AND s.frozen_at = c.inputs_frozen_at""", (cycle_id,),
    ).fetchone()


@app.get(api + "/cycles/{cycle_id}/readiness")
def readiness(cycle_id: str, db: DB, account: Actor):
    require_role(account, "coordinator")
    cycle_for(db, cycle_id, account)
    supervisors = supervisor_profiles(db, cycle_id)
    approved = sum(row["approved_capacity"] is not None for row in supervisors)
    policy = active_policy(db, cycle_id)
    snapshot = active_snapshot(db, cycle_id)
    capacities_ok = approved == len(supervisors)
    return {"cycle_id": cycle_id, "can_run": snapshot is not None,
            "capacities": {"ok": capacities_ok, "approved": approved, "total": len(supervisors)},
            "ranking_policy": {"ok": policy is not None, "version": policy["version"] if policy else None},
            "snapshot": {"ok": snapshot is not None, "id": snapshot["id"] if snapshot else None,
                         "frozen_at": snapshot["frozen_at"] if snapshot else None,
                         "eligible_students": len(snapshot["inputs"]["students"]) if snapshot else None,
                         "ineligible_students": len(snapshot["inputs"]["ineligible"]) if snapshot else None}}


@app.get(api + "/cycles/{cycle_id}/ineligible-students")
def ineligible_students(cycle_id: str, db: DB, account: Actor):
    require_role(account, "coordinator")
    cycle_for(db, cycle_id, account)
    snapshot = active_snapshot(db, cycle_id)
    if snapshot:
        return {"items": snapshot["inputs"]["ineligible"]}
    _, ineligible = students_for_snapshot(db, cycle_id, supervisor_profiles(db, cycle_id))
    return {"items": ineligible}


def snapshot_summary(snapshot):
    inputs = snapshot["inputs"]
    return {"snapshot_id": snapshot["id"], "frozen_at": snapshot["frozen_at"],
            "eligible_students": len(inputs["students"]), "ineligible_students": len(inputs["ineligible"]),
            "policy_version": inputs["policy"]["version"], "model_version": inputs["model_version"],
            "preprocessing_version": inputs["preprocessing_version"]}


@app.post(api + "/cycles/{cycle_id}/snapshots", status_code=201)
def freeze(cycle_id: str, db: DB, account: Actor):
    require_role(account, "coordinator")
    cycle = cycle_for(db, cycle_id, account, lock=True)
    if cycle["status"] != "open":
        snapshot = active_snapshot(db, cycle_id)
        if snapshot:
            return snapshot_summary(snapshot)
        raise APIError(409, "inputs_frozen", "The cycle is closed.")
    policy = active_policy(db, cycle_id)
    supervisors = supervisor_profiles(db, cycle_id)
    if not policy or any(row["approved_capacity"] is None for row in supervisors):
        raise APIError(409, "not_ready", "Approve all enrolled supervisors' capacities and a ranking policy first.")
    students, ineligible = students_for_snapshot(db, cycle_id, supervisors)
    try:
        inputs = pipeline.freeze_inputs(students, supervisors, ineligible, policy)
    except ValueError:
        raise APIError(422, "unsupported_input", "Correct unusable proposal or profile text before freezing.") from None
    except ModelUnavailable:
        raise APIError(503, "semantic_service_unavailable", "Topic scoring is temporarily unavailable.") from None
    snapshot = db.execute(
        """INSERT INTO mas_snapshots (id, cycle_id, policy_version, frozen_at, inputs)
           VALUES (%s, %s, %s, clock_timestamp(), %s) RETURNING *""",
        (uuid4().hex, cycle_id, int(policy["version"][1:]), Jsonb(inputs)),
    ).fetchone()
    db.execute("UPDATE mas_cycles SET status = 'frozen', inputs_frozen_at = %s WHERE id = %s",
               (snapshot["frozen_at"], cycle_id))
    audit(db, cycle_id, account, "inputs_frozen", "snapshot", snapshot["id"], policy["version"])
    return snapshot_summary(snapshot)


@app.post(api + "/cycles/{cycle_id}/reopen")
def reopen(cycle_id: str, db: DB, account: Actor):
    require_role(account, "coordinator")
    cycle = cycle_for(db, cycle_id, account, lock=True)
    if cycle["status"] == "published":
        raise APIError(409, "publication_conflict", "A published cycle cannot reopen its inputs.")
    if cycle["status"] == "open":
        return public_cycle(cycle)
    snapshot = active_snapshot(db, cycle_id)
    cycle = db.execute("UPDATE mas_cycles SET status = 'open', inputs_frozen_at = NULL WHERE id = %s RETURNING *",
                       (cycle_id,)).fetchone()
    audit(db, cycle_id, account, "inputs_reopened", "snapshot", snapshot["id"] if snapshot else cycle_id)
    return public_cycle(cycle)


@app.get(api + "/cycles/{cycle_id}/snapshots")
def snapshot_history(cycle_id: str, db: DB, account: Actor):
    require_role(account, "coordinator")
    cycle = cycle_for(db, cycle_id, account)
    rows = db.execute(
        """SELECT s.*, r.id AS run_id, r.status AS run_status
           FROM mas_snapshots s LEFT JOIN mas_runs r ON r.snapshot_id = s.id
           WHERE s.cycle_id = %s ORDER BY s.frozen_at DESC""", (cycle_id,),
    ).fetchall()
    return {"items": [{**snapshot_summary(row), "active": row["frozen_at"] == cycle["inputs_frozen_at"],
                      "run_id": row["run_id"], "run_status": row["run_status"]} for row in rows]}


@app.get(api + "/cycles/{cycle_id}/snapshots/{snapshot_id}")
def read_snapshot(cycle_id: str, snapshot_id: str, db: DB, account: Actor):
    require_role(account, "coordinator")
    cycle_for(db, cycle_id, account)
    snapshot = db.execute("SELECT * FROM mas_snapshots WHERE cycle_id = %s AND id = %s", (cycle_id, snapshot_id)).fetchone()
    if snapshot is None:
        raise APIError(404, "snapshot_not_found", "Snapshot not found.")
    return {**snapshot_summary(snapshot), "inputs": snapshot["inputs"]}


def run_for(db, cycle_id, run_id):
    row = db.execute(
        """SELECT r.*, s.inputs FROM mas_runs r JOIN mas_snapshots s ON s.id = r.snapshot_id
           WHERE r.cycle_id = %s AND r.id = %s""", (cycle_id, run_id),
    ).fetchone()
    if row is None:
        raise APIError(404, "run_not_found", "Run not found.")
    return row


def run_summary(run):
    inputs = run["inputs"]
    response = {"run_id": run["id"], "status": run["status"], "snapshot_id": run["snapshot_id"],
                "policy_version": inputs["policy"]["version"], "model_version": inputs["model_version"],
                "algorithm_version": run["algorithm_version"]}
    if run["result"] is not None:
        response.update({key: run["result"][key] for key in ("summary", "validations")})
    if run["failure_reason"]:
        response["failure_reason"] = run["failure_reason"]
    if run["published_at"]:
        response.update({"published_at": run["published_at"], "published_by": run["published_by"], "published_version": 1})
    return response


@app.post(api + "/cycles/{cycle_id}/runs", status_code=202)
def create_run(cycle_id: str, db: DB, account: Actor, body: RunRequest | None = None):
    require_role(account, "coordinator")
    cycle_for(db, cycle_id, account, lock=True)
    if body and body.snapshot_id:
        snapshot = db.execute("SELECT * FROM mas_snapshots WHERE cycle_id = %s AND id = %s", (cycle_id, body.snapshot_id)).fetchone()
    else:
        snapshot = active_snapshot(db, cycle_id)
    if snapshot is None:
        raise APIError(409, "not_ready", "Freeze the input snapshot before running allocation.")
    existing = db.execute("SELECT id, status FROM mas_runs WHERE snapshot_id = %s", (snapshot["id"],)).fetchone()
    if existing and existing["status"] != "failed":
        return run_summary(run_for(db, cycle_id, existing["id"]))
    run_id = existing["id"] if existing else uuid4().hex
    try:
        result = pipeline.run_matching(snapshot["inputs"])
        failure_reason = None
    except Exception:
        result, failure_reason = None, "Matching failed on the frozen input."
    state = "failed" if failure_reason else "draft"
    if existing:
        db.execute("UPDATE mas_runs SET status = %s, algorithm_version = %s, result = %s, failure_reason = %s WHERE id = %s",
                   (state, pipeline.ALGORITHM_VERSION, Jsonb(result) if result else None, failure_reason, run_id))
    else:
        db.execute(
            """INSERT INTO mas_runs (id, cycle_id, snapshot_id, status, algorithm_version, result, failure_reason)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (run_id, cycle_id, snapshot["id"], state, pipeline.ALGORITHM_VERSION, Jsonb(result) if result else None, failure_reason),
        )
    audit(db, cycle_id, account, f"allocation_{state}", "run", run_id, pipeline.ALGORITHM_VERSION)
    return run_summary(run_for(db, cycle_id, run_id))


@app.get(api + "/cycles/{cycle_id}/runs/current")
def current_run(cycle_id: str, db: DB, account: Actor):
    require_role(account, "coordinator")
    cycle_for(db, cycle_id, account)
    snapshot = active_snapshot(db, cycle_id)
    if snapshot is None:
        raise APIError(404, "run_not_found", "No allocation run is available.")
    row = db.execute("SELECT id FROM mas_runs WHERE snapshot_id = %s", (snapshot["id"],)).fetchone()
    if row is None:
        raise APIError(404, "run_not_found", "No allocation run is available.")
    return run_summary(run_for(db, cycle_id, row["id"]))


@app.get(api + "/cycles/{cycle_id}/runs/{run_id}")
def read_run(cycle_id: str, run_id: str, db: DB, account: Actor):
    require_role(account, "coordinator")
    cycle_for(db, cycle_id, account)
    return run_summary(run_for(db, cycle_id, run_id))


def result_for(db, cycle_id, run_id):
    run = run_for(db, cycle_id, run_id)
    if not run["result"]:
        raise APIError(409, "result_unavailable", "The run has no result.")
    return run


@app.get(api + "/cycles/{cycle_id}/runs/{run_id}/assignments")
def assignments(cycle_id: str, run_id: str, db: DB, account: Actor,
                page: Annotated[int, Query(ge=1)] = 1,
                page_size: Annotated[int, Query(ge=1, le=100)] = 20):
    require_role(account, "coordinator")
    cycle_for(db, cycle_id, account)
    rows = result_for(db, cycle_id, run_id)["result"]["assignments"]
    start = (page - 1) * page_size
    return {"page": page, "page_size": page_size, "total": len(rows), "items": rows[start:start + page_size]}


@app.get(api + "/cycles/{cycle_id}/runs/{run_id}/quota-usage")
def quota_usage(cycle_id: str, run_id: str, db: DB, account: Actor):
    require_role(account, "coordinator")
    cycle_for(db, cycle_id, account)
    return {"items": result_for(db, cycle_id, run_id)["result"]["quota_usage"]}


@app.post(api + "/cycles/{cycle_id}/runs/{run_id}/publish")
def publish(cycle_id: str, run_id: str, db: DB, account: Actor):
    require_role(account, "coordinator")
    cycle = cycle_for(db, cycle_id, account, lock=True)
    run = result_for(db, cycle_id, run_id)
    if run["status"] != "published":
        snapshot = active_snapshot(db, cycle_id)
        if cycle["status"] != "frozen" or snapshot is None or snapshot["id"] != run["snapshot_id"]:
            raise APIError(409, "publication_conflict", "The cycle cannot publish another result.")
        validations = pipeline.validate_rows(run["inputs"], run["result"]["assignments"])
        if run["result"].get("validations") != validations or not all(check["passed"] for check in validations):
            raise APIError(409, "validation_failed", "All allocation validation checks must pass.")
        db.execute("UPDATE mas_runs SET status = 'published', published_at = clock_timestamp(), published_by = %s WHERE id = %s", (account["id"], run_id))
        db.execute("UPDATE mas_cycles SET status = 'published' WHERE id = %s", (cycle_id,))
        audit(db, cycle_id, account, "allocation_published", "run", run_id, "1")
        run = run_for(db, cycle_id, run_id)
    return {"run_id": run_id, "status": run["status"], "published_version": 1,
            "published_at": run["published_at"], "published_by": run["published_by"]}


def published_run(db, cycle_id):
    row = db.execute("SELECT id FROM mas_runs WHERE cycle_id = %s AND status = 'published'", (cycle_id,)).fetchone()
    if row is None:
        raise APIError(409, "result_not_published", "The cycle has no published result.")
    return result_for(db, cycle_id, row["id"])


def published_rows(run):
    return run["result"]["assignments"] + [
        {**row, "supervisor_id": None, "outcome": "ineligible", "preference_rank": None}
        for row in run["inputs"]["ineligible"]
    ]


@app.get(api + "/cycles/{cycle_id}/result/me")
def own_result(cycle_id: str, db: DB, account: Actor):
    if account["role"] not in ("student", "supervisor"):
        raise APIError(403, "forbidden", "Only participants have personal results.")
    cycle_for(db, cycle_id, account)
    run = published_run(db, cycle_id)
    rows = published_rows(run)
    if account["role"] == "student":
        items = [row for row in rows if row["student_id"] == account["id"]]
        for row in items:
            if row["supervisor_id"]:
                row["supervisor_name"] = db.execute("SELECT name FROM mas_accounts WHERE id = %s", (row["supervisor_id"],)).fetchone()["name"]
    else:
        items = [row for row in rows if row["supervisor_id"] == account["id"]]
        for row in items:
            row["student_name"] = db.execute("SELECT name FROM mas_accounts WHERE id = %s", (row["student_id"],)).fetchone()["name"]
    return {"cycle_id": cycle_id, "run_id": run["id"], "items": items}


@app.get(api + "/cycles/{cycle_id}/export.csv")
def export(cycle_id: str, db: DB, account: Actor):
    require_role(account, "coordinator")
    cycle_for(db, cycle_id, account)
    run = published_run(db, cycle_id)
    content = pipeline.export_csv(published_rows(run), cycle_id, run["id"])
    return Response(content, media_type="text/csv", headers={"Content-Disposition": "attachment; filename=allocation.csv"})
