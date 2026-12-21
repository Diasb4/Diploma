# Academic supervisor selection and assignment

Multi-Criteria Academic Supervisor Assignment System (MAS)

Ardak Avissauly, Dias Tursynbai, Nurzhan Zhumabekov

Astana IT University, 12 December 2026

## 2. Literature Review

### 2.1 Scope and source selection

The review examines how earlier work ranks academic expertise, allocates scarce supervision capacity, and evaluates the results. MAS links these decisions because the supervisor who best fits one proposal may also be in demand from many other students. A recommendation model addresses topic fit for an individual student. An allocation mechanism balances the submitted choices of the cohort against eligibility, capacity and supervisor priorities.

We extended the October 2026 search on 12 December 2026 through backward citation tracing and targeted searches of publisher pages, the ACL Anthology, ICLR proceedings and university repositories. Search terms included “student project allocation lecturer preferences,” “student supervisor assignment integer programming,” “advisor recommendation text similarity,” “multilingual text embedding benchmark,” and “weighted sum decision making sensitivity analysis.” We kept journal and conference versions where available and treated preprints and published versions of the same study as one work. We screened for relevance to at least one design or evaluation decision and used published abstracts, accessible full texts and repository copies to establish the comparisons. The synthesis covers 26 peer-reviewed journal or conference articles and one background entry on decision methods [13]. It is a targeted review with no claim of exhaustive database coverage.

### 2.2 Allocation with quotas and preferences

| Study | Approach and finding | Limitation for MAS | Implication for MAS |
|---|---|---|---|
| Gale and Shapley (1962) [1] | Deferred acceptance solves a many-to-one admissions problem when institutions rank applicants and have fixed capacities. The proposing side receives its best stable outcome. | The model takes rankings as inputs and leaves expertise estimation outside its scope. | Use student-proposing deferred acceptance on strict, frozen rankings over acceptable pairs. |
| Abraham et al. (2007) [2] | Linear-time algorithms address student–project allocation with both project and lecturer capacities and lecturer preferences over students. | Their model assumes a project catalog and explicit lecturer-side rankings. | Keep eligibility and capacities explicit. MAS matches students directly to supervisors and constructs the second ranking by policy. |
| Roth and Peranson (1999) [17] | A redesigned medical residency match illustrates how a centralized mechanism can operate at scale when institutional rules and market behavior matter. | Medical placement includes complications such as couples and has no thesis-topic signal. | Document institutional constraints and test actual input rules before relying on a theoretical guarantee. |
| Manlove et al. (2022) [3] | Exact and approximation algorithms address maximum-cardinality stable matching when lecturers rank projects. Stable solutions in that variant can differ in size. | Its hardness results are specific to the project-ranking model. | Test coverage directly. Keep joint supervision and linked project quotas outside the one-supervisor MVP. |
| Olaosebikan and Manlove (2022) [4] | An algorithm finds a super-stable matching or determines that none exists in student–project allocation with ties. | Super-stability can fail to exist. Its definition differs from stability after deterministic tie resolution. | Record precise scores and a deterministic tie policy so MAS can replay the strict instance it checks. |
| Serek and Zhaparov (2023) [5] | A Kazakhstan-based study compared K-means and one-to-many Gale–Shapley for student–supervisor matching and reported better workload outcomes for its Gale–Shapley setup. | Survey-based criteria and the study's data differ from AITU proposals and research profiles. | Compare preference satisfaction and capacity use separately, using the same eligibility and quota rules for each baseline. |
| Anwar and Bahaj (2003) [18] | Two integer programming models formalize project allocation subject to practical constraints and illustrate deployment in engineering education. | A project-based objective depends on what choices and scores the institution records. Stability needs its own conditions. | Keep an integer programming comparator with a stated objective and run the same independent stability check. |
| Calvo-Serrano et al. (2017) [27] | A mixed-integer model incorporates preferences for projects, academics and subject categories in a chemical engineering case. | The institution supplies projects and categories. Semantic similarity to student-written topics is outside the model. | Use joint constraints at allocation time, and evaluate category or topic alignment as a separate outcome. |
| Ramotsisi et al. (2022) [19] | An engineering-department case used stakeholder input and an integer model to consider preferences and workload together. | The evidence comes from one institutional process with locally elicited criteria. | Interview AITU stakeholders and benchmark the time and quality of their actual process before claiming operational benefits. |
| Sánchez-Anguix et al. (2019) [20] | A genetic algorithm searches for near-Pareto allocations under two-sided topic preferences and lower and upper workload bounds. | The formulation seeks utility and balance. Its results alone do not establish stability under MAS's frozen lists. | Report workload and preference outcomes alongside stability. Compare optimization and greedy baselines without changing publishing rules. |

