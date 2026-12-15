# Prior-Work Snapshot

Snapshot date: 2026-12-15

Repository: https://github.com/Diasb4/Diploma (branch `main`, public)

Baseline commit: `62a10af104b280145b77f337164751a13de8cb49`, 2026-11-01 17:31 +0500, "Remove obsolete wireframe files and update project structure", author Dias Tursynbai

Iteration 1 tag: `prob-period-1`, lightweight, points to `6ed762be18b504bfe3e305b4031afa95f363788a` (2026-10-22)

This document records the state of the project before any change of Iteration 2. Facts come from the repository, the GitHub API and the YouTrack board on the snapshot date. Section 1 gives the commands that reproduce the numbers.

## 1. Baseline and verification

On 2026-12-15 `main` pointed to the baseline commit. No commit had reached `main` for 44 days.

Commands, run in a fresh clone:

```
git clone https://github.com/Diasb4/Diploma.git && cd Diploma
git rev-parse 62a10af                          # 62a10af104b280145b77f337164751a13de8cb49
git ls-tree -r --name-only 62a10af | wc -l     # 70
git rev-list --count 62a10af                   # 68
git rev-parse prob-period-1^{commit}           # 6ed762be18b504bfe3e305b4031afa95f363788a
git merge-base --is-ancestor 62a10af main && echo baseline-in-main
git checkout 62a10af && python -m pytest tests -q   # 9 passed
```

The test run needs the packages from `requirements.txt` (NumPy, SciPy, scikit-learn, Pydantic, pytest). On 2026-12-15 it ended with `9 passed` in 1.66 s with Python 3.13, NumPy 2.5.5, SciPy 1.18.1, scikit-learn 1.10.0, Pydantic 2.14.4 and pytest 9.2.0. The audit of 2026-11-01 got the same count on Python 3.14 in 16.29 s.

History of `main` at the baseline: 68 commits, of which 51 are not merge commits (Nurzhan Zhumabekov 30, Dias Tursynbai 14, Ardak Avissauly 7) and 17 are merge commits. Between the tag and the baseline there is one commit. It deleted the Iteration 1 PDF and the `prototype/` directory (`prototypes/` stays), added the technical audit, changed `requirements.txt` and added a trailing blank line to the source and test files.

## 2. Work completed before Iteration 2

Iteration 1 ran from 2026-10-07 to 2026-10-22. It delivered documentation, a design package and a Python prototype of the allocation core. No part of it runs as a web application.

| Area | Where | State at the baseline |
|---|---|---|
| Proposal | `docs/01-proposal.md` | Scope, MVP boundary, out-of-scope list, deployment assumptions |
| Relevance evidence | `docs/02-relevance-interviews.md` | Survey of 12 students (2026-10-13), hypotheses H1 to H6, 11 policy decisions marked "Not asked yet". No supervisor or coordinator interview. |
| Literature review | `docs/03-literature-review.md` | 15 papers, search done in October 2026 |
| Existing systems | `docs/04-existing-systems.md` | Five systems compared, one of them (ProjectAlloc) not verified |
| Technology selection | `docs/05-technology-selection.md` | Embedding and matching options compared, BAAI/bge-m3 named as the primary model |
| Requirements | `docs/06-requirements-spec.md` | 17 functional requirements (FR-01 to FR-17), 8 non-functional (NFR-01 to NFR-08), acceptance criteria AC-F01 to AC-F12, AC-F15, AC-N01 to AC-N05 |
| Verification plan | `docs/07-verification-plan.md` | Evaluation and test plan |
| Supervisor consultations | `docs/supervisor-feedback.md` | Three consultations (2026-10-10, 2026-10-16, 2026-10-21), written by the team lead, no sign-off stored in the repository |
| Technical audit | `docs/TECHNICAL_AUDIT_2026-11-01.md` | Written in Russian by the team lead: seven committee remarks, defects F01 to F14, six of them P0, a table of 11 reproduced cases, a plan A01 to A15 |
| Board notes | `docs/youtrack-management.md` | Board and milestone description |
| Diagrams | `diagrams/` | Use case diagrams (overview, student, supervisor, coordinator), system context, component diagram, actor scenarios S-1 to S-3, P-1, P-2, C-1 to C-4 |
| Prototype specification | `prototypes/` | Three wireframes (student proposal, student preferences, coordinator allocation) and API contracts |
| Allocation prototype | `src/`, `experiments/`, `tests/` | 1351 lines of Python (matching, scoring, embeddings, generator, metrics, engine), a comparison experiment that needs PuLP, 3 test files with 9 tests |

