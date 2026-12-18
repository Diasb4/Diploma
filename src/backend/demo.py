"""Synthetic, reproducible demonstration data for an empty local MAS database."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

from .db import connect
from .security import password_hash, verify_password


SUPERVISORS = [
    ("Demo supervisor — AI", ["machine learning", "natural language processing", "explainable AI"],
     "Research on natural language processing, text classification, neural networks and explainable machine learning.", 1),
    ("Demo supervisor — Software", ["software engineering", "distributed systems", "cloud computing"],
     "Research on distributed service architectures, automated testing, REST APIs, cloud reliability and DevOps.", 2),
    ("Demo supervisor — Security", ["cybersecurity", "network security", "anomaly detection"],
     "Research on intrusion detection, secure network protocols, anomaly detection and security monitoring.", 1),
    ("Demo supervisor — Data", ["data science", "visual analytics", "forecasting"],
     "Research on time series forecasting, statistical models, interactive data visualization and decision support.", 1),
]

PROPOSALS = [
    ("Explainable text classification for support tickets",
     "This thesis investigates a machine learning system for categorizing customer support tickets using natural language processing. The research compares interpretable classification methods and evaluates predictive performance and explanation quality on a labeled dataset.",
     ["machine learning", "text classification", "explainable AI"], [0, 1]),
    ("Neural classification of research abstracts",
     "The research develops a text classification pipeline for academic abstracts using natural language processing and neural networks. It compares model accuracy on a labeled corpus and studies how explanations can support human evaluation of predicted research categories.",
     ["natural language processing", "classification", "neural networks"], [0]),
    ("Machine learning for intent detection",
     "The proposed work evaluates machine learning methods for intent detection in natural language queries. It measures classification quality and robustness on an annotated test set and compares the outcomes with a reproducible baseline.",
     ["machine learning", "intent detection", "NLP"], [0]),
    ("Reliability testing of distributed services",
     "The project develops an automated testing framework for distributed software services and studies how service failures affect reliability. Experiments compare different recovery strategies in a reproducible cloud deployment using standard performance metrics.",
     ["distributed systems", "software testing", "cloud computing"], [1, 0]),
    ("Network anomaly detection using traffic features",
     "This project evaluates anomaly detection techniques for identifying unusual network traffic patterns. The study extracts network features from a public dataset and compares detection performance, false positives and practical security monitoring requirements.",
     ["cybersecurity", "network security", "anomaly detection"], [2, 1]),
]


def seed_demo(password: str, reuse: bool = False) -> str:
    """Create one open demo cycle, accounts, profiles and several submissions atomically."""
    if len(password) < 12:
        raise ValueError("The demo account password must have at least 12 characters.")
    with connect() as connection:
        if connection.execute("SELECT EXISTS (SELECT 1 FROM mas_accounts) AS present").fetchone()["present"]:
            if reuse:
                existing = connection.execute(
                    """SELECT a.password_hash, e.cycle_id FROM mas_accounts a
                       JOIN mas_audit_events e ON a.id = e.actor_id
                       WHERE a.username = 'demo-coordinator' AND a.role = 'coordinator'
                         AND e.action = 'demo_fixture_loaded' LIMIT 1"""
                ).fetchone()
                if existing and verify_password(password, existing["password_hash"]):
                    return existing["cycle_id"]
            raise ValueError("Demo seeding requires an empty MAS database. Use a separate local demo database.")

        def account(username, role, name):
            identifier = uuid4().hex
            connection.execute(
                "INSERT INTO mas_accounts (id, username, role, name, password_hash) VALUES (%s, %s, %s, %s, %s)",
                (identifier, username, role, name, password_hash(password)),
            )
            return identifier

        coordinator = account("demo-coordinator", "coordinator", "Demo Coordinator")
        students = [account(f"demo-student-{i}", "student", f"Demo Student {i}") for i in range(1, 7)]
        supervisors = [account(f"demo-supervisor-{i}", "supervisor", profile[0]) for i, profile in enumerate(SUPERVISORS, 1)]
        cycle_id = uuid4().hex
        deadline = datetime.now(UTC) + timedelta(days=7)
        connection.execute(
            "INSERT INTO mas_cycles (id, name, preference_deadline, time_zone) VALUES (%s, %s, %s, %s)",
            (cycle_id, "Pre-defense demonstration", deadline, "Asia/Almaty"),
        )
        for participant in [*students, *supervisors]:
            connection.execute("INSERT INTO mas_enrollments VALUES (%s, %s)", (cycle_id, participant))
        for index, supervisor in enumerate(supervisors):
            _, areas, publications, capacity = SUPERVISORS[index]
            connection.execute(
                """INSERT INTO mas_supervisor_profiles
                   (cycle_id, supervisor_id, research_areas, publications_text, proposed_capacity, approved_capacity)
                   VALUES (%s, %s, %s, %s, %s, %s)""",
                (cycle_id, supervisor, areas, publications, capacity, capacity if index < 3 else None),
            )
        for index, (title, abstract, keywords, choices) in enumerate(PROPOSALS):
            submitted = index > 0
            timestamp = datetime.now(UTC)
            connection.execute(
                """INSERT INTO mas_proposals (cycle_id, student_id, title, abstract, keywords, status, updated_at, submitted_at)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                (cycle_id, students[index], title, abstract, keywords, "submitted" if submitted else "draft",
                 timestamp, timestamp if submitted else None),
            )
            if submitted:
                connection.execute(
                    "INSERT INTO mas_preferences VALUES (%s, %s, %s, %s)",
                    (cycle_id, students[index], [supervisors[i] for i in choices], timestamp),
                )
        connection.execute(
            """INSERT INTO mas_audit_events (cycle_id, actor_id, action, entity_type, entity_id, version)
               VALUES (%s, %s, 'demo_fixture_loaded', 'cycle', %s, '1')""",
            (cycle_id, coordinator, cycle_id),
        )
    return cycle_id
