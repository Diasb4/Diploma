import csv
import io

from src.backend.pipeline import export_csv, freeze_inputs, run_matching, validate_rows
from src.matching.gale_shapley import deferred_acceptance


def test_deferred_acceptance_respects_lists_and_rankings():
    preferences = {"s1": ["a", "b"], "s2": ["a"], "s3": ["a"]}
    rankings = {"a": ["s2", "s1", "s3"], "b": ["s1"]}
    assert deferred_acceptance(preferences, rankings, {"a": 1, "b": 1}) == {"a": ["s2"], "b": ["s1"]}


def test_frozen_scores_use_preference_order_and_timestamp_tie_break():
    students = [
        {"student_id": student, "title": "Machine learning", "abstract": "Machine learning for text",
         "keywords": ["text"], "supervisor_ids": ["a", "b"], "accepted_at": timestamp}
        for student, timestamp in [("s1", "2026-12-01T09:00:00+00:00"), ("s2", "2026-12-01T08:00:00+00:00")]
    ]
    supervisors = [
        {"supervisor_id": "a", "name": "A", "approved_capacity": 1,
         "research_areas": ["Networks"], "publications_text": "Networks"},
        {"supervisor_id": "b", "name": "B", "approved_capacity": 1,
         "research_areas": ["Machine learning"], "publications_text": "Machine learning for text"},
        {"supervisor_id": "c", "name": "C", "approved_capacity": 0,
         "research_areas": ["?"], "publications_text": ""},
    ]
    frozen = freeze_inputs(students, supervisors, [], {"topic_weight": 1, "preference_weight": 0})
    assert frozen["rankings"]["a"] == ["s2", "s1"]
    result = run_matching(frozen)
    assert result == run_matching(frozen)
    assert any(row["student_id"] == "s2" and row["supervisor_id"] == "a" for row in result["assignments"])
    assert all(check["passed"] for check in result["validations"])
    unstable = [{"student_id": "s1", "supervisor_id": "a"}, {"student_id": "s2", "supervisor_id": "b"}]
    assert validate_rows(frozen, unstable)[-1] == {"check": "stability", "passed": False}


def test_csv_escape_and_round_trip():
    content = export_csv([{"student_id": "=1+1", "supervisor_id": 'Абай, "А"', "outcome": "assigned"}], "cycle", "run")
    row = next(csv.DictReader(io.StringIO(content)))
    assert row["student_id"] == "'=1+1"
    assert row["supervisor_id"] == 'Абай, "А"'