Seven documents exist twice under different names with identical bytes: `01-proposal.md` and `project-proposal.md`, `02-relevance-interviews.md` and `relevance-interviews.md`, `03-literature-review.md` and `literature-review.md`, `04-existing-systems.md` and `existing-systems.md`, `05-technology-selection.md` and `technology-comparison.md`, `06-requirements-spec.md` and `requirements.md`, `07-verification-plan.md` and `evaluation-plan.md`.

## 3. State of the repository and the board

| Item | State on 2026-12-15 |
|---|---|
| Branch protection on `main` | None. `branches/main` reports `protected: false`, no rulesets. |
| Merge methods | Merge commit, squash and rebase are all allowed. Branches are not deleted after merge. |
| Direct commits to `main` | Five non-merge commits reached the first-parent line without a pull request: `8a03eb9` and `9a3ce32` (2026-10-07), `92db69d` and `6ed762b` (2026-10-22), `62a10af` (2026-11-01), all by Dias. |
| Pull requests | 16 in total. #1 closed without merge. #2 to #14 merged (13). #15 and #16 are open drafts without a review. |
| Reviews on merged pull requests | 9 of 13 have a recorded approval (8 by Ardak, 1 by Nurzhan). #4, #9, #10 and #11 have none. |
| Pull request template | None. No `.github/` directory. |
| CI | No workflow (`actions/workflows` reports 0). |
| Branches | 16 remote branches, none with application code (no `package.json`, `Dockerfile`, API or database code on any of them). |
| YouTrack board | Kanban board with columns Queue, Development (WIP limit 5), Review, Done. 11 issues (MAS-3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14), all Done, last created 2026-10-07, last resolved in mid-October. No open issue. The Due Date field is empty on all issues. For 9 of the 11 the number in the title differs from the issue ID. |
| Pull request titles | Mostly `MAS-<n>: <summary>`, where the number is the one written in the board ticket title. That number differs from the board issue ID for 9 of the 11 issues, so a pull request cannot be matched to its ticket by number alone. |

## 4. What does not exist

- No API, no database schema, no web client. The second milestone in `docs/youtrack-management.md` (a local prototype with live student proposal submission, planned for 2026-11-20) has no deliverable on `main` or on any remote branch.
- No interview with a supervisor or a coordinator. The 11 policy questions (weights, GPA use, capacities, deadlines, tie-breaking) have no answer from the department.
- No evaluation on AITU data and no real inference of the chosen embedding model. The default scoring path of the code uses TF-IDF.
- No CI, no protected branch, no pull request template.

## 5. Reproduced check

The audit's main finding F01 was reproduced on 2026-12-15 with the snippet from section 5 of the audit. A student whose preference list contains only supervisor A is assigned supervisor B (`[('s', 'B')]`). This breaks AC-F07 and AC-F08, and it is why PO-1 of the charter exists.

## 6. Known defects and what happens to each

Code defects follow the numbering of the audit (section 4). "Ticket" refers to entries in [BACKLOG.md](BACKLOG.md). A decision not to fix an item in this iteration is written in the last column.

