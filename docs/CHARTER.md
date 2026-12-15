# Project Charter: MAS, Iteration 2

Project: Multi-Criteria Academic Supervisor Assignment System (MAS), diploma project, Astana IT University, 2026-2027

Iteration: Iteration 2, 2026-12-16 to 2027-01-26

Version: 1.0, 2026-12-15

Team: Dias Tursynbai (team lead), Ardak Avissauly, Nurzhan Zhumabekov

Academic supervisor: Тулебаев Ерсултан Бахытович

Competition track: B, Engineering Governance and Zero-Defect

Related documents: [MVP.md](MVP.md), [PRIOR_WORK.md](PRIOR_WORK.md), [WORKFLOW.md](WORKFLOW.md), [BACKLOG.md](BACKLOG.md), [RESPONSIBILITIES.md](RESPONSIBILITIES.md)

Iteration 1 (7 to 22 October 2026) produced the analysis and design package tagged `prob-period-1`. Iteration 2 builds the first runnable slice of the system on top of that package and moves the team to enforced review rules. The full diploma scope stays in [06-requirements-spec.md](06-requirements-spec.md). This charter covers only what the team commits to in the six weeks of Iteration 2.

## 1. Problem statement

Product problem. A thesis supervisor has to be matched with a student by topic fit, by the student's own priorities and by the supervisor's capacity. The only evidence from AITU so far is a survey of 12 students on 13 October 2026. 11 of them arranged a supervisor by personal agreement, the mean answer to "was there enough information to choose" was 2.9 out of 5, and 4 of 12 could not see which supervisors had free places. No supervisor and no coordinator has been interviewed, so the way the department allocates supervisors today is not yet established. MAS proposes topic-based recommendations, a ranked preference list and a capacity-constrained stable matching that a coordinator runs and publishes.

Delivery problem. At the start of this iteration the repository holds documents, a Python prototype of the allocation core and 9 unit tests. It has no API, database or web client. The prototype can assign a student to a supervisor who is not on the student's submitted list (reproduced on 2026-12-15, see [PRIOR_WORK.md](PRIOR_WORK.md)), which contradicts AC-F07 and AC-F08 of the requirements. The team's README forbids direct pushes to `main`, but `main` is not protected, five commits reached it without a pull request, 4 of 13 merged pull requests have no recorded review, and the board has no open tickets. Without a chartered scope and rules that the repository enforces, the work of the next six weeks cannot be traced to a plan or checked by a reviewer.

## 2. Stakeholders

| Stakeholder | Role and interest | Influence | Engagement strategy |
|---|---|---|---|
| Academic supervisor (Тулебаев Е.Б.) | Reviews scope, policy assumptions and evaluation design. Accepts the charter and the MVP. | High | Consultation at charter approval, at the mid-iteration checkpoint and at the iteration review. Each outcome is recorded in [supervisor-feedback.md](supervisor-feedback.md). |
| Course instructor and review panel (CLO1, CLO3) | Assesses the evidence package: charter, MVP, prior-work snapshot, repository and board setup, responsibilities. | High | Package submission, then a live demo and defense at the iteration review. Repository and board stay open for audit. |
| Team members (Dias, Ardak, Nurzhan) | Build the system, review each other's pull requests, keep the board current. | High | Weekly sync, shared board, review pairing described in [WORKFLOW.md](WORKFLOW.md). |
| Department coordinator | Owns the allocation process. Approves capacities, weights, GPA use and deadlines. Main user of the coordinator screen. | High | Interview C1 and a walkthrough of the last cycle. Policy answers go into the decision table in [02-relevance-interviews.md](02-relevance-interviews.md). Demo of the coordinator screen at the iteration review if the coordinator can attend. |
| Thesis supervisors (faculty) | Provide research profiles and capacities. Read their assigned students after publication. | Medium | Interview P1. Review of the profile fields that students see. |
| Final-year students | Submit a proposal and a ranked preference list, read the published result. | Medium | Survey done (12 responses). Usability walkthrough of the student flow with at least 3 students once the screens run. |
| University data owner | Controls access to GPA, past assignments and retention rules. | Medium | Requests go through the coordinator. Until approval, GPA stays disabled and development uses synthetic data (FR-07, proposal section 8.2). |

## 3. Objectives

Academic objectives

- AO-1 (CLO1). Charter the iteration with a reviewed Charter, Agreed MVP and Prior-Work Snapshot. Every item in them traces to the diploma requirements in [06-requirements-spec.md](06-requirements-spec.md).
- AO-2 (CLO3). Run the iteration under rules that the repository enforces: protected `main`, ticket-linked commits and pull requests, reviewed merges, WIP limits on the board. A reviewer can check each rule with the commands in [WORKFLOW.md](WORKFLOW.md).

Product objectives

- PO-1. Make the allocation core follow the requirements. Matching uses only the supervisors on the student's submitted list, in the student's order, with deterministic tie-breaking and explicit unmatched outcomes, and an independent validator checks the result.
- PO-2. Deliver one runnable end-to-end slice on seeded accounts. A student submits a proposal, receives up to five recommendations and submits a ranked preference list. A coordinator freezes the inputs, runs the matching, reviews the draft and publishes. The student then sees only their own published result.

