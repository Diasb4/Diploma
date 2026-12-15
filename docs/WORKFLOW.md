# Repository and Board Workflow

Version: 1.0, 2026-12-15. Applies to Iteration 2 (2026-12-16 to 2027-01-26). The rules in sections 2, 3 and 5 are binding for every commit and pull request created from 2026-12-22. The pull request that introduces this file is the one exception, because the board has no tickets before this file is merged.

Related documents: [CHARTER.md](CHARTER.md), [MVP.md](MVP.md), [BACKLOG.md](BACKLOG.md), [RESPONSIBILITIES.md](RESPONSIBILITIES.md), [PRIOR_WORK.md](PRIOR_WORK.md).

## 1. Repository layout

```
README.md             entry point, links to the documents of this iteration
docs/                 charter, MVP, snapshot, workflow, backlog, responsibilities, requirements, evidence
diagrams/             use cases, context, component diagram, actor scenarios
prototypes/           wireframes and API contracts
src/                  allocation core (Python): models, scoring, matching, validator, metrics
tests/                unit and regression tests for src/
experiments/          comparison scripts, not part of the product
backend/              FastAPI application, imports src/ (created by ticket B-10)
frontend/             Next.js web client (created by ticket B-13)
.github/              pull_request_template.md, workflows/ (workflow added by ticket B-16)
```

`backend/` and `frontend/` do not exist yet. Their names are fixed here so that two tickets never create competing directories.

## 2. Branches and pull requests

Protected `main`. The repository settings below are applied by the repository admin (Dias) in ticket B-01. A reviewer checks them with the commands in section 7.

| Setting | Value |
|---|---|
| Require a pull request before merging | on |
| Required approving reviews | 1 |
| Dismiss stale approvals when new commits are pushed | on |
| Require conversation resolution before merging | on |
| Require status check `tests` | on, after ticket B-16 is merged |
| Include administrators | on |
| Allow force pushes and deletion of `main` | off |
| Allowed merge method | merge commit only (squash and rebase off) |
| Delete head branch after merge | on |

Rules for contributors:

1. One ticket, one branch, one pull request. A ticket that needs more than 3 working days is split into smaller tickets.
2. Branch name: `MAS-<id>-<short-description>`, lowercase with hyphens. `<id>` is the number in the YouTrack issue ID (the field next to the ticket title), never a number typed into the title. Example: for ticket MAS-31 "Validate policy weights" the branch is `MAS-31-validate-policy-weights`.
3. Branch from the current `main`. Merge `main` into the branch when it falls behind. Do not rebase or force-push a branch that someone else has checked out.
4. Open the pull request as a draft with the first push. Mark it ready for review when the acceptance criteria of the ticket are met and the checklist of the template is filled.
5. Keep a pull request to the ticket. Target size is up to 300 changed lines without generated files. Anything unrelated goes into its own ticket.
6. Nobody pushes to `main`. A broken `main` is repaired by a revert pull request with its own ticket.
7. Do not commit secrets, `.env` files, personal data of students or interviewees, or build output.

## 3. Commits and pull request titles

Commit message: `MAS-<id>: <summary in the imperative mood, up to 72 characters>`. The body explains why when the diff does not.

Pull request title: the same format, with the summary of the ticket. Example: `MAS-31: Validate policy weights`.

The merge commit created by GitHub contains the branch name, so it carries the ticket ID as well.

A pull request description follows `.github/pull_request_template.md`: ticket link, what changed, which success criteria, MVP items and requirements it traces to, test evidence, checklist.

Traceability chain: success criterion in [CHARTER.md](CHARTER.md), then MVP item in [MVP.md](MVP.md), then backlog entry in [BACKLOG.md](BACKLOG.md) and the ticket created from it, then pull request, then commits. Each backlog entry lists its criterion, MVP item and requirements. Each ticket repeats them in its description.

## 4. Board

Board: "Supervisor Selection System: Kanban board" in YouTrack (project MAS), column field `Stage`.

Columns and limits

| Column | Meaning | Today's name | WIP limit |
|---|---|---|---|
| Charter & Setup | Workspace and governance tickets that are ready to start | new column | none |
| To Do (MVP) | Product tickets that are ready to start: acceptance criteria, assignee, priority, due date and CLO tag are set | Queue | none |
| In Progress | A branch exists and a draft pull request is open | Development | 5 on the board, 2 per person |
| Review / QA | The pull request is ready and a reviewer is assigned | Review | 3 on the board |
| Done | The pull request is merged and linked in a ticket comment | Done | none |

The first column is new and the other four are renamed values of the column field `Stage`. Dias, as board owner, makes these changes in ticket B-01. The In Progress limit of 5 exists today under the name Development. The personal limit of 2 counts tickets in In Progress and Review / QA where the person is the assignee. A person does not pull a new ticket while holding 2. A ticket that waits for something outside the team gets the tag `blocked` and a comment that names the blocker. It stays in its column and still counts against the limit.

Custom fields

| Field | Rule |
|---|---|
| Assignee | One person. A ticket shared by two people has the owner as assignee and the second person named in the description. |
| Priority | P1 for a Must Have item of [MVP.md](MVP.md) and for checkpoint tickets. P2 for a Should Have item and for housekeeping. |
| CLO Tag | CLO1 for tickets that plan or change scope: charter, MVP, policy decisions, interviews, scope checks at checkpoints. CLO3 for tickets that set up or use the collaboration tooling or deliver product work through tracked and reviewed pull requests. A ticket may carry both. |
| Due Date | Mandatory before the ticket leaves its ready column. The date is entered in the field and never typed into the title. |
| Stage | The column field. The assignee moves a ticket. Done is set after the pull request is merged. |

