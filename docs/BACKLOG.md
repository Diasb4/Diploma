# Backlog: Iteration 2

Version: 1.0, 2026-12-15. Window: 2026-12-16 to 2027-01-26. Each entry below becomes one ticket on the board under the rules of [WORKFLOW.md](WORKFLOW.md). The backlog ID (B-nn) goes into the ticket description. The board key (MAS-n) is added to the board mapping at the end of this file when the tickets are created.

Sizes are for one person including review rework: S is up to 1 working day, M is 2 to 3 days, L is 4 to 5 days. For the load figures below S counts as 1 day, M as 2.5 and L as 4.5. Priority P1 is a Must Have item or a checkpoint, P2 is a Should Have item or housekeeping. CLO Tag follows the rule in [WORKFLOW.md](WORKFLOW.md), section 4. Success criteria (SC), MVP items and requirements are defined in [CHARTER.md](CHARTER.md), [MVP.md](MVP.md) and [06-requirements-spec.md](06-requirements-spec.md). Defect IDs (F, D) are defined in [PRIOR_WORK.md](PRIOR_WORK.md), section 6. The row numbers refer to the diagnostic table in section 5 of [TECHNICAL_AUDIT_2026-11-01.md](TECHNICAL_AUDIT_2026-11-01.md).

## 1. Index

| ID | Title | Assignee | Priority | CLO Tag | Due | Size | Start column | Depends on |
|---|---|---|---|---|---|---|---|---|
| B-01 | Protect main and configure board limits | Dias | P1 | CLO3 | 2026-12-22 | S | Charter & Setup | none |
| B-02 | Populate the board from the backlog | Nurzhan | P1 | CLO3 | 2026-12-22 | M | Charter & Setup | none |
| B-03 | Decide the open draft pull requests | Nurzhan | P2 | CLO3 | 2026-12-22 | S | Charter & Setup | none |
| B-04 | Correct the documentation defects of the baseline | Ardak | P2 | CLO3 | 2027-01-05 | M | Charter & Setup | none |
| B-05 | Agree the API contract for the slice | Dias | P1 | CLO3 | 2026-12-29 | M | To Do (MVP) | none |
| B-06 | Validate policy weights, quota and preference lists | Ardak | P1 | CLO3 | 2026-12-29 | S | To Do (MVP) | none |
| B-07 | Match on accepted pairs only with exact score ordering | Ardak | P1 | CLO3 | 2027-01-05 | M | To Do (MVP) | B-06 |
| B-08 | Build the independent validator and corrected metrics | Ardak | P1 | CLO3 | 2027-01-12 | M | To Do (MVP) | B-07 |
| B-09 | Return recommendations from one model manifest | Ardak | P1 | CLO3 | 2027-01-12 | L | To Do (MVP) | none |
| B-10 | Create the backend skeleton, schema and seeded accounts | Dias | P1 | CLO3 | 2027-01-05 | M | To Do (MVP) | B-05 |
| B-11 | Add cycle, proposal, recommendation and preference endpoints | Dias | P1 | CLO3 | 2027-01-12 | M | To Do (MVP) | B-05, B-06, B-10 |
| B-12 | Add freeze, run, review and publish endpoints | Dias | P1 | CLO3 | 2027-01-15 | L | To Do (MVP) | B-07, B-08, B-11 |
| B-13 | Build the student proposal screen with recommendations | Nurzhan | P1 | CLO3 | 2027-01-12 | L | To Do (MVP) | B-05 |
| B-14 | Build the preference list and result screens | Nurzhan | P1 | CLO3 | 2027-01-15 | M | To Do (MVP) | B-05, B-13 |
| B-15 | Build the coordinator allocation screen | Nurzhan | P1 | CLO3 | 2027-01-15 | M | To Do (MVP) | B-05 |
| B-16 | Add CI and a reproducible setup | Dias | P2 | CLO3 | 2027-01-12 | M | To Do (MVP) | B-10 |
| B-17 | Build the supervisor result view | Nurzhan | P2 | CLO3 | 2027-01-21 | S | To Do (MVP) | B-12 |
| B-18 | Run and record relevance interviews | Nurzhan | P2 | CLO1 | 2027-01-12 | M | To Do (MVP) | none |
| B-19 | Integrate the slice and write the smoke test | Ardak | P1 | CLO3 | 2027-01-21 | M | To Do (MVP) | B-12, B-14, B-15 |
| B-20 | Run the mid-iteration sync and the supervisor consultation | Dias | P1 | CLO1, CLO3 | 2027-01-05 | S | Charter & Setup | none |
| B-21 | Hold the iteration review and demo | Nurzhan | P1 | CLO1, CLO3 | 2027-01-26 | M | Charter & Setup | B-19 |