Deferred acceptance provides a clear publication invariant for the one-to-many model in [1] and [2]. Each student may approach only a mutually eligible supervisor in their submitted order. A blocking pair exists when the student prefers that supervisor to their outcome and the supervisor has a vacancy or would prefer the student to a current assignee. An ILP can raise coverage or optimize a different welfare objective [18], [19], [27]. A genetic algorithm can surface trade-offs among utility and workload [20]. These alternatives answer different questions, so comparisons should disclose the objective, use the same admissible pairs and measure both feasibility and blocking pairs. Report workload and topic fit separately because a stable allocation can have uneven utilization or weak topic alignment.

### 2.3 Expertise retrieval and multilingual evaluation

| Study | Approach and finding | Limitation for MAS | Implication for MAS |
|---|---|---|---|
| Wang et al. (2025) [11] | A Chinese BERT and SimCSE model matched student demand text to advisor records and outperformed TF-IDF on the study's recommendation task. | The reference lists reflect student choices informed by generated profiles. Evaluation took place at one Chinese university and excluded quotas. | Retain TF-IDF as a baseline and distinguish agreement with past decisions from independent relevance judgments. |
| Damayanti et al. (2025) [12] | A lexical pipeline clustered research interests and ranked thesis supervisors with cosine similarity, drawing on 469 records from 21 lecturers. | The evaluation illustrates rankings for a small cohort with limited evidence of generalization. Capacity allocation is outside the pipeline. | Ask supervisors to verify publication-derived profile text and test whether contextual embeddings improve relevance over lexical overlap. |
| Robertson and Zaragoza (2009) [21] | BM25 models lexical relevance with term frequency saturation and document length normalization. | Exact terms can miss paraphrases or translations across different vocabularies. | Use a reproducible lexical comparison. TF-IDF is the first baseline, with BM25 a reasonable additional check. |
| Reimers and Gurevych (2019) [9] | Sentence-BERT encodes texts independently so reusable embeddings support efficient similarity search. | Its benchmark scores give limited evidence about long or multilingual thesis proposals. | Pin preprocessing and model versions and cache the encoded research profiles. |
| Reimers and Gurevych (2020) [22] | Knowledge distillation uses parallel sentences to learn a shared embedding space across languages. | Parallel sentences represent translations. Topic relevance between two different long documents requires a different test. | Check cross-language retrieval separately from advisor relevance. Keep the smaller multilingual MiniLM candidate in the comparison. |
| Chen et al. (2024) [16] | M3-Embedding supports dense, sparse and multi-vector retrieval and inputs up to 8,192 tokens. | Published retrieval results do not measure AITU supervision relevance or acceptable latency on project hardware. | Compare BGE-M3's dense mode with MiniLM and TF-IDF. Measure the quality and runtime trade-off before selecting the release model. |
| Cohan et al. (2020) [23] | SPECTER uses citation links to train document embeddings for scientific-paper tasks. | Citation relatedness and relevance for student supervision measure different things. Unpublished proposals have few or no citation links. | Use scholarly metadata to build and check text inputs, then obtain separate labels for proposal-to-supervisor relevance. |
| Muennighoff et al. (2023) [10] | MTEB compares embeddings across retrieval, similarity and other tasks. Model rankings change by task. | Aggregate performance can hide weak performance in a particular discipline or language. | Use identical candidate sets and report MRR, Recall@k or nDCG by language with the corresponding sample sizes. |
| Enevoldsen et al. (2025) [24] | MMTEB broadens text-embedding evaluation to more than 500 tasks across more than 250 languages. | Broad benchmarks use different input distributions and judgments from AITU thesis supervision. | Evaluate same-language and cross-language cases individually, including Kazakh where adequate authorized examples exist. |
| Goyal et al. (2022) [26] | FLORES-101 provides aligned multilingual translations of sentences from Wikimedia projects for controlled comparisons. | Aligned sentences are shorter and more tightly related than proposals and supervisor profiles. | Use English, Russian and Kazakh rows to check multilingual input and retrieval while collecting academic relevance judgments. |

