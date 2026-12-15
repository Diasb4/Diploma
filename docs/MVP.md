# Agreed MVP: Iteration 2

Version: 1.0, 2026-12-15. Scope source: [CHARTER.md](CHARTER.md), section 4. Requirement IDs refer to [06-requirements-spec.md](06-requirements-spec.md).

The MVP of Iteration 2 is the smallest end-to-end path that shows the whole idea once on seeded accounts: a student submits a proposal and a ranked list, a coordinator freezes the inputs, runs the matching, reviews the draft and publishes, and the student reads the result. It is a sequence inside the diploma scope. It does not remove any requirement from the specification. Must requirements that are not in this iteration (FR-03 editing screen, FR-11, FR-12) stay Must for the diploma release and move to Iteration 3.

## 1. How the MVP was chosen

An item is in the MVP when it passes all three rules.

1. The path student, coordinator, published result cannot be shown once without it.
2. It closes a defect that makes allocation results wrong, as listed in [TECHNICAL_AUDIT_2026-11-01.md](TECHNICAL_AUDIT_2026-11-01.md).
3. It does not wait for an approval or a data set that the team does not control. Policy answers from the coordinator and historical AITU data are not available yet.

Items that fail rule 3 are deferred even if they are Must in the specification.

## 2. MVP items

| ID | Feature | Priority | Owner | Definition of Done | Requirements |
|---|---|---|---|---|---|
| MVP-1 | Allocation policy and matching on accepted lists | Must Have | Ardak | Matching uses only supervisors on the student's submitted list, in the student's order. Supervisor ranking uses exact scores, then enabled GPA, then accepted time, then stable ID. Weights that do not sum to 1 are rejected. Quota 0 is accepted and the supervisor is excluded. Duplicate IDs, more than 5 IDs and an empty list are rejected with a named error. Unmatched students are returned with a reason. Changing the input order does not change the result. Regression tests exist for rows 1, 2, 3, 6, 8, 9 and 10 of the audit diagnostic table. | FR-07, FR-08, AC-F07, AC-F08, AC-N05 |
| MVP-2 | Independent validator and metrics | Must Have | Ardak | The validator takes frozen lists and supervisor rankings and reports capacity, duplicate and eligibility violations and blocking pairs without calling allocator code. It flags a hand-built unstable fixture. Coverage, first-choice share and top-3 share use the eligible cohort including unmatched students. An empty denominator returns N/A. 6 first choices out of 10 students gives 0.60. Regression test for row 4 of the audit table. | FR-09, AC-F08, AC-F09 |
| MVP-3 | Recommendations from one model manifest | Must Have | Ardak | Up to 5 eligible supervisors are returned in semantic-score order, ties by supervisor ID. The response names the backend, model ID, revision and preprocessing that were actually used. A fallback to TF-IDF is reported and never silent. The score of a pair does not change when other profiles are added. Empty or unusable text returns a named error. Regression tests for rows 5, 7 and 11 of the audit table. | FR-05, AC-F05 |
| MVP-4 | Backend slice | Must Have | Dias | The FastAPI application starts from the README steps on a clean checkout with PostgreSQL. Seeded Student, Supervisor and Coordinator accounts exist. Forbidden role and ownership requests return 403. One cycle has a deadline. Proposal and preference endpoints validate input as in AC-F02 and AC-F06. Freeze stores an immutable snapshot. Run, draft review and publish work, and publish is atomic. A published result is readable only by its owner student, its supervisor and the coordinator. Replaying a frozen snapshot five times gives identical pairs. | FR-01, FR-02, FR-04, FR-06, FR-08, FR-10, AC-F01, AC-F02, AC-F04, AC-F06, AC-F10, AC-N05 |
| MVP-5 | Student client | Must Have | Nurzhan | Screens 1 and 2 of the prototype run against the backend. The proposal form enforces the limits of AC-F02 with field-level messages. After submit the student sees up to 5 recommendations with score and model version, reorders and submits 1 to 5 distinct supervisors. Loading, error, no-candidates, unsupported-input and closed-deadline states are implemented. After publication the student sees their own result or the unmatched outcome. The flow can be completed with the keyboard only. | FR-02, FR-05, FR-06, FR-10, NFR-04 |
| MVP-6 | Coordinator client | Must Have | Nurzhan | Screen 3 of the prototype runs against the backend. The coordinator sees the cycle state, freezes inputs, starts a run, reviews assignments, unmatched students, quota usage and first-choice share, and publishes. Publish is disabled while the validator reports a violation. | FR-04, FR-08, FR-09, FR-10 |
| MVP-7 | Delivery workspace | Must Have | Dias, all members | `main` is protected as described in [WORKFLOW.md](WORKFLOW.md). The pull request template is merged. Every ticket of [BACKLOG.md](BACKLOG.md) is on the board with the required fields. README links to the documents of this iteration. The ticket-linked commit rule applies from 2026-12-22. | AO-2, SC-2, SC-3 |
| MVP-8 | Reproducible setup and CI | Should Have | Dias | The README setup steps work on a clean checkout. A GitHub Actions workflow runs the tests on every pull request and is a required check on `main`. | NFR-08 |
| MVP-9 | Supervisor result view | Should Have | Nurzhan | After publication a supervisor sees only their own assigned students. Profile text and capacity come from seeded data. Other supervisors' data is not reachable. | FR-10, AC-F10 |
| MVP-10 | Relevance interviews and policy decision register | Should Have | Nurzhan | At least 3 interviews are recorded in [02-relevance-interviews.md](02-relevance-interviews.md) with date and anonymous label (target 5). The validation matrix and the 11 policy decisions are updated. Unreached groups are marked open. | SC-7 |