Load by person: Dias 16.5 days (B-01, B-05, B-10, B-11, B-12, B-16, B-20), Ardak 15.5 days (B-04, B-06, B-07, B-08, B-09, B-19), Nurzhan 19 days (B-02, B-03, B-13, B-14, B-15, B-17, B-18, B-21). The total is 51 days against about 90 working days (3 people, 30 weekdays each between 2026-12-16 and 2027-01-26, public holidays not removed), which is 57%. The remainder is held for review, rework and other course work. The P2 tickets are cut first if the checkpoint of 2027-01-05 shows less capacity than planned.

## 2. Tickets

### B-01 Protect main and configure board limits

Traces to: SC-2, SC-3, MVP-7. Closes D-9.

Acceptance criteria:
- `gh api repos/Diasb4/Diploma/branches/main --jq .protected` returns `true`.
- The protection settings equal the table in [WORKFLOW.md](WORKFLOW.md), section 2, except the status check, which is added by B-16.
- Merge commit is the only allowed merge method and head branches are deleted after merge.
- An annotated tag `iteration-2-baseline` points to `62a10af104b280145b77f337164751a13de8cb49`.
- The board has the five columns of [WORKFLOW.md](WORKFLOW.md), section 4, with the limits In Progress 5 and Review / QA 3, the Priority values P1 and P2, and the field CLO Tag with the values CLO1 and CLO3.

### B-02 Populate the board from the backlog

Traces to: SC-2, MVP-7. Closes D-8.

Acceptance criteria:
- Tickets B-03 to B-21 exist on the board. Each has a title without a number, the description template of [WORKFLOW.md](WORKFLOW.md), section 4, with the acceptance criteria of this file, and a value in Assignee, Priority, CLO Tag and Due Date.
- Each ticket sits in the start column named in the index. Nobody holds more than 2 tickets in In Progress and Review / QA.
- A pull request adds the board mapping (backlog ID to board key) at the end of this file.
- A screenshot of the board is attached to the pull request.

### B-03 Decide the open draft pull requests

Traces to: SC-2. Closes D-10.

Acceptance criteria:
- Pull request #15 is reviewed by Ardak and merged, or closed with a written reason.
- Pull request #16 is merged after a review or closed with a written reason.
- No draft pull request without a ticket is open on 2026-12-22.

### B-04 Correct the documentation defects of the baseline

Traces to: SC-4. Closes D-1, D-2, D-3, D-4, D-6, D-7.

Acceptance criteria:
- Each member has the same group in `README.md`, `PRE_DEFENSE_PLAN.md`, `docs/supervisor-feedback.md` and `docs/youtrack-management.md`, matching the university roster.
- `grep -rn d3be81d README.md PRE_DEFENSE_PLAN.md docs/` returns no line that names it as the Iteration 1 tag commit, and the documents name `6ed762b`.
- A link check over the Markdown files reports no link to `prototype/` or to the deleted PDF.
- The number of compared systems and sources in `README.md` equals the numbers in `docs/03-literature-review.md` and `docs/04-existing-systems.md`.
- The seven unnumbered duplicates are removed after the link check, and the numbered set stays.
- `build_consolidated_report.py` is either regenerated from the current documents or deleted, and the pull request says which and why.

### B-05 Agree the API contract for the slice

Traces to: SC-6, MVP-4, MVP-5, MVP-6, FR-01, FR-02, FR-04, FR-06, FR-08, FR-10.

Second owner: Nurzhan.

Acceptance criteria:
- `prototypes/api-contracts.md` lists, for each step of the scenarios S-1, S-2, S-3, C-2, C-3 and the publish step of C-4, the path, method, allowed role, request body, response body and error codes 400, 401, 403, 404 and 409 where they apply.
- Every endpoint has a JSON request and response example that the client can use as a fixture.
- The field limits of AC-F02 and AC-F06 are written into the contract.
- Nurzhan and Ardak approve the pull request.

### B-06 Validate policy weights, quota and preference lists

Traces to: SC-5, MVP-1, FR-07, FR-08. Closes F07, F08, F14. Audit rows 8, 9 and 10.

Acceptance criteria:
- Weights that do not sum to 1, and four weights of 0, raise a named error. They are not replaced by 0.25 each.
- A supervisor with `quota=0` is accepted and never matched. A student without GPA is accepted when GPA is disabled.
- Duplicate supervisor IDs, more than 5 IDs and an empty list raise a named error.
- `use_topsis` and `min_quota` are removed from the policy model or rejected with a message that says they are not supported.
- One test per case, each failing on the baseline and passing after the change.

### B-07 Match on accepted pairs only with exact score ordering

Traces to: SC-5, MVP-1, FR-08, AC-F07, AC-F08, AC-N05. Closes F01, F05. Audit rows 1, 2, 3 and 6.

