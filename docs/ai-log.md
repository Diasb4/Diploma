# AI Use Log (PA1)

- **Project:** Multi-Criteria Academic Supervisor Assignment System (MAS)
- **Repository:** https://github.com/Diasb4/Diploma
- **Student:** Ardak Avissauly (SE-2411, `@Ardakkkkk1`)
- **Assessment:** PA1. Problem Definition and Related Work
- **Date:** 2026-12-20

## 1. Tools and Usage

| Tool | Purpose | Files | Verification |
|---|---|---|---|
| ChatGPT / Claude | Structuring Markdown documents, editing English wording, scaffolding the synthetic solver benchmark | `docs/03-literature-review.md`, `docs/05-technology-selection.md`, `docs/07-verification-plan.md`, `experiments/allocation_comparison.py` | Checked papers against full texts and DOIs; ran `allocation_comparison.py` locally over 5 seeds; addressed team review comments (`51a1748`, `a4c8fdf`, `1503aab`, `0938253`). |
| Google Antigravity | Summarizing existing repository deliverables (commits, PRs `#9`–`#11`, 8 PR reviews), checking DOIs/URLs, and formatting the concise PA1 Word report and IEEE references | `PA1_Report_Ardak_Avissauly_SE-2411_clean.docx`, `docs/ai-log.md` | Verified all commit SHAs, PR numbers, group (`SE-2411`), survey and benchmark figures, technical wording, and all 17 IEEE citations (`[1]`–`[17]`). |

## 2. Key Prompts

1. **Literature review (`MAS-3`):** Organize a comparative table and gap summary for 15 peer-reviewed papers on stable matching (Gale-Shapley, SPA, ties), semantic text embeddings (SBERT, MTEB, advisor recommenders), and MCDM (AHP, TOPSIS rank reversal), keeping all findings tied to the source papers.
2. **Technology comparison (`MAS-4`):** Compare NLP embeddings (TF-IDF, MiniLM-L12-v2, BAAI/bge-m3, OpenAI API), allocation algorithms (Gale-Shapley, PuLP/HiGHS ILP, greedy), and storage options (PostgreSQL + pgvector, ChromaDB, MongoDB) against MAS requirements, and scaffold a 5-seed Python benchmark script.
3. **Verification plan (`MAS-5`):** Draft unit, integration, E2E, and load test specifications, tie-breaking fixtures, and evaluation metrics (Top-k Recall, First-Choice Satisfaction, Coverage, blocking pairs) without unverified quality claims.
4. **PA1 report condensing and formatting:** Help condense my existing repository deliverables (`MAS-3`, `MAS-4`, `MAS-5`, commits, PRs, and reviews) into a short English Word report aligned with the PA1 rubric, link shared team documents without retelling them, and check IEEE formatting and DOIs for all 17 references.