BGE-M3 is a candidate because it can encode extended proposal and profile text in a common multilingual space [16]. A bi-encoder makes the profile computation reusable [9], [22]. TF-IDF can still be competitive when technical terms match exactly, as the lexical and advisor studies illustrate [11], [12], [21]. The evaluation should keep the same eligible supervisors and text fields for all models. A higher recall on translated FLORES-101 sentences would motivate further testing on local proposals. Topic-fit conclusions require paired academic texts with judgments collected for that task [10], [23], [24], [26].

### 2.4 Decision criteria, fairness, and governance

| Study | Approach and finding | Limitation for MAS | Implication for MAS |
|---|---|---|---|
| Hasan and Schwartz (2019) [14] | Fuzzy AHP elicits criterion weights and TF-IDF or BM25 retrieves PhD supervisors whose profiles fit a research interest. | The tool ranks for one student at a time and holds no cohort-level capacity constraints. | Expose the role of weights and preserve the student's submitted list as the solver input. |
| Liu et al. (2025) [6] | TOPSIS and grey correlation quantify both sides' satisfaction, then optimization models stability-based fairness in graduate-supervisor matching. | The example is small and relies on evaluation inputs from the participants. | Compare with this close precedent. MAS derives topic fit from text and builds a versioned supervisor ranking for deferred acceptance. |
| Taherdoost and Madanchian (2023) [13] | A reference entry surveys families of multi-criteria decision methods, including AHP and TOPSIS. | It provides background on method selection and gives no evidence from supervisor allocation. | Choose a method that fits the requirement for a score the coordinator can inspect and reproduce. |
| García-Cascales and Lamata (2012) [15] | TOPSIS rankings can reverse when alternatives are introduced or removed under some formulations. | The examples do not predict the effect in an AITU cycle. | Use a weighted sum with fixed normalizations to limit candidate-set effects on pair scores. The allocation may still change when a participant is added. |
| Triantaphyllou and Sánchez (1997) [25] | Sensitivity analysis shows how much weights and criterion values can change before decisions reverse. | A threshold for one ranking does not directly show how many assignments change in a capacity-constrained run. | Vary approved weights on a common snapshot and report assignment changes, satisfaction, topic fit and workload. |
| Stelmakh et al. (2021) [7] | PeerReview4All optimizes the quality of review for the paper with the weakest assignment. | Its fairness objective differs from two-sided stability, and each paper can receive more than one reviewer. | Record the lower tail of topic fit and unequal loads alongside blocking pairs. |
| Carpenter et al. (2025) [8] | ALMA combined topic modeling and reviewer optimization and compared operational outcomes with the previous cycle. | Research proposals and reviewer assignments in astronomy differ from thesis supervision at AITU. | Evaluate operational value using coordinator time and documented exceptions when comparable local data become available. |

The weighted sum is appropriate for the proposed MVP because the coordinator can inspect each contribution and reproduce the order with a fixed scale and tie policy [13]–[15], [25]. The working policy combines topic similarity and reciprocal preference position. GPA can enter the score and break ties only after approval. Students still propose in the order they submit. Varying the weights tests how outcomes respond to policy choices. It cannot establish that a weight is appropriate for AITU, which requires stakeholder agreement and scrutiny of who benefits from the change.

### 2.5 Research gap and proposed contribution

Among the closest studies, Liu et al. [6] integrate multi-criteria inputs with a stability-related objective, Wang et al. [11] evaluate text-based advisor retrieval, and Ramotsisi et al. [19] validate an allocation model for a real department. ALMA [8] is a deployed example of expertise retrieval linked to capacity-constrained assignment in another domain. These studies establish precedents for individual parts of MAS. Within the reviewed set, none evaluates the complete proposed combination for AITU. MAS would connect multilingual topic-based recommendations, a versioned supervisor-ranking policy, hard quotas and deferred acceptance on the student's submitted order, with coordinator review and reproducible publication.

