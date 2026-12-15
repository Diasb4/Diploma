# Individual Responsibilities

Version: 1.0, 2026-12-15. Applies to Iteration 2 (2026-12-16 to 2027-01-26).

Related documents: [CHARTER.md](CHARTER.md), [MVP.md](MVP.md), [BACKLOG.md](BACKLOG.md), [WORKFLOW.md](WORKFLOW.md), [PRIOR_WORK.md](PRIOR_WORK.md).

## 1. Roles

| Member | Role | Primary area | Key artifacts and tickets | CLO |
|---|---|---|---|---|
| Dias Tursynbai | Team lead, backend, repository admin | Scope approval, backend and API, repository and board administration, contact with the academic supervisor | `docs/CHARTER.md` and `docs/MVP.md` approval, `backend/`, B-01, B-05, B-10, B-11, B-12, B-16, B-20 | CLO1, CLO3 |
| Ardak Avissauly | Matching and ML | Allocation policy, matching, validator, metrics, recommendations, baseline corrections, integration test | `src/`, `tests/`, B-04, B-06, B-07, B-08, B-09, B-19 | CLO3 |
| Nurzhan Zhumabekov | Frontend and UX, research, documentation | Student and coordinator clients, relevance interviews, charter documents, prior-work snapshot, board population, evidence package | `docs/CHARTER.md`, `docs/MVP.md`, `docs/PRIOR_WORK.md`, `docs/WORKFLOW.md`, `docs/BACKLOG.md`, `frontend/`, B-02, B-03, B-13, B-14, B-15, B-17, B-18, B-21 | CLO1, CLO3 |

## 2. Responsibility matrix

R does the work, A is accountable and has the final say (one per row), C is consulted before the work is final, I is informed afterwards.

| Deliverable | Dias | Ardak | Nurzhan | Tickets | CLO |
|---|---|---|---|---|---|
| Project Charter | A | C | R | none, bootstrap | CLO1 |
| Agreed MVP | A | C | R | none, bootstrap | CLO1 |
| Prior-Work Snapshot | C | C | A, R | none, bootstrap | CLO3 |
| Workflow rules and pull request template | A | C | R | none, bootstrap | CLO3 |
| Repository protection and board settings | A, R | I | I | B-01 | CLO3 |
| Board population and hygiene | C | I | A, R | B-02 | CLO3 |
| Decision on open draft pull requests | I | C | A, R | B-03 | CLO3 |
| Baseline documentation corrections | I | A, R | C | B-04 | CLO3 |
| API contract | A, R | C | R | B-05 | CLO3 |
| Policy validation, matching, validator and metrics | C | A, R | I | B-06, B-07, B-08 | CLO3 |
| Recommendations and model manifest | I | A, R | C | B-09 | CLO3 |
| Backend, database and endpoints | A, R | C | I | B-10, B-11, B-12 | CLO3 |
| Student, coordinator and supervisor clients | C | I | A, R | B-13, B-14, B-15, B-17 | CLO3 |
| CI and reproducible setup | A, R | C | I | B-16 | CLO3 |
| Relevance interviews | C | I | A, R | B-18 | CLO1 |
| Integration and smoke test | A | R | C | B-19 | CLO3 |
| Mid-iteration sync and supervisor consultation | A, R | C | C | B-20 | CLO1, CLO3 |
| Iteration review, demo and evidence package | A | R | R | B-21 | CLO1, CLO3 |

## 3. Governance duties

Dias: holds the repository admin rights and applies the settings of [WORKFLOW.md](WORKFLOW.md), section 2. Keeps the board configuration. Reviews Ardak's pull requests. Holds the contact with the academic supervisor and records each consultation in [supervisor-feedback.md](supervisor-feedback.md). Takes over a review when the assigned reviewer is absent for more than 2 working days.

Ardak: reviews Nurzhan's pull requests. Keeps the regression tests green and watches the `tests` check once it is required. Re-runs the commands of [PRIOR_WORK.md](PRIOR_WORK.md), section 1 at the mid-iteration sync and reports any difference.

Nurzhan: reviews Dias's pull requests. Keeps the board current: at the start of each week he checks that every ticket in In Progress has a branch and a draft pull request, that the limits of [WORKFLOW.md](WORKFLOW.md) hold and that due dates are filled. Keeps the checkpoint log. Assembles the evidence package for the review.

All members: move their own tickets the same day the state changes. Answer a review request within 2 working days. Do not merge their own pull request. Name the ticket in every branch, commit and pull request title.

## 4. Backups and handoffs

The backup of an area is the person who reviews its pull requests, because that person already knows the code.

| Area | Primary | Backup |
|---|---|---|
| Backend, API, repository administration | Dias | Nurzhan |
| Allocation core, validator, recommendations, integration test | Ardak | Dias |
| Clients, documentation, board, interviews | Nurzhan | Ardak |

Handoff protocol when a member is unavailable for more than 24 hours:

1. The member writes in the team channel and puts a comment on each of their tickets in In Progress and Review / QA: current state, branch name, last commit, next step and open questions.
2. If the member cannot do this, the backup reads the ticket, the branch and the draft pull request. Every draft pull request therefore carries a status checklist that its author updates at the end of each working day.
3. The backup continues on the existing branch and does not open a second one. The team lead confirms the new assignee on the ticket and the former assignee stays named in a comment. The personal limit of 2 may be exceeded by 1 until the member is back.
4. Reviews of the absent member's pull requests go to the third member.
5. Actions that need repository admin rights wait for Dias. Ticket B-01 moves all of them before 2026-12-22, so later waits are rare.
6. When the requirements change during the iteration, the change goes through a pull request to [MVP.md](MVP.md) with two approvals and a written trade-off, as described in that file, section 5.

## 5. Evidence of individual contribution

A reviewer can count the work of each member without asking the team.

Commits per author since the start of the iteration:

```
git shortlog -sn --no-merges --since='2026-12-16' main
```

Merged pull requests per author:

```
gh api 'repos/Diasb4/Diploma/pulls?state=closed&per_page=100' --jq '.[] | select(.merged_at != null and .merged_at >= "2026-12-16") | [.user.login, .number, .title] | @tsv'
```

Approvals per reviewer on one pull request (replace `<n>`):

```
gh api repos/Diasb4/Diploma/pulls/<n>/reviews --jq '.[] | [.user.login, .state] | @tsv'
```

Tickets per assignee on the board: the YouTrack search `project: MAS for: <login>`.

GitHub logins: Dias Tursynbai `Diasb4`, Ardak Avissauly `Ardakkkkk1`, Nurzhan Zhumabekov `Nurzhan-Zhumabekov`.
