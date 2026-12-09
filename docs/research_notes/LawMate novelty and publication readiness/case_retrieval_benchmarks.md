# Prior-Case / Legal Case Retrieval Benchmarks Relevant to LawMate (catalogue, as of Oct 2026)

Scope note: the numbers below come from primary sources (overview papers, dataset papers, team papers) wherever possible. The PDFs for AILA 2019, AILA 2020, LeCaRDv2, KELLER, the 2026 charge audit, ECtHR-PCR, LeCoPCR, the COLIEE team papers and the 2025–2026 Indian PCR papers were downloaded and read in full text. Items marked **[unverified]** could not be confirmed from a primary source in this session. **[2025]** and **[2026]** flag recent work.

LawMate reference numbers (from the brief, for comparison): 30 synthetic Kannada FIR queries; 4,210 English judgments; pooled top-5 from 3 systems; 0–3 grades from 2 lawyers; relevant = any lawyer ≥2. Results: nDCG@5 0.648 (LawMate), 0.535 (sections-only), 0.490 (facts-only); P@5 0.740; MRR 0.878.

---

## 1. FIRE AILA 2019 and AILA 2020: precedent and statute retrieval (task setup, best MAP/P@10/BPREF, top methods)

### Takeaway
AILA is the closest Indian analogue to LawMate's query type: short, anonymised natural-language *fact situations* (not full judgments) used to retrieve Supreme Court of India judgments and statutes. But its gold labels are the citations made in the source judgment, not expert pooled grading, and the best official MAP was very low: 0.1492 (2019) and 0.1573 (2020) for precedents, and 0.1566 (2019) and 0.3851 (2020) for statutes. Almost every top system was lexical (BM25, TF-IDF or a language model).