The contribution is the design and evaluation of that workflow for a Software Engineering department. Its testable questions are whether the dense model improves topic retrieval over a lexical baseline, which outcomes change when the department varies ranking weights, and whether a coordinator can reproduce and explain an allocation from a frozen snapshot. Public translation data and publication metadata support preliminary pipeline tests. Demonstrating topic relevance and operational value requires authorized local data and stakeholder evidence. The search was selective, so it supports this scoped comparison and leaves room for additional related work.

## References

[1] Gale, D., & Shapley, L. S. (1962). College admissions and the stability of marriage. *The American Mathematical Monthly*, 69(1), 9–15. https://doi.org/10.1080/00029890.1962.11989827

[2] Abraham, D. J., Irving, R. W., & Manlove, D. F. (2007). Two algorithms for the Student-Project Allocation problem. *Journal of Discrete Algorithms*, 5(1), 73–90. https://doi.org/10.1016/j.jda.2006.03.006

[3] Manlove, D., Milne, D., & Olaosebikan, S. (2022). Student-project allocation with preferences over projects: Algorithmic and experimental results. *Discrete Applied Mathematics*, 308, 220–234. https://doi.org/10.1016/j.dam.2020.08.015

[4] Olaosebikan, S., & Manlove, D. (2022). Super-stability in the student-project allocation problem with ties. *Journal of Combinatorial Optimization*, 43(5), 1203–1239. https://doi.org/10.1007/s10878-020-00632-x

[5] Serek, A., & Zhaparov, M. (2023). Algorithm comparison for student-supervisor matching in supervisorship system development: K-Means vs. One-to-Many Gale-Shapley. *Information Sciences Letters*, 12(12), 2417–2425. https://doi.org/10.18576/isl/121205

[6] Liu, X., Yue, Q., Hu, B., & Tao, Y. (2025). Graduate students and supervisors matching decision-making considering stability-based fairness based on TOPSIS and grey correlation degrees. *Scientific Reports*, 15, 22902. https://doi.org/10.1038/s41598-025-00388-6

[7] Stelmakh, I., Shah, N. B., & Singh, A. (2021). PeerReview4All: Fair and accurate reviewer assignment in peer review. *Journal of Machine Learning Research*, 22(163), 1–66. https://www.jmlr.org/papers/v22/20-190.html

[8] Carpenter, J. M., Corvillón, A., & Shah, N. B. (2025). Enhancing peer review in astronomy: A machine learning and optimization approach to reviewer assignments for ALMA. *Publications of the Astronomical Society of the Pacific*, 137, 034501. https://doi.org/10.1088/1538-3873/adb5c1

[9] Reimers, N., & Gurevych, I. (2019). Sentence-BERT: Sentence embeddings using Siamese BERT-networks. *Proceedings of EMNLP-IJCNLP 2019*, 3982–3992. https://doi.org/10.18653/v1/D19-1410

[10] Muennighoff, N., Tazi, N., Magne, L., & Reimers, N. (2023). MTEB: Massive Text Embedding Benchmark. *Proceedings of EACL 2023*, 2014–2037. https://doi.org/10.18653/v1/2023.eacl-main.148

[11] Wang, X., Zhou, J., Jian, L., Yin, Y., & Li, L. (2025). Empowering college students to select ideal advisors: A text-based recommendation model. *Frontiers in Education*, 10, 1673956. https://doi.org/10.3389/feduc.2025.1673956

[12] Damayanti, A., Purwani, F., & Kadafi, M. (2025). A content-based thesis supervisor recommendation system based on research interest clustering and cosine similarity. *JUSIFO: Jurnal Sistem Informasi*, 11(2), 111–120. https://doi.org/10.19109/jusifo.v11i2.27605

[13] Taherdoost, H., & Madanchian, M. (2023). Multi-criteria decision making (MCDM) methods and concepts. *Encyclopedia*, 3(1), 77–87. https://doi.org/10.3390/encyclopedia3010006