Ticket titles carry no numbers. A ticket description follows this template:

```
Backlog ID: B-nn
Traces to: SC-n, MVP-n, FR-nn
Size: S, M or L
Depends on: B-nn or none
Acceptance criteria:
- measurable condition
- measurable condition
```

The backlog ID links a ticket to its entry in [BACKLOG.md](BACKLOG.md). The board key (MAS-n) is recorded next to the backlog ID in the board mapping section at the end of that file, which ticket B-02 adds when the tickets are created.

## 5. Review and merge

- Review pairing: Nurzhan reviews Dias, Ardak reviews Nurzhan, Dias reviews Ardak. When the reviewer is absent for more than 2 working days, the third member takes the review.
- A reviewer answers within 2 working days. The review checks each acceptance criterion of the ticket, runs the tests or reads their output in the pull request, and checks that the documents named in the ticket are updated.
- A pull request that changes the API contract or the allocation policy needs a second approval from the member who consumes it.
- The reviewer who approved merges the pull request. The author does not merge their own pull request.
- Conversations are resolved before the merge. The assignee moves the ticket to Done after the merge and adds the pull request link as a comment.
- There is no bypass. Time pressure does not change these rules. If a checkpoint is at risk, the scope is cut as described in [MVP.md](MVP.md), sections 2 and 5.

## 6. Progress checkpoints

| Date | Checkpoint | Evidence expected |
|---|---|---|
| 2026-12-22 | Workspace ready | Charter and documents merged with two approvals. `main` protected (B-01). Board populated with all tickets, fields, tags and the mapping table (B-02). Open drafts #15 and #16 decided (B-03). |
| 2026-12-29 | Contract agreed | API contract merged (B-05). Policy validation merged (B-06). |
| 2027-01-05 | Mid-iteration sync | [PRIOR_WORK.md](PRIOR_WORK.md) re-checked: the commands of its section 1 still give the recorded values and each defect row has the right status. Blockers in In Progress cleared. Completed items compared with [MVP.md](MVP.md). Every member has a merged pull request and a ticket in Done. B-04, B-07 and B-10 merged. Supervisor consultation held and recorded (B-20). Cut decisions written into [MVP.md](MVP.md) if capacity falls short. |
| 2027-01-12 | Core and API complete | B-08, B-09, B-11, B-13 and B-16 merged. Interview floor of SC-7 met or the gap recorded (B-18). |
| 2027-01-21 | Integration | Smoke test passes on a clean checkout (B-19). All Must Have tickets merged except demo preparation. |
| 2027-01-26 | Iteration review and demo | Live demo, success criteria SC-1 to SC-8 checked one by one, evidence package assembled (B-21). |

The assignee updates the checkpoint log in section 8 in the pull request that closes the last ticket of the checkpoint.

## 7. Audit commands

A reviewer can check every governance rule without trusting this document. Run in a clone of the repository with `gh` authenticated.

Protected `main` (expected: `true`):

```
gh api repos/Diasb4/Diploma/branches/main --jq .protected
```

Settings of the protection (readable with admin rights, expected: values of section 2):

```
gh api repos/Diasb4/Diploma/branches/main/protection
```

Non-merge commits on `main` since the rules apply whose message does not start with a ticket ID (expected: no output):

```
git log main --since='2026-12-22 00:00' --no-merges --format='%h %s' | grep -vE '^[0-9a-f]+ MAS-[0-9]+: '
```

Non-merge commits on the first-parent line of `main`, which means commits that reached `main` without a pull request (expected: no output):

```
git log main --first-parent --no-merges --since='2026-12-22 00:00' --format='%h %an %s'
```

Merged pull requests since the rules apply whose title has no ticket ID (expected: no output):

```
gh api 'repos/Diasb4/Diploma/pulls?state=closed&per_page=100' --jq '.[] | select(.merged_at != null and .merged_at >= "2026-12-22") | select(.title | test("^MAS-[0-9]+: ") | not) | [.number,.title] | @tsv'
```

Approvals and merger for each merged pull request since the rules apply (expected: at least 1 approval, merger is not the author):

```
for n in $(gh api 'repos/Diasb4/Diploma/pulls?state=closed&per_page=100' --jq '.[] | select(.merged_at != null and .merged_at >= "2026-12-22") | .number'); do
  echo "#$n approvals: $(gh api repos/Diasb4/Diploma/pulls/$n/reviews --jq '[.[] | select(.state=="APPROVED")] | length') author/merger: $(gh api repos/Diasb4/Diploma/pulls/$n --jq '[.user.login,.merged_by.login] | @tsv')"
done
```

WIP on the board (YouTrack search, expected: at most 5 results for the first query, at most 3 for the second, and at most 2 per assignee over both):

```
project: MAS Stage: {In Progress}
project: MAS Stage: {Review / QA}
```

## 8. Checkpoint log

| Date | Entry |
|---|---|
| 2026-12-15 | Prior-work snapshot recorded. Charter, MVP, workflow, backlog and responsibilities drafted in the bootstrap pull request. |