### Cited Findings
**AILA 2019 (FIRE 2019, CEUR-WS Vol-2517)**
- Task 1 (Precedent retrieval): 50 queries, each "describ[ing] (in natural English language) a situation that had led to filing a case in an Indian court". Candidate pool: 2,914 prior case documents from the Supreme Court of India. Task 2 (Statute retrieval): 197 statutes (Sections of Acts), with title and description provided — [Bhattacharya et al., Overview of FIRE 2019 AILA Track](https://ceur-ws.org/Vol-2517/T1-1.pdf)
- Query construction: 50 SC judgments citing any of the 197 statutes were chosen at random. Their facts were extracted manually and anonymised ("P" for persons, "L" for places), and dates and statute mentions were removed. The candidate pool is the union of the prior cases those 50 judgments cite — [AILA 2019 overview](https://ceur-ws.org/Vol-2517/T1-1.pdf)
- Relevance: gold = "prior cases… and statutes… that were actually cited by the lawyers arguing those cases". The organisers call this "curated by law experts" but say that real expert judging "would have required a significant amount of financial resources and time". They also acknowledge that relevant but uncited documents exist and that pooling plus expert judging is future work — [AILA 2019 overview](https://ceur-ws.org/Vol-2517/T1-1.pdf)
- Split: 10 queries were training, and evaluation used the remaining 40. Metrics: MAP (primary), P@10, BPREF, recip_rank (trec_eval). The organisers note that each query has about 10 relevant precedents/statutes on average — [AILA 2019 overview](https://ceur-ws.org/Vol-2517/T1-1.pdf)
- Participation: Task 1 had 23 runs from 9 teams; Task 2 had 19 runs from 8 teams — [AILA 2019 overview](https://ceur-ws.org/Vol-2517/T1-1.pdf)
- Task 1 best: HLJIT2019-AILA task1_2 (IDF keyword extraction + BM25 + weighted reordering). **MAP 0.1492, P@10 0.07, BPREF 0.1286, recip_rank 0.288.** Second: HGC_1 (TF-IDF keywords + VSM), MAP 0.1382. Embedding runs (Doc2Vec, Sent2Vec, FastText, Word2Vec) were all at or below MAP 0.068 — [AILA 2019 overview, Table 1](https://ceur-ws.org/Vol-2517/T1-1.pdf)
- Task 2 best: thuir_legal_2 (query summarisation to ≤200 words with LexPageRank + language-model retrieval). **MAP 0.1566, P@10 0.0975, BPREF 0.0961, recip_rank 0.281** — [AILA 2019 overview, Table 2](https://ceur-ws.org/Vol-2517/T1-1.pdf)
- The organisers' comments: "all [methods] unsupervised"; pre-trained open-domain embeddings "do not perform well"; recip_rank ≈0.28 for both tasks — [AILA 2019 overview](https://ceur-ws.org/Vol-2517/T1-1.pdf)

**AILA 2020 (FIRE 2020, CEUR-WS Vol-2826)**
- The task continues 2019. The AILA 2019 data (50 queries) became training data, with 10 new test queries. 343 documents were added to the prior-case pool (43 relevant to the test queries; 300 distractors chosen at cosine similarity 0.3–0.5), giving **3,257 prior-case documents**. The statute pool stayed at 197 — [Bhattacharya et al., Overview of FIRE 2020 AILA Track](https://ceur-ws.org/Vol-2826/T1-1.pdf)
- Participation: 15 teams and 74 runs across tasks. Task 1a (precedents) had 26 runs from 10 teams; Task 1b (statutes) had 27 runs from 12 teams — [AILA 2020 overview](https://ceur-ws.org/Vol-2826/T1-1.pdf)
- Task 1a best: UB-3 (Univ. of Botswana, Terrier 4.2 KL-divergence model). **MAP 0.1573, BPREF 0.1128, recip_rank 0.238, P@10 0.08** (10 test queries). Best P@10 was 0.10 (fs_hu, LM with Dirichlet smoothing, and LAWNICS_2 topic embedding). Doc2Vec and GloVe runs scored MAP ≤0.0123 — [AILA 2020 overview, Table 1](https://ceur-ws.org/Vol-2826/T1-1.pdf)
- Task 1b best: scnu_1 (BERT). **MAP 0.3851, BPREF 0.3054, recip_rank 0.5615, P@10 0.18.** Runners-up were TF-IDF variants (MAP 0.3423, 0.3383) — [AILA 2020 overview, Table 2](https://ceur-ws.org/Vol-2826/T1-1.pdf)
- AILA 2020 also introduced Task 2, rhetorical role labelling (7 labels; 50 training documents with 9,308 sentences, 10 test documents with 1,905 sentences, labelled by law experts) — [AILA 2020 overview](https://ceur-ws.org/Vol-2826/T1-1.pdf)

**Later work on the AILA data**
- **[2025]** AQgR (Augmented Question-guided Retrieval; arXiv preprint, July 2025) uses LLM-generated legal questions, RAG and structured summaries over "a subset of the FIRE 2019 dataset". It reports **MAP 0.36 and MAR 0.67**, against "the current MAP benchmark of 0.1573". The subset is not the official test protocol, so the comparison is not like-for-like — [Vishnuprabha V et al., arXiv 2508.04710](https://arxiv.org/abs/2508.04710)
- A 2023 study of paragraph-level precedent retrieval on AILA 2019 reported 0.1195 MAP for its own approach versus HLJIT's 0.1492. It also reported that reproducing another published method gave MAP 0.1960, not the claimed 0.58, which suggests that some AILA-based numbers in the literature are unreliable — [Analysing the Resourcefulness of the Paragraph for Precedence Retrieval, arXiv 2308.01203](https://arxiv.org/pdf/2308.01203) (via search summary; the original was not read in full)
- The AILA 2019 data is distributed on Zenodo and GitHub (Law-AI/aila-2019-dataset) — [Zenodo record](https://zenodo.org/records/4063986); [AILA 2020 overview](https://ceur-ws.org/Vol-2826/T1-1.pdf)

### Inferences
- AILA's MAP of about 0.15 is low partly because the gold set is incomplete (citation-based, with relevant uncited cases counted as non-relevant) and partly because of query and document length mismatch. It is **not** evidence that LawMate's nDCG@5 of 0.648 is "4× better". The metrics, gold-construction method and pools differ fundamentally.
- LawMate's corpus reuses 1,456 judgments from FIRE AILA 2019, so AILA is the natural external benchmark. A credible extra experiment would run LawMate's facts-only and LawMate scorers on the official AILA 2019/2020 queries (English facts, statute mentions removed, so the section channel would rely only on recovery from neighbours) and report MAP/P@10/BPREF next to the official tables.
- AILA deliberately *removed* statute mentions from queries. LawMate's "half sections hidden" condition is similar in spirit, and its 0.599 nDCG@5 under hiding is the closer analogue to the AILA setting.

### Gaps
- No AILA precedent-retrieval run used dense multilingual encoders such as e5. All official runs predate them.
- No later peer-reviewed paper reporting a higher score on the *official* AILA 2019/2020 precedent test protocol was found. AQgR is a preprint on a subset.

---

## 2. IL-PCR (U-CREAT, ACL 2023), IL-PCSR (EMNLP 2025), IL-TUR (ACL 2024): datasets, metrics, best numbers

### Takeaway
IL-PCR and IL-PCSR are the main Indian PCR benchmarks. Their **queries are full judgments with citations masked**, not fact descriptions or FIRs. Gold is citation-based, and the headline metric is micro- or macro-F1@K. The best numbers are about 39% micro-F1 (U-CREAT, IL-PCR) and about 43% macro-F1 / 54% MAP (GPT-4.1 reranker, IL-PCSR PCR). IL-PCSR is the only Indian benchmark that explicitly *couples statute retrieval and precedent retrieval*, which is conceptually closest to LawMate's section-weighting idea.

### Cited Findings
**IL-PCR / U-CREAT (Joshi et al., ACL 2023)**
- Corpus: 7,070 English Indian judgments from IndianKanoon. The query pool is the 100 most-cited SC cases plus the cases they cite (1950–2020), split 70/10/20. There are 1,182 query documents (237 test), 8,008 citation links and an average of 6.775 citations per query — [U-CREAT, arXiv 2307.05260](https://arxiv.org/html/2307.05260v1); [ACL Anthology 2023.acl-long.777](https://aclanthology.org/2023.acl-long.777)
- Query form: the full judgment with citation text replaced by a `<CITATION>` marker. Statute text is **not** masked — [U-CREAT](https://arxiv.org/html/2307.05260v1)
- Metric: micro-averaged F1@K, with K chosen on validation — [U-CREAT](https://arxiv.org/html/2307.05260v1)
- Best on IL-PCR: **U-CREAT (BM25 quad-gram over event-filtered docs) micro-F1 39.15% (P 40.12, R 38.22, K=7)**. Word-level BM25 bigram scored 28.59 and unigram 13.85. **SBERT (BERT) scored 5.94** and SBERT DistilRoBERTa 3.91, so off-the-shelf dense encoders performed very poorly on full-document Indian PCR — [U-CREAT, Table 5](https://arxiv.org/html/2307.05260v1)
- On COLIEE'21, U-CREAT (BM25 trigram, event-filtered) scored 27.32 F1, against supervised MTFT-BERT at 22.05 — [U-CREAT](https://arxiv.org/html/2307.05260v1)

**IL-TUR (Joshi, Paul et al., ACL 2024)**
- IL-TUR is a benchmark suite with tasks including CJPE, BAIL, LSI, PCR, summarisation and machine translation. Its PCR task uses IL-PCR (7,070 docs). It states the task as: "Given a query document (without citations)… retrieve the legal documents from the candidate pool that are relevant (and hence can be cited)" — [IL-TUR paper / leaderboard](https://exploration-lab.github.io/IL-TUR/) (full text read; arXiv ID believed to be 2407.05399 **[unverified ID]**)
- IL-TUR best reported baselines: **PCR 39.15% µF1@K (event-based U-CREAT)**; **LSI (statute identification from facts, ILSI 65k samples) 28.08% mF1 (LeSICiN graph model)** — [IL-TUR](https://exploration-lab.github.io/IL-TUR/)
- IL-TUR notes that named entities were anonymised in the PCR dataset and that LSI is "considered" one of the hardest tasks — [IL-TUR](https://exploration-lab.github.io/IL-TUR/)

**[2025] IL-PCSR (Paul et al., EMNLP 2025 main, pp. 14588–14611)**
- 6,271 query judgments (5,021 train / 627 val / 627 test). Candidate pools: **936 statutes** (sections of 92 Central Acts) and **3,183 precedents**, shared across splits. Sources: SC and High Courts via IndianKanoon, 1950–2019 — [IL-PCSR, arXiv 2511.00268](https://arxiv.org/html/2511.00268v1); [ACL Anthology 2025.emnlp-main.738](https://preview.aclanthology.org/setup/2025.emnlp-main.738)
- Queries are full judgments, "because facts are not explicitly demarcated in Indian judgments". Metrics: macro-F1@k, MAP, MRR — [IL-PCSR](https://arxiv.org/html/2511.00268v1)
- Best results (test, %), from a GPT-4.1 reranker whose second-stage prompt exploits statute–precedent dependence:
  - Statute retrieval: **F1 46.11, MAP 61.06, MRR 81.55**
  - Precedent retrieval: **F1 43.31, MAP 54.43, MRR 68.88**
  - Before reranking (Para-GNN + BM25 ensemble): LSR F1 39.44 / MAP 52.13; PCR F1 38.77 / MAP 50.21 / MRR 63.81
  - Best standalone PCR model: BM25 5-gram, F1 33.29
  
  Source: [IL-PCSR](https://arxiv.org/html/2511.00268v1)
- The paper's premise is that "similar cases tend to cite similar statutes", and the gain comes from modelling that dependence — [IL-PCSR](https://arxiv.org/html/2511.00268v1)

**[2025–2026] Other recent work on IL-PCR**
- **[2025]** TraceRetriever (Nigam et al., IIT Kanpur) builds queries from rhetorical-role segments instead of full documents, using BM25 + vector DB + cross-encoder with RRF. On IL-PCR, MAP is 0.3484 with full-document queries (Vector DB) versus 0.3783 with Facts+Issue+Reasoning queries (as summarised in 2610.07437) — [TraceRetriever, arXiv 2508.00679](https://arxiv.org/abs/2508.00679); [Sha et al., arXiv 2610.07437](https://arxiv.org/abs/2610.07437)
- **[2026]** PRecG (Univ. of Delhi / IBM Research, July 2026) builds rhetorical-role-segmented knowledge graphs plus GNN embeddings for precedent similarity on "a benchmark Indian legal dataset" — [PRecG, arXiv 2607.09094](https://arxiv.org/abs/2607.09094) (numbers not extracted **[gap]**)
- **[2026]** Sha et al. (NIT Trichy / NITK Surathkal, arXiv v2 11 Oct 2026) evaluate on the IL-PCR official test collection (**237 queries, 1,727 candidates**). Full-text TF-IDF@10 reached P 0.3154, R 0.5700, MRR 0.7385, MAP 0.4376, nDCG 0.5932, versus BM25 at MAP 0.1492 and nDCG 0.2444. Their final four-stage pipeline scored **micro-F1 0.2549, MRR 0.6081, nDCG@10 0.4187**. They also report that two neural rankers with internal MRR up to 0.97 scored as low as 0.14 MRR on the official labels — [arXiv 2610.07437](https://arxiv.org/abs/2610.07437)
- **[2026] Directly relevant counterpoint:** Sha et al. conclude that "statute similarity is not discriminative" on IL-PCR. The mean importance of Statute–Statute role pairs is almost identical for positives (1.6516) and hard negatives (1.6690). They also note that "a prior case that shares the same statute with the query can be legally irrelevant" — [arXiv 2610.07437](https://arxiv.org/abs/2610.07437)

### Inferences
- IL-PCR numbers are not comparable with LawMate's. The IL-PCR query is a *complete judgment*, already full of legal reasoning and statute text, while LawMate's query is a police FIR narrative in a different language. ECtHR-PCR's authors make the same criticism of IL-PCR-style full-document queries (Section 5).
- IL-PCSR is the best existing evidence that combining statute and precedent signals helps Indian retrieval: the LLM-coupled reranker beat the best ensemble by about 4.5 F1 points on PCR. LawMate's linear mixture of semantic similarity and section coverage is a much simpler version of the same intuition.
- The 2026 "statute similarity is not discriminative" result conflicts in emphasis with LawMate's finding that sections-only is strong (0.535 nDCG@5, not significantly below LawMate). The likely reconciliation is query type. In IL-PCR, nearly all candidates share common statutes (CrPC, Constitution, IPC 302) with full-judgment queries. In LawMate, the FIR's stated sections are a strong offence-type signal over a mixed-offence corpus, much like the charge effect in LeCaRDv2 (Section 7).

### Gaps
- No published IL-PCR result after 2023 clearly exceeds U-CREAT's 39.15 micro-F1 under the IL-TUR leaderboard protocol. The IL-TUR leaderboard itself was not inspected for newer submissions.
- PRecG's metrics and dataset split were not extracted.

---

## 3. CJPE / ILDC (Malik et al., ACL 2021): what it is and whether it is used for retrieval

### Takeaway
ILDC is a judgment-*prediction* corpus (Court Judgment Prediction and Explanation). It defines no retrieval task, and no retrieval use of it was found. In LawMate, the 632 CJPE judgments serve only as extra corpus documents.

### Cited Findings
- ILDC contains about 35k Indian Supreme Court cases annotated with original court decisions. A separate test set carries gold explanations from legal experts. The task is CJPE: predict the outcome and explain it. The best model reached about 78% accuracy, against 94% for experts. A hierarchical occlusion model provides explanations — [Malik et al., ILDC for CJPE, arXiv 2105.13562](https://arxiv.org/abs/2105.13562)
- IL-TUR includes CJPE as a decision-making task (prediction + explanation) alongside PCR — [IL-TUR](https://exploration-lab.github.io/IL-TUR/)
- The fetched abstract defines no retrieval task for ILDC — [arXiv 2105.13562](https://arxiv.org/abs/2105.13562)

### Inferences
- In a write-up, CJPE should be described as "a source of SC judgments", not as a retrieval benchmark. It provides no relevance labels relevant to LawMate.

### Gaps
- Exact ILDC subset sizes (ILDC_single, ILDC_multi, ILDC_expl) were not verified in this session. The commonly cited total is 34,816 **[unverified]**.

---

## 4. COLIEE Task 1 (legal case retrieval) state of the art through 2026

### Takeaway
COLIEE Task 1 (Canadian Federal Court; the query is a full case and gold is "noticed"/cited cases) is scored by micro-F1 over a retrieved set. Winning F1 has stayed in the 0.30–0.44 range for years: about 0.30 (2023), 0.4432 (2024), 0.3353 (2025) and 0.4220 (2026). Recent winners combine BM25/lexical prefiltering, legal dense encoders (SAILER, DELTA, e5-mistral and similar), LLM or cross-encoder rerankers, learning-to-rank and per-query cutoff prediction.

### Cited Findings
- **2023:** THUIR won, using structure-aware PLMs, heuristic pre- and post-processing and learning-to-rank feature fusion — [THUIR@COLIEE 2023](https://paperswithcode.com/paper/thuir-coliee-2023-incorporating-structural). Its F1 (commonly quoted as ≈0.300) is **[unverified]**.
- **2024:** TQM was first. **F1 0.4432 (P 0.5057, R 0.3944)**; UMNLP second at F1 0.4134. Dataset: 1,278 train / 400 test queries; corpus 5,616 (train) / 1,734 (test) candidates; 4.16 relevant per train query. Method: BM25, QLD and BM25-ngram plus SAILER and DELTA features, LightGBM learning-to-rank (14 features), and post-processing (trial-date filter, duplicate removal, dynamic cutoff) — [TQM@COLIEE 2024, arXiv 2404.00947](https://arxiv.org/html/2404.00947v1)
- **[2025]** JNLP was first with **F1 0.3353**, extending UMNLP's pairwise framework with BM25 and SAILER features in a feed-forward classifier. BM25 prefiltering reached 76–85% recall in the top 100–200 — [NOWJ@COLIEE 2026 related work, arXiv 2607.16603](https://arxiv.org/abs/2607.16603). UQLegalAI (CaseLink, a GNN) scored **F1 0.2962**, "less than 0.04" behind first. 21 submissions came from 8 teams — [UQLegalAI@COLIEE 2025, arXiv 2505.20743](https://arxiv.org/abs/2505.20743)
- **[2026]** Official top runs: **NOWJ submission_2 F1 0.4220 (P 0.4235, R 0.4206)**; NOWJ submission_3 0.4200; JNLP random_forest 0.4126; JNLP ensemble 0.4040. NOWJ's pipeline: French-text and temporal filtering, then dense retrieval (Octen-Embedding-8B / E5-Mistral-7B; R@100 0.766–0.786 and R@200 0.827–0.846 on test), fine-tuned Qwen3-Reranker-4B/8B (LoRA) or an MLP feature reranker, and adaptive per-query cutoff. The MLP feature reranker outperformed the fine-tuned generative rerankers — [NOWJ@COLIEE 2026, arXiv 2607.16603](https://arxiv.org/abs/2607.16603)
- COLIEE2021 had 4,415 case files and 950 queries (650 train / 250 test) with no per-query candidate pool. COLIEE2020 had 650 queries with 200 candidates each — [LeCaRDv2 related work, arXiv 2310.17609](https://arxiv.org/abs/2310.17609)

### Inferences
- COLIEE F1 rewards both ranking and predicting *how many* to return (cutoff). It uses citation gold over full-case queries, so it measures something different from LawMate's top-5 graded nDCG.
- The pattern "lexical prefilter, then neural or LLM rerank, then feature fusion" is now standard. LawMate's two-signal linear fusion is closer to 2019–2021 hybrid baselines than to 2024–2026 COLIEE systems. That is a fair framing for novelty: the contribution lies in the FIR→judgment cross-lingual setting and section recovery, not the ranking model.

### Gaps
- The official COLIEE 2025 and 2026 overview papers were not read directly. The 2025 winner's F1 comes from a third-party team paper and the 2026 table from a participant's paper.

---

## 5. Other legal case retrieval datasets: LeCaRD/LeCaRDv2, CAIL-SCM, MUSER, ECtHR-PCR, LEGAR BENCH (query types and expert relevance)

### Takeaway
The Chinese datasets LeCaRD and LeCaRDv2 are the best methodological analogues for LawMate. Queries are *criminal case fact descriptions*, candidates are judgments, and relevance is graded by *legal experts* over *pooled* candidates, with NDCG@k as the headline. Their pools are dense with positives, however, so absolute NDCG values (0.73–0.88 even for BM25 at k=10–30) are inflated relative to an open-corpus setting.

### Cited Findings
**LeCaRD (Ma et al., SIGIR 2021)**
- 107 query cases and 10,700 candidates (100 per query), drawn from a corpus of over 43,000 Chinese criminal documents from the Supreme People's Court. "Relevance judgments criteria and annotation are all conducted by our legal expert team." Queries are the fact text (`q`) with charge labels (`crime`). Labels are provided for the top-30 candidates per query, and "the rest unlabelled candidates are irrelevant" — [LeCaRD GitHub README](https://github.com/myx666/LeCaRD); [SIGIR'21 DOI 10.1145/3404835.3463250](https://unpaywall.org/10.1145%2F3404835.3463250)
- Candidates were pooled with TF-IDF, BM25 and LMIR (100-case pool per query). LeCaRDv1 covers 20 charges, and its relevance criteria focus "only on the fact description section" (key circumstances and key elements) — [LeCaRDv2 paper](https://arxiv.org/abs/2310.17609)
- Baselines (top-30 labelled candidates, all queries):

  | Model | P@5 | P@10 | MAP | NDCG@10 | NDCG@30 |
  |---|---|---|---|---|---|
  | BM25 | 0.406 | 0.381 | 0.484 | 0.731 | 0.888 |
  | TF-IDF | 0.304 | 0.261 | 0.457 | 0.795 | 0.848 |
  | LMIR | 0.436 | 0.406 | 0.495 | 0.769 | 0.900 |
  | Fine-tuned criminal-law BERT (test split) | 0.470 | 0.430 | 0.568 | 0.774 | 0.899 |

  Source: [LeCaRD README](https://github.com/myx666/LeCaRD)

**LeCaRDv2 (Li et al., Tsinghua; arXiv Oct 2023, later SIGIR 2024 per secondary sources [venue unverified])**
- 800 queries, 55,192 candidates from 4.3M criminal documents, 50 charges. Relevance has three aspects (characterization, penalty, procedure), following SPC guidance. Annotation was by "multiple legal experts specializing in criminal law". **Inter-annotator Kappa for overall relevance was 0.5190** — [LeCaRDv2, arXiv 2310.17609](https://arxiv.org/abs/2310.17609)
- Pooling is two-level: a retrieval pool from sparse lexical + dense semantic + **law-article similarity via "Inverse Provision Frequency" (IPF = log |D| / freq(P_i, D))**, the sum of IPF over co-cited law articles, followed by ranking pooling with CAIL2021 runs — [LeCaRDv2](https://arxiv.org/abs/2310.17609)
- First-stage zero-shot baselines: BM25 R@100 0.6262, R@1000 0.7207. Generic Chinese BERT R@100 was 0.1165 zero-shot — [LeCaRDv2 Table](https://arxiv.org/abs/2310.17609)

**CAIL2019-SCM**
- 8,964 triplets (query, candidate A, candidate B) covering private lending, IP and maritime disputes. The task is to pick the more similar candidate. The LeCaRDv2 authors say this task definition "is substantially different from the actual requirements in practical scenarios" — [LeCaRDv2 related work](https://arxiv.org/abs/2310.17609)

**MUSER (Li et al., CIKM 2023)**
- Chinese *civil* cases: 100 queries and 4,024 candidates. Multi-view relevance over legal facts, dispute focus and **law statutory**, with a legal-element label schema. Incorporating legal elements improved similar-case-retrieval models — [MUSER, arXiv 2310.15602](https://arxiv.org/abs/2310.15602)

**ECtHR-PCR (Santosh, Haddad, Grabmair; LREC-COLING 2024)**
- Queries use **facts only**, a deliberate break from full-document queries. The authors argue that queries which "use complete case documents while only masking references to prior cases" are unrealistic. Split: 9,787 / 2,186 / 3,231 queries (train/val/test, chronological); about 14,102 candidates per test query; about 12 relevant per test query (citation-based) — [ECtHR-PCR, arXiv 2404.00596](https://arxiv.org/abs/2404.00596)
- Test results: BM25 **R@100 27.82, R@1000 60.38, MAP 9.65**. A dense bi-encoder reached R@1000 67.31 with MAP 6.72. Dense models degraded over time — [ECtHR-PCR, Table 3](https://arxiv.org/abs/2404.00596)
- **[2025]** LeCoPCR (legal-concept generation from facts) improved BM25 to MAP 9.78 and Longformer from 11.59 to 13.68 MAP (hybrid training). Oracle concepts lifted Longformer to 16.22 — [LeCoPCR, arXiv 2501.14114](https://arxiv.org/abs/2501.14114)

**[2025] LEGAR BENCH (Korean) / LegalSearchLM**
- Korean criminal LCR. Standard version: 411 crime types, a 1,226,814-case pool, P@5 reported. Stricter version: 160 crime types, 169,230 cases, annotated with 102 crime-specific legal factors. LegalSearchLM (legal-element generation) beats baselines by 6–20% — [Kim, Lee, Hwang, arXiv 2505.23832](https://arxiv.org/abs/2505.23832) (venue **[unverified]**)

### Inferences
- LawMate's evaluation design (fact-pattern query, expert graded relevance, pooled candidates, NDCG) is methodologically closest to LeCaRD and LeCaRDv2. Its inter-annotator agreement (weighted κ 0.71; Fleiss binary 0.56) is in the same range as LeCaRDv2's κ 0.519, which supports the claim that the labels are reasonable.
- The LeCaRD convention of treating unlabelled candidates as non-relevant, with NDCG computed over a small judged pool, produces high NDCG for BM25 (0.73 at @10). LawMate's pooled nDCG@5 should be interpreted the same way, as a re-ranking-within-judged-pool number rather than open-corpus effectiveness.
- LeCaRDv2's IPF (law-article overlap weighted by inverse frequency) is a near-direct precedent for LawMate's "weighted-section coverage" scorer. It is used for *pooling*, not as a ranking feature, but it should be cited as prior art. LawMate's novelty is that it gets section weights from *similar FIRs*, not from the judgment's own articles.

### Gaps
- The original LeCaRD 4-level grading scale and the LeCaRDv2 graded-level definitions were not extracted verbatim.
- MUSER per-model metrics were not extracted.

---

## 6. Work retrieving judgments from FIRs, police complaints or crime reports

### Takeaway
No published work was found that retrieves court judgments from FIRs or police complaints, in India or elsewhere, and none in Kannada or any cross-lingual Indic→English legal case retrieval setting. FIR-stage work is limited to statute or charge identification. Even the "police-perspective" datasets use judgment-derived fact summaries rather than real FIRs.

### Cited Findings
- **[2026/2027]** PoliceDrishti (Hugging Face, CC BY 4.0) has 190 English factual case summaries (taken from court judgments, via the Exploration-Lab ACI/CAIL dataset) relabelled with **38 BNS 2023 charge categories** "from a police perspective… what an officer would lodge at the FIR/investigation stage". Split 120 train / 70 test. Cohen's κ 0.78 on a 30-document double-annotated subset. It is explicitly "expert-produced simulations", not real FIRs. No baselines are reported, and the accompanying paper is a submission to the EACL 2027 SRW — [PoliceDrishti dataset card](https://huggingface.co/datasets/happyman11/PoliceDristi)
- LeSICiN (AAAI 2022) / ILSI does statute identification from facts: about 66k fact sections from SC/HC judgments labelled with the 100 most cited IPC sections. These are judgments, not FIRs — [LeSICiN, arXiv 2112.14731](https://arxiv.org/pdf/2112.14731); IL-TUR best LSI is 28.08 mF1 — [IL-TUR](https://exploration-lab.github.io/IL-TUR/)
- **[2026]** PROSLEX (ICAIL 2026): 1,623 expert-annotated Indian legal documents with statute predictions and 7,450 explanations, benchmarking LLM prompting (zero/few-shot, CoT, ToT). Its source documents are judgments — [PROSLEX, arXiv 2608.08830](https://arxiv.org/abs/2608.08830). (A search-engine summary attributed "33,546 SC judgments, 444 Acts, 3,428 Sections" to PROSLEX. That conflicts with the abstract and probably describes the source pool **[unverified]**.)
- An Indian legal NLP benchmark survey lists FIRs and chargesheets among the data needed for Indian legal NLP, implying a gap — [Indian Legal NLP Benchmarks: A Survey, arXiv 2107.06056](https://arxiv.org/pdf/2107.06056) (via search summary)
- An extended search for FIR + precedent/judgment retrieval returned no academic FIR-based retrieval paper — [search results incl. arXiv 2508.00679, 2610.07437, 2311.09356 (LePaRD)](https://arxiv.org/html/2610.07437)
- No benchmark pairs Hindi or other Indic queries with English Indian judgments for retrieval. The nearest work is cross-lingual summarisation (MILDSum, EMNLP 2023: 3,122 English judgments with English and Hindi summaries) and cross-lingual ECtHR paragraph retrieval (LexCLiPR, ACL 2025) — [MILDSum, ACL Anthology 2023.emnlp-main.321](https://aclanthology.org/2023.emnlp-main.321); [LexCLiPR, ACL 2025](https://preview.aclanthology.org/ingestion-acl-25/2025.acl-long.683.pdf) (details via search summary)
- Practical FIR-based search tools (e.g. the `ecourts` Python package's FIR-number search) do metadata lookup, not semantic retrieval — [ecourts on PyPI](https://pypi.org/project/ecourts/)

### Inferences
- LawMate's task (Kannada FIR narrative → English judgment ranking) appears **novel as a task formulation**. Its two components are not novel on their own: section/charge prediction and cross-lingual dense retrieval both exist.
- Recovering missing sections by voting over the top-5 similar FIRs resembles kNN statute identification. It also resembles the "predicted-charge cascade" in the 2026 charge audit (Section 7), which is useful prior art to cite.

### Gaps
- Kannada-language legal NLP datasets (any task) were not specifically searched.
- Closed industry products (e.g. SUPACE, Indian Kanoon features) may do FIR-like retrieval, but no published evaluation was found.

---

## 7. Work combining statute/charge information with semantic similarity for case retrieval

### Takeaway
Combining charge or law-article knowledge with text similarity is an established direction in the Chinese LCR literature (KELLER, LeCaRDv2's IPF, legal-element methods, MUSER's statutory view) and in Indian work (IL-PCSR's statute–precedent coupling; Hier-SPCNet-style statute networks). A **2026 audit shows that on LeCaRDv2, ranking purely by shared charge (with BM25 tie-breaks) recovers 99.2% of the BM25→KELLER NDCG@10 gap**. This directly frames how LawMate's strong sections-only baseline should be interpreted.

### Cited Findings
**KELLER (Deng et al., EMNLP 2024)**
- KELLER uses an LLM (Qwen-72B) with expert knowledge of crimes and law articles to reformulate each case into per-crime "sub-facts", then ranks with a SAILER-based cross-matcher and contrastive learning at case and sub-fact level — [KELLER, arXiv 2406.19760](https://arxiv.org/abs/2406.19760); [EMNLP 2024, 2024.emnlp-main.73](https://preview.aclanthology.org/setup/2024.emnlp-main.73)
- Protocol: rank *within candidate pools* "to exclude the effect of unlabeled potential positives". Positives are label=3 in LeCaRD and label≥2 in LeCaRDv2. All-positive pools are padded with 10 BM25 rank-100–150 docs. Metrics: MAP, P@3, NDCG@3/5/10 — [KELLER](https://arxiv.org/abs/2406.19760)
- Fine-tuned results:

  | Model | LeCaRD NDCG@5 | LeCaRD NDCG@10 | LeCaRD MAP | LeCaRDv2 NDCG@5 | LeCaRDv2 NDCG@10 | LeCaRDv2 MAP |
  |---|---|---|---|---|---|---|
  | BM25 | 65.59 | 69.15 | 47.30 | 72.51 | 79.85 | 55.20 |
  | SAILER | 77.04 | 79.41 | 57.98 | 78.99 | 81.41 | 60.62 |
  | KELLER | 82.42 | 84.67 | 66.84 | 85.63 | 87.61 | 68.29 |

  Source: [KELLER, Table 1](https://arxiv.org/abs/2406.19760)

**[2026] Charge as a construct-validity factor (Liu, Tan, Liu; arXiv 2606.12993v2, June 2026)**
- On LeCaRDv2 (160 test queries), "ranking candidates only by whether they share the query's primary charge, broken by BM25, closes 99.2%" of the BM25→best-system gap: oracle 0.8762 versus KELLER 0.8774 NDCG@10, with BM25 at 0.775. The figures are 84.3% on LeCaRDv1 and "out of spec" on CAIL2022, where the oracle scored 0.8314, below Qwen3-8B-Reranker at 0.8511 but above SAILER 0.8155, KELLER 0.8016 and BM25 0.7638 — [arXiv 2606.12993](https://arxiv.org/abs/2606.12993)
- Charge→relevance macro-AUC is 0.871 / 0.759 / 0.728 (LeCaRDv2 / v1 / CAIL2022), and same-charge relevance lift is 4.49 / 2.00 / 1.76. Holding charge fixed, KELLER's +0.103 NDCG@10 advantage over BM25 shrinks to a +0.026 within-charge residual (CI [+0.008, +0.043]) — [arXiv 2606.12993](https://arxiv.org/abs/2606.12993)
- A *predicted*-charge + BM25 cascade with no retriever training closes 76.6% / 6.6% / −25.5% of the gap across the three benchmarks. Injecting a charge-pool channel into first-stage fusion lifts LeCaRDv2 R@100 by +0.025, and wrong-charge controls hurt — [arXiv 2606.12993](https://arxiv.org/abs/2606.12993)
- Framing: "The question is not whether charge information should be available to a retrieval system (it manifestly helps real downstream tasks), but whether NDCG@10 on existing benchmarks measures predominantly charge matching." Strong systems reach NDCG@10 ≈0.85–0.88 (KELLER, Qwen3-8B-Reranker, BGE-M3, SAILER) — [arXiv 2606.12993](https://arxiv.org/abs/2606.12993)

**Other charge- or statute-aware work**
- LeCaRDv2 IPF law-article similarity is used as one of three pooling channels — [LeCaRDv2](https://arxiv.org/abs/2310.17609)
- MUSER treats "law statutory" as one of three relevance views, and legal elements help similar-case-retrieval models — [MUSER](https://arxiv.org/abs/2310.15602)
- IL-PCSR's LLM reranker exploits statute↔precedent dependence for the best Indian PCR and LSR numbers — [IL-PCSR](https://arxiv.org/html/2511.00268v1)
- Bhattacharya et al. combine textual and citation-network information (incl. statute hierarchy, Hier-SPCNet) for Indian case similarity and outperform single-source methods — [as summarised in LeCaRDv2 related work](https://arxiv.org/abs/2310.17609) (original numbers **[unverified]**)
- **[2025]** LegalSearchLM recasts retrieval as generating legal elements; LeCaRD-Elem (ACL Findings 2024) adds element annotations to LeCaRD — [LegalSearchLM](https://arxiv.org/abs/2505.23832); [search summary](https://arxiv.org/html/2505.23832v1)
- **[2026] Counter-evidence for India:** on IL-PCR, statute–statute similarity does not separate positives from hard negatives (1.6516 vs 1.6690) — [arXiv 2610.07437](https://arxiv.org/abs/2610.07437)

### Inferences
- LawMate's results replicate the charge-audit phenomenon in a new setting. Sections-only (0.535) is close to LawMate (0.648), and the difference is not significant (p=0.24). The weight sweep is flat from w=0.0 to 0.6, meaning section coverage dominates, and performance drops as semantic weight rises. A rigorous write-up should say plainly that much of the measured relevance is offence-type matching, which lawyers grading by "same offence + similar facts" will reward. LawMate's real added value shows up (a) against facts-only (significant, p=0.002) and (b) when sections are missing or wrong (0.599 vs 0.322 with half the sections hidden). This mirrors the audit's "predicted-charge" and "within-charge residual" analyses.
- A charge-stratified or within-offence analysis (nDCG@5 among candidates sharing the query's primary section) would directly answer the audit's construct-validity critique and would be a cheap, publishable addition.
- Novelty relative to KELLER and IL-PCSR is not in "using statutes". It lies in (i) getting section weights from *neighbouring FIRs* (handling missing or wrong sections), (ii) a cross-lingual query (Kannada FIR → English judgment), and (iii) FIR-stage queries.

### Gaps
- No paper was found that uses kNN-over-similar-reports to impute missing statutes as a retrieval feature. The closest analogue is the audit's predicted-charge cascade.
- Hier-SPCNet's exact numbers were not verified.

---

## 8. Why benchmark numbers are or are not comparable with LawMate's nDCG@5 (30 queries, lawyer-graded, pooled)

### Takeaway
None of the published numbers is directly comparable with LawMate's 0.648 nDCG@5. The benchmarks differ in query type (full judgment vs facts vs FIR), language (monolingual vs Kannada→English), gold construction (citations vs expert grades), pool construction and depth, metric (MAP / F1@K / NDCG@10 over judged pools), and scale (30 queries vs 40–3,000+). The closest comparisons are LeCaRD/LeCaRDv2 under the KELLER "rank-within-judged-pool" protocol (BM25 NDCG@5 0.66–0.73; SOTA 0.82–0.86) and AILA's fact-situation queries (MAP ≈0.15 with incomplete citation gold).

### Cited Findings
**Catalogue (headline numbers)**

| Benchmark | Query type | Lang | Corpus / pool | Gold | Metric | Best reported (system) |
|---|---|---|---|---|---|---|
| AILA 2019 T1 | 50 fact situations (40 test), statutes removed | EN | 2,914 SC docs | cited cases | MAP | 0.1492; P@10 0.07 (HLJIT BM25) — [src](https://ceur-ws.org/Vol-2517/T1-1.pdf) |
| AILA 2019 T2 | same | EN | 197 statutes | cited statutes | MAP | 0.1566 (thuir LM) — [src](https://ceur-ws.org/Vol-2517/T1-1.pdf) |
| AILA 2020 T1a | 10 test fact situations | EN | 3,257 SC docs | cited cases | MAP | 0.1573; P@10 0.08 (UB KL-div) — [src](https://ceur-ws.org/Vol-2826/T1-1.pdf) |
| AILA 2020 T1b | same | EN | 197 statutes | cited statutes | MAP | 0.3851 (scnu BERT) — [src](https://ceur-ws.org/Vol-2826/T1-1.pdf) |
| IL-PCR (2023) | full judgment, citations masked; 237 test | EN | 7,070 docs (1,727 test candidates) | citations | µF1@K | 39.15 (U-CREAT) — [src](https://arxiv.org/html/2307.05260v1) |
| IL-PCSR PCR (2025) | full judgment; 627 test | EN | 3,183 precedents | citations | macro-F1 / MAP / MRR | 43.31 / 54.43 / 68.88 (GPT-4.1 rerank) — [src](https://arxiv.org/html/2511.00268v1) |
| IL-PCSR LSR (2025) | same | EN | 936 statutes | cited statutes | macro-F1 / MAP / MRR | 46.11 / 61.06 / 81.55 — [src](https://arxiv.org/html/2511.00268v1) |
| COLIEE 2024 T1 | full case; 400 test | EN (CA) | 1,734 | noticed cases | F1 | 0.4432 (TQM) — [src](https://arxiv.org/html/2404.00947v1) |
| COLIEE 2025 T1 | full case | EN (CA) | — | noticed cases | F1 | 0.3353 (JNLP) — [src](https://arxiv.org/abs/2607.16603) |
| COLIEE 2026 T1 | full case | EN (CA) | — | noticed cases | F1 | 0.4220 (NOWJ) — [src](https://arxiv.org/abs/2607.16603) |
| LeCaRD (2021) | criminal fact description; 107 | ZH | 100/query (43k corpus) | expert graded, top-30 labelled | NDCG@30 / P@5 | BM25 0.888 / 0.406; BERT 0.899 / 0.470 — [src](https://github.com/myx666/LeCaRD) |
| LeCaRD (KELLER protocol) | same | ZH | judged pool | label=3 positive | NDCG@5 | BM25 65.59; KELLER 82.42 — [src](https://arxiv.org/abs/2406.19760) |
| LeCaRDv2 | criminal facts; 800 (160 test) | ZH | 55,192 | expert graded (κ 0.519) | NDCG@5 / @10 | BM25 72.51 / 79.85; KELLER 85.63 / 87.61 — [src](https://arxiv.org/abs/2406.19760) |
| LeCaRDv2 charge-only oracle | — | ZH | judged pool | — | NDCG@10 | 0.8762 (vs KELLER 0.8774) — [src](https://arxiv.org/abs/2606.12993) |
| ECtHR-PCR (2024) | facts only; 3,231 test | EN | ~14,102/query | citations | R@100 / MAP | BM25 27.82 / 9.65 — [src](https://arxiv.org/abs/2404.00596) |
| MUSER (2023) | civil case | ZH | 100 q / 4,024 cand. | multi-view expert | — | not extracted — [src](https://arxiv.org/abs/2310.15602) |
| LEGAR BENCH (2025) | criminal case | KO | 1.23M | crime-type / legal factors | P@5 | +6–20% over baselines (LegalSearchLM) — [src](https://arxiv.org/abs/2505.23832) |

**Sources of non-comparability documented in the literature**
- Citation gold is incomplete. The AILA organisers acknowledge relevant uncited documents and say expert pooling was not done for lack of time and money — [AILA 2019](https://ceur-ws.org/Vol-2517/T1-1.pdf)
- Full-document queries "expose" the query to legal reasoning that would not exist for an undecided case, which is why ECtHR-PCR uses facts-only queries — [ECtHR-PCR](https://arxiv.org/abs/2404.00596)
- Judged-pool protocols treat unlabelled candidates as irrelevant and rank only within candidate pools, which yields high NDCG even for BM25 — [LeCaRD README](https://github.com/myx666/LeCaRD); [KELLER](https://arxiv.org/abs/2406.19760)
- Charge or offence match can explain most of the NDCG@10 on a benchmark whose relevance rubric encodes charge — [arXiv 2606.12993](https://arxiv.org/abs/2606.12993)
- Internal and official label disagreement on IL-PCR: rankers with internal MRR 0.97 scored 0.14 officially — [arXiv 2610.07437](https://arxiv.org/abs/2610.07437)
- Reproducibility problems on AILA (a claimed MAP of 0.58 reproduced at 0.196) — [arXiv 2308.01203](https://arxiv.org/pdf/2308.01203)
- Expert agreement on legal relevance is moderate even in large curated datasets (LeCaRDv2 κ 0.519) — [LeCaRDv2](https://arxiv.org/abs/2310.17609)

### Inferences
- **Metric/protocol mismatch.** LawMate's nDCG@5 is computed over a shallow pool (top-5 from each of 3 systems, so at most 15 judged docs per query), with lenient binary relevance (any lawyer ≥2) for P@5 and MRR. This resembles the LeCaRD/KELLER in-pool protocol more than AILA, IL-PCR or COLIEE. The closest yardstick is "BM25 ≈0.66–0.73 and SOTA ≈0.82–0.86 NDCG@5 on LeCaRD/LeCaRDv2", but the language, legal system and pool density all differ.
- **Pool bias.** Only the three compared systems contributed to the pool, so any future system will be evaluated on unjudged documents and disadvantaged. The numbers are valid for the *relative* comparison among the three, not as absolute effectiveness. Reporting judged@5 coverage and a condensed-list or bpref-style variant would help.
- **Small n and synthetic queries.** Thirty synthetic FIRs over 5 offence types (12 murder) is smaller than AILA's 40/10 test queries and far smaller than LeCaRDv2's 160 or COLIEE's 400. Per-offence-type confidence intervals will be wide, and offence-type balance can drive the aggregate in the same way the charge confound does.
- **Lenient relevance.** "Any lawyer ≥2" inflates P@5 (0.740) and MRR (0.878) relative to consensus or mean-grade relevance. Reporting both lenient and strict variants (e.g. mean ≥2, or both ≥2) is standard practice in expert-graded LCR. KELLER used label=3 as positive on LeCaRD.
- **A defensible novelty claim.** First FIR-to-judgment retrieval evaluation; first cross-lingual (Kannada→English) legal case retrieval with lawyer-graded relevance; section recovery from similar FIRs that stays robust to missing or wrong sections. The ranking function itself (a linear mix of dense similarity and statute overlap) is not novel; compare LeCaRDv2 IPF, KELLER and IL-PCSR.
- **Recommended external anchor.** Run LawMate's facts-only and LawMate scorers on AILA 2019/2020 (official queries and qrels; part of LawMate's corpus already comes from AILA 2019) and report MAP and P@10 against the 0.1492/0.1573 official bests. This is the only Indian fact-query benchmark with public qrels.

### Gaps
- No benchmark reports nDCG@5 on Indian fact-situation queries. AILA reports MAP, P@10, BPREF and RR only.
- The official COLIEE 2025/2026 overview papers, the MUSER per-model numbers and the IL-TUR leaderboard's current top PCR entry were not verified.
- Whether any 2025–2026 work evaluates multilingual-e5 (or similar) cross-lingual retrieval on Indian legal text was not established. None was found.
