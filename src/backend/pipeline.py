"""Bridge between the frozen backend inputs and the matching algorithm."""

import csv
import io
from collections import Counter

import numpy as np

from src.matching.gale_shapley import deferred_acceptance
from .topic_model import PREPROCESSING_VERSION, topic_model
ALGORITHM_VERSION = "gale-shapley-explicit-preferences-v1"


def proposal_text(row):
    return " ".join([row["title"], row["abstract"], *row["keywords"]])


def profile_text(row):
    return " ".join([*row["research_areas"], row["publications_text"]])


def semantic_scores(students, supervisors, model=None):
    if not students or not supervisors:
        return {}
    model = model or topic_model()
    cosine = model.cosine([proposal_text(row) for row in students], [profile_text(row) for row in supervisors])
    normalized = np.clip((1 + cosine) / 2, 0, 1)
    return {
        (student["student_id"], supervisor["supervisor_id"]): float(normalized[i, j])
        for i, student in enumerate(students) for j, supervisor in enumerate(supervisors)
    }


def freeze_inputs(students, supervisors, ineligible, policy):
    model = topic_model()
    scores = semantic_scores(students, [row for row in supervisors if row["approved_capacity"] > 0], model)
    rankings = {row["supervisor_id"]: [] for row in supervisors}
    candidates = {supervisor: [] for supervisor in rankings}
    for student in students:
        for rank, supervisor in enumerate(student["supervisor_ids"], 1):
            topic = scores[(student["student_id"], supervisor)]
            preference = 1 / rank
            combined = policy["topic_weight"] * topic + policy["preference_weight"] * preference
            candidates[supervisor].append({
                "student_id": student["student_id"], "semantic_score": topic,
                "preference_score": preference, "combined_score": combined,
                "accepted_at": student["accepted_at"],
            })
    for supervisor, rows in candidates.items():
        rows.sort(key=lambda row: (-row["combined_score"], row["accepted_at"], row["student_id"]))
        rankings[supervisor] = [row["student_id"] for row in rows]
    return {
        "students": students, "supervisors": supervisors, "ineligible": ineligible,
        "policy": policy, "model_version": model.version, "model_max_tokens": model.max_tokens,
        "preprocessing_version": PREPROCESSING_VERSION,
        "candidates": candidates, "rankings": rankings,
    }


def matching_instance(inputs):
    preferences = {row["student_id"]: row["supervisor_ids"] for row in inputs["students"]}
    quotas = {row["supervisor_id"]: row["approved_capacity"] for row in inputs["supervisors"]}
    return preferences, quotas, inputs["rankings"]


def validate_rows(inputs, rows):
    preferences, quotas, rankings = matching_instance(inputs)
    assigned = {row["student_id"]: row["supervisor_id"] for row in rows}
    counts = Counter(value for value in assigned.values() if value is not None)
    participants = set(preferences)
    uniqueness = len(assigned) == len(rows) and set(assigned) == participants
    eligibility = all(student in participants and (supervisor is None or supervisor in preferences[student])
                      for student, supervisor in assigned.items())
    capacity = all(count <= quotas.get(supervisor, 0) for supervisor, count in counts.items())
    stability = uniqueness and eligibility and capacity
    if stability:
        for student, choices in preferences.items():
            for supervisor in choices:
                if supervisor == assigned[student]:
                    break
                rank = rankings[supervisor]
                occupants = [other for other, match in assigned.items() if match == supervisor]
                if len(occupants) < quotas[supervisor] or any(rank.index(student) < rank.index(other) for other in occupants):
                    stability = False
                    break
    return [{"check": name, "passed": passed} for name, passed in (
        ("capacity", capacity), ("eligibility", eligibility),
        ("uniqueness", uniqueness), ("stability", stability),
    )]


def run_matching(inputs):
    preferences, quotas, rankings = matching_instance(inputs)
    matches = deferred_acceptance(preferences, rankings, quotas)
    assigned = {student: supervisor for supervisor, students in matches.items() for student in students}
    rows = []
    for student, choices in preferences.items():
        supervisor = assigned.get(student)
        rows.append({"student_id": student, "supervisor_id": supervisor,
                     "preference_rank": choices.index(supervisor) + 1 if supervisor else None,
                     "outcome": "assigned" if supervisor else "unmatched",
                     "reason": None if supervisor else "all_listed_supervisors_full"})
    first_choices = sum(row["preference_rank"] == 1 for row in rows)
    count = len(rows)
    return {
        "assignments": rows,
        "summary": {"eligible_students": count, "assigned": len(assigned), "unmatched": count - len(assigned),
                    "first_choice_satisfaction": {"value": first_choices / count if count else None,
                                                   "numerator": first_choices, "denominator": count},
                    "quota_used": {"used": len(assigned), "capacity": sum(quotas.values())}},
        "quota_usage": [{"supervisor_id": row["supervisor_id"], "name": row["name"],
                         "assigned": len(matches[row["supervisor_id"]]), "capacity": row["approved_capacity"]}
                        for row in inputs["supervisors"]],
        "validations": validate_rows(inputs, rows),
    }


def export_csv(rows, cycle_id, run_id):
    def safely(value):
        if isinstance(value, str) and (value.startswith(("\t", "\r", "\n")) or value.lstrip().startswith(("=", "+", "-", "@"))):
            return "'" + value
        return value

    output = io.StringIO(newline="")
    writer = csv.writer(output)
    columns = ["student_id", "supervisor_id", "outcome", "reason"]
    writer.writerow([*columns, "cycle_id", "run_id"])
    for row in rows:
        writer.writerow([safely(value) for value in [*(row.get(key) for key in columns), cycle_id, run_id]])
    return output.getvalue()