## 4. Scope

In scope for Iteration 2

- Allocation policy model and Gale-Shapley matching on accepted pairs (FR-07, FR-08).
- Independent validator for capacity, eligibility and blocking pairs, and corrected allocation metrics (FR-09).
- Recommendations of up to five supervisors from one declared model manifest (FR-05).
- Backend with PostgreSQL, seeded Student, Supervisor and Coordinator accounts, role and ownership checks, one cycle, proposal and preference endpoints, snapshot freeze, run, draft review and atomic publish (FR-01, FR-02, FR-04, FR-06, FR-10).
- Web client for the student flow (screens 1 and 2 of [prototypes](../prototypes/README.md), plus the published result) and for the coordinator flow (screen 3).
- Repository and board workflow: protected `main`, pull request template, populated backlog, responsibilities and checkpoints.
- Corrections of the documentation defects listed in [PRIOR_WORK.md](PRIOR_WORK.md).
- Relevance interviews with students, one supervisor and the coordinator, recorded in [02-relevance-interviews.md](02-relevance-interviews.md).

Out of scope for Iteration 2

- Supervisor self-service profile and capacity editing, CSV export and audit log (planned for Iteration 3, see [MVP.md](MVP.md)).
- GPA in the ranking policy, until the coordinator approves its use and source.
- Manual reassignment, notifications and scenario comparison (FR-13, FR-14, FR-16).
- Model and algorithm evaluation on held-out AITU data and weight sensitivity (FR-15). Statements about Russian and Kazakh quality stay "unverified".
- Separate microservice deployments, performance and load tests, backup rehearsal.
- University SSO, ERP or Platonus synchronization, HR and payroll integration, native mobile applications (FR-17, proposal section 6.3).

## 5. Success criteria

Dates are checkpoints of the iteration: setup by 2026-12-22, mid-iteration checkpoint on 2027-01-05, iteration review on 2027-01-26.

| ID | Criterion | Measure and target | Evidence |
|---|---|---|---|
| SC-1 | Charter and MVP approved | One pull request with all documents merged, with an approval from each of the two other members, by 2026-12-22. Supervisor feedback on the scope recorded by 2027-01-05. | Pull request approvals, merge commit, entry in [supervisor-feedback.md](supervisor-feedback.md) |
| SC-2 | Workspace ready | By 2026-12-22 `main` is protected (pull request required, 1 approval, no force push) and the board holds every ticket of [BACKLOG.md](BACKLOG.md) with assignee, priority, due date, CLO tag and acceptance criteria. By 2027-01-05 each member has a merged pull request and a ticket moved to Done. | `gh api repos/Diasb4/Diploma/branches/main --jq .protected` returns `true`. Board screenshot. Pull request list. |
| SC-3 | Full traceability | From 2026-12-22: 100% of merged pull requests carry a ticket ID in the title, 100% of non-merge commits on `main` start with the ticket ID, and 0 non-merge commits sit on the first-parent line of `main`. | Audit commands in [WORKFLOW.md](WORKFLOW.md), section 7 |
| SC-4 | Baseline reproducible | A reviewer who runs the commands in [PRIOR_WORK.md](PRIOR_WORK.md), section 1 gets commit `62a10af104b280145b77f337164751a13de8cb49`, 70 tracked files and 68 commits. Every defect in section 6 of that document has a ticket or a written decision not to fix it, by 2026-12-22. | Command output, [BACKLOG.md](BACKLOG.md) |
| SC-5 | Allocation core correct | All 11 rows of the diagnostic table in [TECHNICAL_AUDIT_2026-11-01.md](TECHNICAL_AUDIT_2026-11-01.md), section 5 have a regression test. The validator reports 0 capacity violations, 0 eligibility violations and 0 blocking pairs against the submitted lists on the fixtures normal, shortage, popular supervisors, quota 0, short lists and equal scores. It flags a hand-built unstable fixture. Five replays of one frozen fixture give identical pairs and unmatched lists (AC-N05). | `python -m pytest tests -q` in CI, replay test |
| SC-6 | End-to-end slice works | On a clean checkout with seeded accounts, the scenarios S-1, S-2, S-3, C-2, C-3 and the publish step of C-4 from [actor-scenarios.md](../diagrams/actor-scenarios.md) complete without a blocking defect. Requests from a wrong role or a wrong owner are rejected. The student flow works with the keyboard only (NFR-04). | Smoke test script, recorded run, live demo |
| SC-7 | Relevance evidence extended | At least 3 interviews recorded with date and anonymous label (target 5: 3 students, P1, C1). The validation matrix H1 to H6 and the 11 policy decisions are updated. A group that could not be reached by 2027-01-12 is marked as open. | [02-relevance-interviews.md](02-relevance-interviews.md) |
| SC-8 | Scope outcome documented | Each Must Have item of [MVP.md](MVP.md) is Done through a reviewed pull request with its Definition of Done checked, or it is moved to the next iteration with a written trade-off record in that file. | Pull requests, iteration review note |