Acceptance criteria:
- A student is never assigned a supervisor outside their submitted list. The reproduction of F01 returns an unmatched student with a reason.
- The order of the student's list is kept. A student who lists A then B with total scores 0.2 and 0.9 is assigned A.
- Two students with equal scores and one place give the same result for every input order. Ties are broken by exact score, enabled GPA, accepted time and stable ID.
- Scores 0.80001 and 0.80002 are ordered correctly, because nothing is rounded before sorting.
- Unmatched students are returned with a reason.
- Five replays of the same frozen input give identical pairs and unmatched lists.

### B-08 Build the independent validator and corrected metrics

Traces to: SC-5, MVP-2, FR-09, AC-F08, AC-F09. Closes F02, F03, F09. Audit row 4.

Acceptance criteria:
- The validator takes frozen lists and supervisor rankings and imports no allocator code. A test checks the imports.
- It reports capacity violations, duplicate assignments, eligibility violations and blocking pairs against the submitted lists.
- It reports 0 violations and 0 blocking pairs on the fixtures normal, shortage, popular supervisors, quota 0, short lists and equal scores.
- It flags a hand-built unstable fixture.
- Coverage, first-choice share and top-3 share use the eligible cohort including unmatched students as the denominator. 6 first choices among 10 students give 0.60. An empty denominator returns N/A.

### B-09 Return recommendations from one model manifest

Traces to: SC-5, MVP-3, FR-05, AC-F05. Closes F04, F06, F13 and D-5. Audit rows 5, 7 and 11.

Acceptance criteria:
- A response lists up to 5 eligible supervisors in semantic-score order. Ties are broken by supervisor ID.
- The response names the backend, the model ID, the revision and the preprocessing that produced it.
- A fallback to TF-IDF appears in the response and never happens silently.
- The score of a pair does not change when another profile is added to the batch. A test uses the stub vectors of audit row 7.
- Empty or unusable text returns a named error.
- `README.md` and `docs/05-technology-selection.md` name the same model as the manifest.

### B-10 Create the backend skeleton, schema and seeded accounts

Traces to: SC-6, MVP-4, FR-01, AC-F01, NFR-01.

Acceptance criteria:
- `backend/` starts with the documented command on a clean checkout with PostgreSQL 16.
- A migration creates users, cycles, proposals, preferences, snapshots, runs and results.
- A seed script creates one coordinator, at least 3 supervisors and at least 5 students with synthetic data and no real names.
- A request without credentials returns 401. A request with the wrong role returns 403. A request for another student's data is refused. One test exists per rule.

### B-11 Add cycle, proposal, recommendation and preference endpoints

Traces to: SC-6, MVP-4, FR-02, FR-04, FR-05, FR-06, AC-F02, AC-F06. Closes the API side of F08.

Acceptance criteria:
- A coordinator creates a cycle with a deadline.
- A student creates, edits and submits one proposal per cycle. Title, abstract and keywords follow AC-F02 and each violation returns a field-level error.
- The recommendation endpoint returns the output of B-09.
- The preference endpoint accepts 1 to 5 distinct eligible supervisors and rejects duplicates, 6 or more IDs and unknown IDs. A new submission replaces the old list in one transaction.
- Writes after the deadline are refused with a message that names the closed cycle.

### B-12 Add freeze, run, review and publish endpoints

Traces to: SC-5, SC-6, MVP-4, FR-04, FR-08, FR-09, FR-10, AC-F04, AC-F09, AC-F10, AC-N05, NFR-02.

Acceptance criteria:
- Freeze stores an immutable snapshot. A second freeze and any edit after the freeze are refused.
- Run applies B-07 to the snapshot and stores the policy and model versions with the result. Five replays give identical pairs.
- The draft endpoint returns assignments, unmatched students with reasons, quota use per supervisor and the first-choice share.
- Publish runs the validator of B-08 first and refuses with 422 when it reports a violation.
- Publish is atomic. A test that forces a failure in the middle leaves no partial result.
- A published result is readable by its student, by its supervisor and by the coordinator, and by nobody else.

### B-13 Build the student proposal screen with recommendations

Traces to: SC-6, MVP-5, FR-02, FR-05, NFR-04.

Acceptance criteria:
- The form follows wireframe 01 and enforces the limits of AC-F02 with a text message next to each field.
- After submit the screen shows up to 5 recommendations with score and model version.
- The states loading, error with retry, no candidates, unsupported input and closed deadline exist and are covered by component tests.
- The flow can be completed with the keyboard only, with visible focus and labelled controls.
- The screen has no horizontal scroll at 360 and 1440 pixels.

### B-14 Build the preference list and result screens

Traces to: SC-6, MVP-5, FR-06, FR-10, NFR-04.

