# Multi-Criteria Academic Supervisor Assignment System (MAS)

> **Bachelor Diploma Project (2026–2027)**  
> **Topic:** Development of a Multi-Criteria System for Selecting and Assigning Academic Supervisors Based on Machine Learning Methods  
> **Institution:** Astana IT University (AITU), Department of Computer Science & Software Engineering  
> **Student Groups:** `SE-2407_SE-2420_SE-2411`  
> **Milestone Tag:** [`prob-period-1`](https://github.com/Diasb4/Diploma/tree/prob-period-1) (Pre-Defense Milestone 1)  

---

## 📌 Project Overview

**MAS** is an automated web platform designed to solve the thesis-supervisor allocation problem at Astana IT University.

Instead of handling applications through scattered Google Forms, manual spreadsheets, and ad-hoc chat requests, the platform combines:
1. **NLP-Based Topic Recommendation:** Multilingual contextual sentence embeddings (Sentence-Transformers) analyze student thesis proposals (title, abstract, keywords) against faculty research profiles and recent publications to recommend the top-5 best-aligned supervisors.
2. **Constrained Matching Optimization:** An extended **Gale-Shapley (Deferred Acceptance)** algorithm distributes students according to their submitted ranked preferences while strictly enforcing faculty supervision quotas (capacities) and guaranteeing weak Pareto stability (zero blocking pairs).
3. **Multi-Criteria Governance:** The department coordinator configures and approves candidate ranking weights (semantic match, student preference rank, and optional GPA weighting) with full auditability and immutable snapshot freezes.

---

## 🎯 Problem Statement, Target Users & Outcomes

### The Problem
Every academic year, thesis allocation runs into recurring systemic bottlenecks:
* **Topic Mismatch:** Students frequently end up with supervisors whose current research has little to do with the student's project idea.
* **Faculty Workload Imbalance:** Highly visible professors receive 20–30 applications against quotas of 3–5 students, while others remain under-subscribed, impairing advising quality.
* **Manual Coordination Overhead:** Department coordinators spend 2 to 3 weeks manually resolving conflicts, reassigning rejected students, and tracking quotas in spreadsheets.

### Target Users
* **Students:** Explore faculty research areas, get automated topic-similarity recommendations, rank 1–5 preferred supervisors, and inspect published results.
* **Supervisors:** Maintain research interests and publication text, propose annual student capacities, and review assigned candidates.
* **Department Coordinators:** Manage allocation cycles, approve quotas and ranking policies, freeze input snapshots, execute batch matching, inspect draft metrics, and export sanitized CSV records.

### Expected Outcomes
* A fully integrated web application with dedicated, role-scoped views for Students, Supervisors, and Coordinators.
* An automated matching service that produces fair, stable allocations with **zero quota violations** and **zero blocking pairs**.
* Significant reduction in allocation time from weeks to minutes, with over **90% of students receiving a top-3 choice**.

---

## 👥 Team Members, Roles & Supervision

| Full Name | Student Group | Engineering Role | GitHub Account |
|---|:---:|---|:---:|
| **Dias Tursynbai** | SE-2407 | **Team Lead / Backend Engineer**<br/>FastAPI backend architecture, PostgreSQL schema, cycle lifecycle, RBAC authorization, Gale-Shapley integration | [@Diasb4](https://github.com/Diasb4) |
| **Ardak Avissauly** | SE-2420 | **Machine Learning & Optimization Engineer**<br/>NLP embeddings (Sentence-Transformers), similarity scoring, MCDM policies, solver benchmarking (MILP vs Gale-Shapley) | Contributor |
| **Nurzhan Zhumabekov** | SE-2411 | **Frontend & UX Engineer**<br/>React / Next.js client, preference ranking UI, coordinator dashboards, PlantUML diagrams, interactive Figma prototypes | [@Nurzhan-Zhumabekov](https://github.com/Nurzhan-Zhumabekov) |

### Academic Supervisor
* **Тулебаев Ерсултан Бахытович**  
  Senior Lecturer, Master of Technical Sciences  
  Astana IT University (AITU)

---

## 🚀 Scope Boundaries & Development Status

### Scope Boundaries
* **In-Scope for Diploma MVP:**
  * Single academic department (Software Engineering at AITU).
  * Single active allocation cycle at a time with immutable frozen snapshots.
  * Role-based access control (Student, Supervisor, Coordinator) using pre-provisioned MAS test accounts.
  * Thesis proposal submission (title, abstract 100–5000 characters, keywords).
  * Multilingual semantic text similarity (Russian, English, Kazakh terminology).
  * Configurable supervisor-side candidate ranking ($w_{\text{topic}} + w_{\text{pref}} + w_{\text{gpa}} = 1.0$).
  * One-to-many student-proposing Gale-Shapley solver with hard capacity constraints.
  * Web interface supporting desktop (1440px) and mobile (360px) viewports without horizontal scroll.
  * Formula-injection-safe CSV export and audit event logging.
* **Explicitly Out-of-Scope (Future Releases):**
  * Direct enterprise SSO / Active Directory integration (deferred to production deployment).
  * Automated synchronization with university ERP / Platonus / 1C / Payroll.
  * Native iOS / Android mobile applications.

### Current Development Status (Pre-Defense 1 Milestone: October 22, 2026)
All 11 mandatory components for Pre-Defense 1 have been completed, verified, and tagged under [`prob-period-1`](https://github.com/Diasb4/Diploma/tree/prob-period-1):

- [x] **Project Proposal & Scope:** Defined problem statement, users, and boundaries ([`docs/01-proposal.md`](docs/01-proposal.md))
- [x] **Evidence of Relevance:** Conducted student survey ($N=12$, mean rating 4.1/5 for system), interview guide ([`docs/02-relevance-interviews.md`](docs/02-relevance-interviews.md))
- [x] **Systematic Literature Review:** Expanded Dec 2026 review covering 26 peer-reviewed articles on SBERT, BGE-M3, MCDM, and Gale-Shapley ([`docs/03-literature-review.md`](docs/03-literature-review.md))
- [x] **Existing Systems Comparison:** Evaluated Google Sheets, Moodle, ProjectAlloc, and MentorCliq across 8 criteria ([`docs/04-existing-systems.md`](docs/04-existing-systems.md))
- [x] **Technology Selection & Trade-Offs:** Documented ADRs for NLP models, solvers, and storage ([`docs/05-technology-selection.md`](docs/05-technology-selection.md))
- [x] **Requirements Specification:** 17 Functional (MoSCoW) and 8 Non-Functional requirements with formal Acceptance Criteria ([`docs/06-requirements-spec.md`](docs/06-requirements-spec.md))
- [x] **Architecture Diagrams:** System Context (Level 1), Component Diagram (Level 2), and Use Case Diagram ([`diagrams/`](diagrams/))
- [x] **UX Wireframes & Prototype:** Screen mockups (SVG/PNG), API contracts, interactive Figma link ([`prototypes/`](prototypes/))
- [x] **Verification & Evaluation Plan:** Testing levels, metrics ($S_1$, $S_3$, Gini, $N_{BP}$), and synthetic benchmark ([`docs/07-verification-plan.md`](docs/07-verification-plan.md))
- [x] **Working Prototype Verification:** End-to-end PostgreSQL, BGE-M3, and Playwright verification log ([`docs/prototype-verification.md`](docs/prototype-verification.md))
- [x] **Project Management & Risks:** Execution plan, peer review pairing, milestone schedule ([`docs/management/PRE_DEFENSE_PLAN.md`](docs/management/PRE_DEFENSE_PLAN.md), [`docs/management/youtrack-management.md`](docs/management/youtrack-management.md))
- [x] **Supervisor Feedback Log:** Consultation records with Тулебаев Е.Б. ([`docs/management/supervisor-feedback.md`](docs/management/supervisor-feedback.md))
- [x] **Reports & Presentations:** Compiled DOCX report, PPTX decks, and research archive ([`deliverables/`](deliverables/))

---

## 🛠 Selected Technology Stack

* **Backend & API Layer:** Python 3.11+, FastAPI (async Starlette engine), Pydantic V2, SQLAlchemy
* **Database & Persistence:** PostgreSQL 16 with `pgvector` extension for high-performance vector indexing
* **Machine Learning / NLP:** Sentence-Transformers (`paraphrase-multilingual-MiniLM-L12-v2`, `cointegrated/rubert-tiny2`), PyTorch, Scikit-learn (TF-IDF fallback)
* **Optimization & Solvers:** One-to-many Extended Gale-Shapley (Deferred Acceptance with Quotas), SciPy MILP / PuLP (HiGHS solver) for benchmark comparisons
* **Frontend Client:** React, Next.js (TypeScript), Tailwind CSS
* **Design & Wireframes:** Figma Interactive Prototype, PlantUML
* **Testing & Quality:** Pytest, PyMuPDF, ReportLab
* **Project Tracking:** YouTrack (Cloud), Git & GitHub

---

## 📂 Repository Directory Layout

```text
Diploma/
├── README.md                                    # Project overview and quickstart
├── requirements.txt                             # Python dependencies
├── compose.yaml                                 # Docker Compose for PostgreSQL 16
├── src/                                         # Application & ML core source code
│   ├── backend/                                 # FastAPI API, PostgreSQL, auth, BGE-M3 pipeline
│   ├── models/                                  # Domain Pydantic models
│   ├── nlp/                                     # Semantic vectorization engine (SBERT / TF-IDF)
│   ├── scoring/                                 # Multi-criteria evaluation (MCDM / TOPSIS)
│   ├── matching/                                # Allocation solvers (Gale-Shapley, MILP, Greedy)
│   ├── evaluation/                              # Metrics (Satisfaction, Gini, Blocking pairs)
│   ├── generator/                               # Synthetic university dataset generator
│   └── engine.py                                # High-level MatchingEngine facade
├── frontend/                                    # Next.js 15 + TypeScript + Tailwind UI
├── tests/                                       # Unit, integration & Playwright browser tests
│   ├── test_nlp.py
│   ├── test_scoring.py
│   ├── test_matching.py
│   ├── test_backend_pipeline.py
│   ├── test_backend_integration.py
│   └── test_browser_demo.py
├── experiments/                                 # Empirical benchmarking & retrieval scripts
│   ├── allocation_comparison.py
│   ├── starter_retrieval.py
│   ├── topic_retrieval.py
│   ├── requirements.txt
│   └── results/                                 # Saved benchmark JSON outputs
├── scripts/                                     # Operational & report-build scripts
│   ├── start_demo.ps1
│   ├── verify_demo.ps1
│   └── build_consolidated_report.py
├── data/                                        # Datasets (model cache gitignored)
│   └── starter/                                 # FLORES-101 EN/RU/KK subset
├── docs/                                        # Canonical project documentation (deduplicated)
│   ├── 01-proposal.md
│   ├── 02-relevance-interviews.md
│   ├── 03-literature-review.md
│   ├── 04-existing-systems.md
│   ├── 05-technology-selection.md
│   ├── 06-requirements-spec.md
│   ├── 07-verification-plan.md
│   ├── prototype-verification.md
│   └── management/                              # Pre-defense plan, YouTrack & supervisor logs
│       ├── PRE_DEFENSE_PLAN.md
│       ├── youtrack-management.md
│       └── supervisor-feedback.md
├── diagrams/                                    # PlantUML sources & rendered SVG/PNG exports
├── prototypes/                                  # Wireframes (SVG/PNG), API contracts & Figma link
└── deliverables/                                # Compiled reports, presentations & archives
    ├── MAS_Diploma_Report.docx
    ├── MAS_Supervisor_Defense.pptx
    ├── presentation_revised.pptx
    └── MAS_Research_Materials.zip
```

---

## 🔗 Project Tracking & External Links

* **YouTrack Board:** [diploma-aitu-2027.youtrack.cloud/projects/MAS](https://diploma-aitu-2027.youtrack.cloud/projects/MAS) (Project Key: `MAS`)
* **Interactive Figma Prototype:** [Figma MAS Workspace](https://www.figma.com/design/9CgkSjXyeDTuWuDcsW6W8A) (Public view access enabled for committee)
* **GitHub Repository:** [https://github.com/Diasb4/Diploma](https://github.com/Diasb4/Diploma)
* **Verified Milestone Tag:** [`prob-period-1`](https://github.com/Diasb4/Diploma/tree/prob-period-1)

### Iteration 2 documents (2026-12-16 to 2027-01-26)

* [Project Charter](docs/CHARTER.md)
* [Agreed MVP](docs/MVP.md)
* [Prior-Work Snapshot](docs/PRIOR_WORK.md)
* [Repository and board workflow](docs/WORKFLOW.md)
* [Backlog](docs/BACKLOG.md)
* [Individual responsibilities](docs/RESPONSIBILITIES.md)

---

## 💻 Local Setup & Testing Instructions

### Working pre-defense prototype (Next.js + FastAPI + PostgreSQL)

The browser client is available in `frontend/` and connects to the FastAPI service in `src/backend/`. The prototype supports all three participant roles, the allocation lifecycle and coordinator review, publication, CSV export and audit records. The selected local BGE-M3 model runs offline after a one-time download of about 2.3 GB. TF-IDF remains available for baseline testing.

On Windows, start Docker Desktop and run the following from the repository root in an activated Python environment. Node.js 20+ and Python 3.11+ are required.

```powershell
pip install -r requirements.txt
python -m src.backend.manage fetch-model
powershell -ExecutionPolicy Bypass -File scripts/start_demo.ps1
```

Open the application at [http://127.0.0.1:3000](http://127.0.0.1:3000). Swagger API documentation is at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs). The startup script installs frontend dependencies if necessary, builds Next.js, starts a dedicated local PostgreSQL database, creates synthetic data on its first run and generates a shared demo account password stored in the local ignored `.env.demo` file under `MAS_DEMO_PASSWORD`. Keep this file for later sessions with the same database. The setup is intended for local demonstration only.

#### Pre-defense demo sequence

| Account | Action |
|---|---|
| `demo-student-1` | Submit the prepared thesis proposal, inspect BGE-M3 recommendations, add supervisors and reorder preferences. Submit the list. |
| `demo-supervisor-4` | Inspect or update the research profile and proposed capacity. |
| `demo-coordinator` | Approve the pending capacity for the data-science supervisor, save the ranking policy (0.6 topic weight and 0.4 preference weight), freeze inputs and run allocation. |
| `demo-coordinator` | Inspect the draft metrics, validate capacity, eligibility, uniqueness and stability, publish the allocation, export CSV and open the audit log. |
| `demo-student-1` and `demo-supervisor-2` | Open published personal results. |

The fixture contains six students and four supervisors, including competing preferences and one incomplete student submission. All accounts, topics and research profiles in it are synthetic. A coordinator can reopen an unpublished frozen cycle to change inputs and freeze a new snapshot. Previous snapshots and runs are retained for authorized replay and audit.

Stop the demo servers while preserving the local database:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start_demo.ps1 -Stop
```

To run with the TF-IDF baseline, pass `-Model tfidf` to the startup script. For manual setup against an existing PostgreSQL database, set `MAS_DATABASE_URL`, run `python -m src.backend.manage init-db`, create accounts using `python -m src.backend.manage create-account`, and start Uvicorn (`src.backend.main:app`) and the Next.js client (`npm run dev` in `frontend/`). Set `MAS_EMBEDDING_MODEL=bge-m3` in the backend environment to use the locally cached neural model. The default backend configuration is TF-IDF. `MAS_MODEL_CACHE` optionally overrides the model cache directory.

#### Reproduce the complete browser verification

The test runner uses a separate disposable PostgreSQL container and a fresh synthetic fixture. It starts temporary local servers on ports 8000 and 3000, builds the frontend, drives Chromium through the role-specific workflow, verifies the CSV and role-specific results, saves screenshots, and stops its own services.

```powershell
pip install playwright
python -m playwright install chromium
cd frontend
npm ci
cd ..
powershell -ExecutionPolicy Bypass -File scripts/verify_demo.ps1 -Model bge-m3
```

Stop the persistent demo before running the test runner, because the two setups use the same browser and API ports. The browser test also checks responsive page widths of 1440 and 360 pixels. The PostgreSQL integration test verifies transactional operations, access control, immutable snapshots, failed-run recovery and publication. See [Prototype verification](docs/prototype-verification.md) for measured evidence and the remaining evaluation scope.

The frozen inputs retain the actual model revision, preprocessing version, candidate scores, strict rankings and accepted preference order. GPA is disabled pending approval of its data source and scale. Production deployment, language-specific academic relevance and full performance and accessibility verification remain separate diploma acceptance tasks.

### 1. Prerequisites
* Python 3.11, 3.12, 3.13, or 3.14
  * Git
  * Node.js 20+ and Docker Desktop for the full browser prototype

### 2. Environment Setup
```bash
# Clone the repository
git clone https://github.com/Diasb4/Diploma.git
cd Diploma

# Create and activate virtual environment
python -m venv .venv

# On Linux / macOS:
source .venv/bin/activate
# On Windows (PowerShell):
.venv\Scripts\Activate.ps1

# Install core dependencies
pip install -r requirements.txt
```

### 3. Running Automated Tests
Run the automated pytest test suite to verify matching invariants, text similarity bounds, and multi-criteria scoring:
```bash
python -m pytest tests/ -v
```
Unit tests run without a database. Database and browser integration tests require their explicit local test environments, as configured by `scripts/verify_demo.ps1`.

### 4. Running the Matching Simulation Benchmark
Execute the multi-scenario allocation benchmark comparing Gale-Shapley against MILP and Greedy baselines:
```bash
python experiments/allocation_comparison.py
```

### 5. Re-generating the Consolidated Pre-Defense PDF Report
To rebuild the official 18-page PDF report matching `prob-period-1`:
```bash
python scripts/build_consolidated_report.py
```
Output generated: `SE-2407_SE-2420_SE-2411_Tursynbai_ProbPeriod1.pdf`

---

## 📋 Git Workflow & Peer Review Policy

* Direct pushes to `main` are strictly prohibited.
* Features and documentation are developed in dedicated branches: `MAS-<id>-<description>`.
* Every Pull Request requires mandatory review and approval before merging:
  * **Dias's PRs** ➔ Reviewed & Approved by **Nurzhan**
  * **Nurzhan's PRs** ➔ Reviewed & Approved by **Ardak**
  * **Ardak's PRs** ➔ Reviewed & Approved by **Dias**
* All commits follow the format: `MAS-<id>: <Imperative summary of work>`.
* Merged PRs are linked directly to the corresponding YouTrack issue before closing.
* The full rules for Iteration 2 (protected `main`, board limits, review pairing, audit commands) are in [docs/WORKFLOW.md](docs/WORKFLOW.md).