[14] Hasan, M. A., & Schwartz, D. G. (2019). A multi-criteria decision support system for Ph.D. supervisor selection: A hybrid approach. *Proceedings of the 52nd Hawaii International Conference on System Sciences*, 1823–1832. https://doi.org/10.24251/HICSS.2019.220

[15] García-Cascales, M. S., & Lamata, M. T. (2012). On rank reversal and TOPSIS method. *Mathematical and Computer Modelling*, 56(5–6), 123–132. https://doi.org/10.1016/j.mcm.2011.12.022

[16] Chen, J., Xiao, S., Zhang, P., Luo, K., Lian, D., & Liu, Z. (2024). M3-Embedding: Multi-Linguality, Multi-Functionality, Multi-Granularity Text Embeddings Through Self-Knowledge Distillation. *Findings of the Association for Computational Linguistics: ACL 2024*, 2318–2335. https://doi.org/10.18653/v1/2024.findings-acl.137

[17] Roth, A. E., & Peranson, E. (1999). The redesign of the matching market for American physicians: Some engineering aspects of economic design. *American Economic Review*, 89(4), 748–780. https://doi.org/10.1257/aer.89.4.748

[18] Anwar, A. A., & Bahaj, A. S. (2003). Student project allocation using integer programming. *IEEE Transactions on Education*, 46(3), 359–367. https://doi.org/10.1109/TE.2003.811038

[19] Ramotsisi, J., Kgomotso, M., & Seboni, L. (2022). An optimization model for the student-to-project supervisor assignment problem: The case of an engineering department. *Journal of Optimization*, 2022, 9415210. https://doi.org/10.1155/2022/9415210

[20] Sánchez-Anguix, V., Chalumuri, R., Aydoğan, R., & Julian, V. (2019). A near Pareto optimal approach to student–supervisor allocation with two sided preferences and workload balance. *Applied Soft Computing*, 76, 1–15. https://doi.org/10.1016/j.asoc.2018.11.049

[21] Robertson, S., & Zaragoza, H. (2009). The probabilistic relevance framework: BM25 and beyond. *Foundations and Trends in Information Retrieval*, 4(1–2), 1–174. https://doi.org/10.1561/1500000019

[22] Reimers, N., & Gurevych, I. (2020). Making monolingual sentence embeddings multilingual using knowledge distillation. *Proceedings of EMNLP 2020*, 4512–4525. https://doi.org/10.18653/v1/2020.emnlp-main.365

[23] Cohan, A., Feldman, S., Beltagy, I., Downey, D., & Weld, D. (2020). SPECTER: Document-level representation learning using citation-informed transformers. *Proceedings of ACL 2020*, 2270–2282. https://doi.org/10.18653/v1/2020.acl-main.207

[24] Enevoldsen, K., Chung, I., Kerboua, I., Kardos, M., Mathur, A., Stap, D., Gala, J., et al. (2025). MMTEB: Massive Multilingual Text Embedding Benchmark. *Proceedings of ICLR 2025*. https://proceedings.iclr.cc/paper_files/paper/2025/file/fc0e3f908a2116ba529ad0a1530a3675-Paper-Conference.pdf

[25] Triantaphyllou, E., & Sánchez, A. (1997). A sensitivity analysis approach for some deterministic multi-criteria decision-making methods. *Decision Sciences*, 28(1), 151–194. https://doi.org/10.1111/j.1540-5915.1997.tb01306.x

[26] Goyal, N., Gao, C., Chaudhary, V., Chen, P.-J., Wenzek, G., Ju, D., Krishnan, S., Ranzato, M., Guzmán, F., & Fan, A. (2022). The Flores-101 evaluation benchmark for low-resource and multilingual machine translation. *Transactions of the Association for Computational Linguistics*, 10, 522–538. https://doi.org/10.1162/tacl_a_00474

[27] Calvo-Serrano, R., Guillén-Gosálbez, G., Kohn, S., & Masters, A. (2017). Mathematical programming approach for optimally allocating students’ projects to academics in large cohorts. *Education for Chemical Engineers*, 20, 11–21. https://doi.org/10.1016/j.ece.2017.06.002