Acceptance criteria:
- The list follows wireframe 02. A supervisor moves with the pointer and with up and down buttons on the keyboard.
- The screen allows 1 to 5 distinct supervisors and prevents duplicates and a sixth entry with a message.
- The student can submit again before the deadline.
- After publication the student sees only their own result, or the unmatched outcome with its reason. Before publication the screen says that nothing is published.
- The same states and widths as B-13.

### B-15 Build the coordinator allocation screen

Traces to: SC-6, MVP-6, FR-04, FR-08, FR-09, FR-10.

Acceptance criteria:
- The screen follows wireframe 03 and shows the cycle state with the actions freeze, run and publish.
- The draft shows assignments, unmatched students with reasons, quota use per supervisor and the first-choice share.
- Publish is disabled with a visible reason while the validator reports a violation, and asks for confirmation otherwise.
- The flow works with the keyboard only and has no horizontal scroll at 360 and 1440 pixels.

### B-16 Add CI and a reproducible setup

Traces to: SC-5, MVP-8, NFR-08.

Acceptance criteria:
- A workflow job named `tests` runs `python -m pytest tests -q` on every pull request and on pushes to `main`.
- After the merge, `tests` is a required status check on `main`.
- The setup steps in `README.md` start the backend and the frontend on a clean checkout. `.env.example` exists, `.env` is ignored, and no secret is committed.

### B-17 Build the supervisor result view

Traces to: SC-6, MVP-9, FR-10, AC-F10.

Acceptance criteria:
- After publication a supervisor sees only the students assigned to them.
- The profile and capacity come from the seeded data.
- A route that belongs to another supervisor is refused in the UI and by the API.
- The view works with the keyboard only.

### B-18 Run and record relevance interviews

Traces to: SC-7, MVP-10.

Acceptance criteria:
- At least 3 interviews are recorded in [02-relevance-interviews.md](02-relevance-interviews.md) with date and anonymous label. The target is 5: 3 students, 1 supervisor, 1 coordinator.
- Each record states the role and what was asked. The repository holds no names or contact details of interviewees.
- The validation matrix H1 to H6 and the 11 policy decisions name the interview that answers them.
- A group that could not be reached by 2027-01-12 is marked open with the reason.

### B-19 Integrate the slice and write the smoke test

Traces to: SC-6, MVP-4, MVP-5, MVP-6.

Acceptance criteria:
- A script runs the scenarios S-1, S-2, S-3, C-2, C-3 and the publish step of C-4 on seeded accounts against the running stack and ends with exit code 0.
- The script includes requests from a wrong role and from a wrong owner and checks that they are refused.
- The log of a run on a clean checkout is attached to the pull request.
- Defects found are written as tickets and each Must Have defect is closed before B-21.

### B-20 Run the mid-iteration sync and the supervisor consultation

Traces to: SC-1, SC-2, SC-4, SC-8. Closes D-11.

Acceptance criteria:
- The sync of 2027-01-05 checks [PRIOR_WORK.md](PRIOR_WORK.md) against the repository. The output of the commands in its section 1 is pasted into the pull request.
- Open blockers are listed with an owner and a date. Completed tickets are compared with [MVP.md](MVP.md).
- A cut decision is written into [MVP.md](MVP.md) if the remaining work exceeds the remaining capacity.
- The consultation with the academic supervisor has an entry in [supervisor-feedback.md](supervisor-feedback.md) with the date, what was shown and the decisions. The entry says so if the supervisor gave no answer.
- The checkpoint log in [WORKFLOW.md](WORKFLOW.md) is updated.

### B-21 Hold the iteration review and demo

Traces to: SC-1 to SC-8.

Acceptance criteria:
- The slice is demonstrated live on a clean checkout, from the student proposal to the published result.
- `docs/ITERATION_REVIEW.md` lists SC-1 to SC-8 one by one with the result and a link to the evidence.
- The file also holds the audit command output of [WORKFLOW.md](WORKFLOW.md), section 7, a count of merged pull requests and reviews per member, the handoffs that happened, and the trade-offs taken.
- Each Must Have item that is not Done is moved to the next iteration with a written trade-off in [MVP.md](MVP.md).

## 3. Board mapping

| Backlog ID | Board key |
|---|---|
| B-01 | MAS-18 |
| B-02 | MAS-19 |
| B-03 | MAS-20 |
| B-04 | MAS-21 |
| B-05 | MAS-22 |
| B-06 | MAS-23 |
| B-07 | MAS-24 |
| B-08 | MAS-25 |
| B-09 | MAS-26 |
| B-10 | MAS-27 |
| B-11 | MAS-28 |
| B-12 | MAS-29 |
| B-13 | MAS-30 |
| B-14 | MAS-31 |
| B-15 | MAS-32 |
| B-16 | MAS-33 |
| B-17 | MAS-34 |
| B-18 | MAS-35 |
| B-19 | MAS-36 |
| B-20 | MAS-37 |
| B-21 | MAS-38 |