If capacity runs short, the first item to cut is MVP-9, then MVP-8. The checklist in the pull request template stays as the manual quality gate when MVP-8 is cut.

## 3. Deferred features

All rows have the priority Won't Have (v1). "v1" means the initial release of this iteration.

| ID | Feature | Rationale for deferral | Planned for |
|---|---|---|---|
| MVP-11 | Supervisor self-service profile and capacity editing (FR-03 screen) | Seeded profiles are enough to prove the slice. Editing needs the coordinator's approval flow, and who sets capacity is policy decision 7, not asked yet. | Iteration 3 |
| MVP-12 | CSV export (FR-11) and audit log (FR-12) | Required for the diploma release but not for showing the slice. Both use the cycle and run identifiers that the slice creates, so they are cheaper to add after it. | Iteration 3 |
| MVP-13 | GPA in ranking and tie-breaking | Use and source of GPA are not approved (decision 2, not asked yet). FR-07 requires GPA disabled until then. | After approval |
| MVP-14 | Manual reassignment (FR-13), notifications (FR-14), scenario comparison (FR-16) | Should and Could in the specification. Each needs the working slice first. | Iteration 3 or later, first to be cut |
| MVP-15 | Model and algorithm comparison on held-out AITU data, weight sensitivity (FR-15, AC-F15) | Needs authorized historical data and expert labels. The specification allows an offline report as fallback. | Evaluation iteration |
| MVP-16 | Support statements for Russian and Kazakh | No evaluation corpus exists. Both languages stay unverified (proposal section 6.1). | With the evaluation |
| MVP-17 | Separate microservice deployments | The component diagram defines logical boundaries. The proposal does not require separate deployment (section 7.3). One FastAPI application keeps the boundaries and cuts integration work. | Not planned |
| MVP-18 | Performance, load and backup rehearsal (AC-N03, NFR-06) | Needs the full workflow and a reference environment. | Final iteration |
| MVP-19 | University SSO, ERP or Platonus sync, native mobile apps, HR and payroll (FR-17) | Excluded from the diploma MVP in proposal section 6.3. | Not planned |

## 4. Risks of putting deferred features into v1

The three people have roughly 6 weeks, and the critical path runs through MVP-1, MVP-2 and MVP-4 (matching, validator, backend), which MVP-5 and MVP-6 consume. Adding MVP-11 to MVP-14 would put about the same work again on the same three people. MVP-13 and MVP-15 would be built on assumptions that the coordinator has not approved, so they could be wrong and would have to be redone. A visible, tested slice is worth more for the diploma than a wider set of unfinished features.

## 5. Scope change control

After 2026-12-22 the MVP changes only through a pull request that edits this file. The pull request names the item, the reason, the trade-off (what is removed or delayed) and the ticket. It needs approval from two members. The change is also noted in the iteration review.