| ID | Defect | Resolution |
|---|---|---|
| F01 | Pairs outside the student's list are allowed, order of the list is lost | Ticket B-07 |
| F02 | Checker verifies total score, not the strict submitted and supervisor rankings | Ticket B-08 |
| F03 | Top-1 and top-3 divide by assigned students, empty sets return 0 instead of N/A | Ticket B-08 |
| F04 | Cosine rescaling depends on the batch | Ticket B-09 |
| F05 | Combined score is rounded before sorting, ties depend on input order | Ticket B-07 |
| F06 | Recommendations sorted by total score, AC-F05 requires semantic score | Ticket B-09 |
| F07 | `quota=0` rejected | Ticket B-06 |
| F08 | Duplicates, more than 5 IDs, empty lists and missing GPA handled wrongly | Ticket B-06, API side in B-11 |
| F09 | Base validation misses list membership and eligibility | Ticket B-08 |
| F10 | Greedy and MILP baselines ignore the eligible set | Decision: both stay comparison baselines in `experiments/`, outside this iteration (FR-15 is out of scope). Revisit in the evaluation iteration. |
| F11 | Reported execution time excludes embedding, scoring and validation | Decision: performance tests are out of scope (AC-N03). The number is not quoted as an end-to-end result. |
| F12 | Gini coefficient computed on pair utilities, per-supervisor loads missing | Decision: moved to the evaluation iteration together with FR-15. |
| F13 | Empty text raises `empty vocabulary` | Ticket B-09 |
| F14 | `use_topsis` and `min_quota` have no effect | Ticket B-06 (remove the options or reject them with a clear message) |
| D-1 | Student groups swapped in `README.md`, `PRE_DEFENSE_PLAN.md`, `docs/supervisor-feedback.md` and `docs/youtrack-management.md` (the SE-2420 and SE-2411 labels) | Ticket B-04 |
| D-2 | `d3be81d` is named as the Iteration 1 tag commit in several documents, the tag points to `6ed762b` | Ticket B-04 |
| D-3 | README and docs point to the removed `prototype/` directory and the deleted PDF | Ticket B-04 |
| D-4 | README says four systems and 14 sources, the documents say five systems and 15 papers | Ticket B-04 |
| D-5 | The embedding model differs between README (MiniLM and rubert-tiny2), `docs/05` (bge-m3) and the code default (`paraphrase-multilingual-MiniLM-L12-v2` with TF-IDF as the working path) | Ticket B-09 decides the manifest and aligns `README.md` and `docs/05-technology-selection.md` with it |
| D-6 | Seven duplicate document pairs | Ticket B-04 (keep the numbered set, remove the copies after checking links) |
| D-7 | `build_consolidated_report.py` contains hard-coded text and tables that the audit reports as outdated (reported in audit section 4, not re-checked here) | Ticket B-04 |
| D-8 | Board titles carry numbers that differ from IDs, Due Date empty, no WIP limit outside Development | Convention in [WORKFLOW.md](WORKFLOW.md), section 4, applied to the board by ticket B-02 |
| D-9 | `main` unprotected, direct commits, merged pull requests without review | Ticket B-01 |
| D-10 | Open drafts #15 and #16 without review | Ticket B-03 |
| D-11 | No supervisor sign-off in `docs/supervisor-feedback.md` | Mid-iteration checkpoint, ticket B-20 |

## 7. Initial risks

| ID | Risk | Likelihood | Impact | Response |
|---|---|---|---|---|
| R-1 | The critical path runs through one person: the backend (B-10 to B-12) blocks both clients and the smoke test | High | High | Agree the API contract first (B-05), let the clients work against a mock built from it, name a backup for each area in [RESPONSIBILITIES.md](RESPONSIBILITIES.md). |
| R-2 | The coordinator answers none of the 11 policy questions during the iteration | High | Medium | Build with documented defaults that the policy model makes configurable (weights, GPA off). Record every assumption in the decision table. |
| R-3 | Branch protection needs repository admin rights, which only Dias holds | Medium | High | B-01 is due on 2026-12-22. Until then the pull request template and the audit commands in [WORKFLOW.md](WORKFLOW.md) show every violation. |
| R-4 | The real embedding model never runs, so recommendation quality stays unmeasured | Medium | Medium | B-09 reports which backend was used in every response and reports a fallback. No quality claim is made without an evaluation. |
| R-5 | The team has no velocity data, so sizes in the backlog are estimates | High | Medium | Cut order in [MVP.md](MVP.md), re-planning at the checkpoint on 2027-01-05. |
| R-6 | Reviews stall with three people, as the 4 unreviewed pull requests of Iteration 1 show | Medium | High | Reviewer pairing, a two-working-day review limit, merge by someone other than the author, protected `main`. |
| R-7 | Documents contradict each other and the code, which weakens every later claim | High | Medium | B-04, and a rule that a pull request changing behavior updates the document in the same pull request. |
| R-8 | No AITU data and no approval for GPA, so any result comes from synthetic data | High | Medium | Say so in every result. Keep GPA disabled (FR-07). |
