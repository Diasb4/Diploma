# Working prototype verification

**Date:** 18 December 2026  
**Environment:** Windows 11, Python 3.14.7, Node.js 24.19.0, Next.js 15.5.29, PostgreSQL 16, Chromium (Playwright)  
**Embedding device:** CPU, Intel64 Family 6 Model 154  
**Model:** `BAAI/bge-m3@5617a9f61b028005a4858fdac845db406aefb181`, Sentence-Transformers 6.1.0  
**Dataset:** synthetic six-student, four-supervisor demo fixture

## 1. Verified demonstration

The test executes the browser client against the running FastAPI service and a real isolated PostgreSQL 16 database. It uses the pinned BGE-M3 model locally. The account passwords and database credentials are generated for each test run. The fixture contains synthetic identifiers and research text, including a capacity conflict and an incomplete proposal.

| Workflow | Observed evidence |
|---|---|
| Student sign-in and proposal | The saved draft opened, submission persisted, and three eligible supervisor recommendations appeared with the pinned model version. |
| Preference ordering | The student added two supervisors, moved Software into the first position, submitted the list and verified that its order survived a page reload. |
| Supervisor profile | The supervisor edited proposed capacity and saved the research profile. |
| Coordinator setup | The coordinator approved the fourth capacity and saved policy version v1 with topic weight 0.6 and preference weight 0.4. |
| Snapshot and matching | Inputs froze, the Gale–Shapley run produced a draft and all four validation checks passed. |
| Publication and export | The coordinator published the result, downloaded a CSV with six student rows and saw the publication event in the audit log. |
| Result visibility | The student initially saw an unpublished state, then saw Software as the assigned supervisor at preference rank 1. The supervisor saw the assigned student in their own results. |
| Responsive layout | The student proposal and preference screens and coordinator allocation screen had no horizontal page overflow at 360 CSS px. Desktop verification used 1440 CSS px. |

### Allocation outcomes

| Measure | Observed value |
|---|---:|
| Enrolled students | 6 |
| Eligible students | 5 |
| Assigned | 4 |
| Unmatched | 1 |
| Ineligible | 1 |
| First-choice satisfaction (eligible denominator) | 4 / 5 = 80% |
| Quota usage | 4 / 5 |
| Capacity, eligibility, uniqueness, stability checks | All passed |

These outcomes describe the demonstration fixture. They do not estimate allocation satisfaction for the university's real student cohort.

### Test evidence

Command: `powershell -ExecutionPolicy Bypass -File scripts/verify_demo.ps1 -Model bge-m3`

- Production Next.js build and TypeScript validation succeeded.
- Pytest reported **14 passed** in 18.94 s. The browser smoke test ran with BGE-M3, while the in-process PostgreSQL integration and unit fixtures used TF-IDF for speed and deterministic regression coverage.
- Database integration verified session authentication, role checks, duplicate-enrollment rejection, proposal and preference persistence, rejection of a zero-capacity selection, freeze enforcement, reopening an unpublished cycle, preservation of the earlier snapshot, rejection of an earlier run's publication, recovery of an injected solver failure with the same run ID, atomic publication and idempotence.
- TestClient emitted one dependency deprecation warning relating to `httpx`; test execution completed successfully.

The runner generates screenshots and server logs inside a randomly named `tmp/demo-verification-*` directory. Local evidence for this run is `tmp/demo-verification-401a5f7488a44f51a6cda915b512530c/`. Relevant files include `student-proposal.png`, `student-preferences-mobile.png`, `supervisor-profile.png`, `coordinator-draft.png`, `coordinator-published.png`, `audit-log.png` and `student-result.png`.

## 2. Multilingual embedding diagnostic

The existing starter corpus is the 120-row aligned English, Russian and Kazakh subset of FLORES-101 documented in [data/starter/README.md](../data/starter/README.md). The experiment verifies the dataset checksum against the manifest. Each query searches 120 translation candidates; the expected target has the same original line number. Equal scores receive the pessimistic rank, and a hit requires a positive aligned similarity. Both models use the same preprocessing and candidate pools.

Run `python -m experiments.topic_retrieval --output tmp/topic-retrieval-bge-m3.json` after downloading the pinned BGE-M3 model using `python -m src.backend.manage fetch-model`.

| Direction | TF-IDF Recall@1 | TF-IDF Recall@5 | BGE-M3 Recall@1 | BGE-M3 Recall@5 |
|---|---:|---:|---:|---:|
| English → Russian | 20.00% | 22.50% | 100.00% | 100.00% |
| English → Kazakh | 21.67% | 24.17% | 100.00% | 100.00% |
| Russian → Kazakh | 35.83% | 37.50% | 100.00% | 100.00% |

TF-IDF used word and bigram vectors with scikit-learn 1.9.1. The local BGE-M3 model loaded in 7.835 s on CPU, uses an 8,192-token model limit and cached previously computed embeddings in memory. Its first English→Russian batch took 23.116 s (240 texts); English→Kazakh took 13.072 s (120 additional texts); Russian→Kazakh used cached embeddings. The complete JSON report includes MRR and positive-aligned scores.

The diagnostic measures retrieval of aligned translations. Independently judged academic proposal–supervisor relevance, historical assignment agreement and language-specific release quality require the authorized evaluation data described in [07-verification-plan.md](07-verification-plan.md).

## 3. Prototype boundaries

The implementation uses FastAPI with psycopg, PostgreSQL tables and immutable JSONB snapshots, a local Sentence-Transformers model, the student-proposing Gale–Shapley solver with explicit ordered preferences, and Next.js with TypeScript and Tailwind CSS. Embeddings are computed locally, with a bounded in-memory cache for BGE-M3; the persisted snapshot retains the model revision, preprocessing version, scores and strict rankings.

GPA is currently disabled pending approval of its data source, normalization scale and policy. The browser test demonstrates the three roles at local prototype scale. The full 200-student/25-supervisor concurrent-load protocol, complete permission and accessibility matrices, independent academic recommendation evaluation, deployment transport and recovery checks, and optional manual revision/notification features remain separate requirements for final acceptance. The present verification establishes the working prototype for demonstration, not final production acceptance.
