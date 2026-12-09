# Methodological prior art for LawMate's hybrid (dense similarity + neighbour-inferred statute signal) retrieval

Scope: which parts of LawMate's idea already exist (Step A: dense kNN over a FIR corpus; Step B: statute weights from neighbours' sections, i.e. label propagation / PRF in statute space; Step C: linear late fusion of cross-lingual cosine with weighted statute coverage of judgments). Researched 2026-10-17. Items marked "[from prior knowledge, not re-verified this session]" were not fetched in this session and need checking before they are cited.

## Q1. Hybrid structured (statute / legal-element) + dense retrieval in legal IR

### Takeaway
Bringing statutes or law articles into case retrieval is well established: law-article-aware matching (Law-Match, SIGIR 2023), LLM-extracted crime and article reformulation (KELLER, EMNLP 2024), and joint statute and precedent retrieval (IL-PCSR, EMNLP 2025). IL-PCSR is the closest prior art. It explicitly reuses the statutes cited by retrieved similar cases to help both tasks. None of the papers checked uses LawMate's exact scoring: a simple linear late fusion of dense cosine with a weighted statute-coverage term whose weights are recurrence counts over the k nearest neighbours.

### Cited Findings
- **IL-PCSR (closest prior art).** Paul, Ghumare, Goyal, Ghosh and Modi, "IL-PCSR: Legal Corpus for Prior Case and Statute Retrieval," EMNLP 2025 main, pp. 14588–14611 (Anthology 2025.emnlp-main.738; arXiv 2511.00268, 31 Oct 2025). Its motivation states that "similar cases tend to cite similar statutes (due to similar factual situation)." — [ACL Anthology](https://preview.aclanthology.org/setup/2025.emnlp-main.738); [arXiv](https://arxiv.org/abs/2511.00268v1)
  - Corpus: 6,271 query judgments (8:1:1 split), 936 statutes (sections of 92 Central Acts), and 3,183 prior cases from the Supreme Court and High Courts. All are English, built from about 20K IndianKanoon judgments. — [arXiv HTML](https://arxiv.org/html/2511.00268v1)
  - Results (F1 / MAP / MRR, %):
    - Best standalone statute retriever (Para-GNN on summaries): 32.85 / 44.03 / 62.51.
    - Best standalone precedent retriever (BM25 with 5-grams): 33.29 / 43.98 / 58.55.
    - First-stage ensemble (Para-GNN + BM25 with dynamic α and transfer learning): statutes 39.44 / 52.13 / 73.77; precedents 38.77 / 50.21 / 63.81.
    - GPT-4.1 two-stage re-ranking (best): statutes 46.11 / 61.06 / 81.55; precedents 43.31 / 54.43 / 68.88. — [arXiv HTML](https://arxiv.org/html/2511.00268v1)
  - How the dependence is used:
    - In stage 2, the candidate statute list is expanded with the ground-truth statutes cited by the precedents that stage 1 ranked as relevant. This is neighbour-to-statute propagation, the same idea as LawMate's Step B.
    - Each precedent is then judged by the LLM against the query's predicted statutes plus the statutes that precedent cites. This is the analogue of LawMate's Step C.
    - The first-stage ensemble fuses only lexical and semantic text scores. Statute borrowing happens only inside the LLM re-ranker, not in a numeric fusion. — [arXiv HTML](https://arxiv.org/html/2511.00268v1)
- **KELLER.** Deng, Mao and Dou, "Learning Interpretable Legal Case Retrieval via Knowledge-Guided Case Reformulation," EMNLP 2024, pp. 1253–1265.
  - Method: an LLM extracts crimes and law articles. The articles are expanded to full text and mapped to crimes through an expert-built database. The LLM then summarises the sub-facts for each crime–article pair.
  - Scoring is MaxSim/Sum over sub-fact embeddings. Law articles shape the reformulation and the training labels, but they are not a separate score term that gets fused.
  - Fine-tuned results:
    - LeCaRD: MAP 66.84 vs 59.71 (PromptCase); NDCG@5 82.42 vs 78.44.
    - LeCaRDv2: MAP 68.29 vs 62.25; NDCG@5 85.63 vs 79.07 (PromptCase); NDCG@10 87.61 vs 81.41 (SAILER).
    - Significant at p < 0.05 for most metrics, but not for P@3 on LeCaRD.
    - Baselines: TF-IDF, BM25, BERT, RoBERTa, BGE, SAILER, BERT-PLI, Lawformer, PromptCase. — [arXiv 2406.19760](https://arxiv.org/html/2406.19760v1)
- **Law-Match.** Sun, Xu, Zhang, Dong and Wen, "Law Article-Enhanced Legal Case Matching: a Causal Learning Approach," SIGIR 2023. Law-article embeddings serve as instrumental variables that split case representations into law-related and law-unrelated parts. The method is model-agnostic and is reported to beat state-of-the-art baselines on three public datasets. Exact gains were not extracted. — [arXiv 2210.11012](https://arxiv.org/abs/2210.11012v2)
- **Other legal-element or factor-aware matching:**
  - "Enhancing Criminal Case Matching through Diverse Legal Factors" (arXiv 2406.11172, 2024). — [arXiv](https://arxiv.org/pdf/2406.11172)
  - "Gear," a law-aware generative retriever that couples judgment prediction with legal case retrieval (arXiv 2312.09591). — [arXiv](https://arxiv.org/abs/2312.09591v1)
  - LeCoPCR, "Legal Concept-guided Prior Case Retrieval for European Court of Human Rights cases," NAACL Findings 2025. Concepts guide prior case retrieval. — [ACL Anthology](https://preview.aclanthology.org/fix-8040/2025.findings-naacl.89)
- **Event-based prior case retrieval on Indian data.** U-CREAT (Joshi, Sharma, Tanikella, Modi; ACL 2023, pp. 13899–13915) introduced the IL-PCR corpus (7,070 English Indian judgments). It is an unsupervised pipeline that extracts events and runs BM25 over them, and it reports state-of-the-art results on IL-PCR and COLIEE.
  - A secondary summary gives +25.3 F1 on IL-PCR and +12.6 F1 on COLIEE'21 for the "Events Filtered Docs BM25 (Quad-gram)" variant. This is unverified against the paper's tables. — [arXiv 2307.05260](https://arxiv.org/abs/2307.05260v1); [ACL Anthology](https://preview.aclanthology.org/setup/2023.acl-long.777)
- **Background legal retrievers** [from prior knowledge, not re-verified this session]:
  - Lawformer, a Chinese long-document legal PLM (AI Open 2021). — [arXiv 2105.03887](https://arxiv.org/abs/2105.03887)
  - SAILER, structure-aware pre-training (SIGIR 2023). — [arXiv 2304.11370](https://arxiv.org/abs/2304.11370)
  - CaseGNN, case graphs from legal facts (ECIR 2024). — [arXiv 2312.11229](https://arxiv.org/abs/2312.11229)
  - CaseLink, an inductive graph over cases with a case–case link signal (SIGIR 2024). — [arXiv 2403.17780](https://arxiv.org/abs/2403.17780)
  - The search for numeric results of CaseGNN and CaseLink returned nothing.

### Inferences
- "Use the statutes of similar cases to help rank cases" is published. IL-PCSR (EMNLP 2025) states the premise outright and implements it inside an LLM re-ranker. LawMate cannot claim the idea itself as new. It must position itself against IL-PCSR.
- LawMate's lightweight, training-free version differs from IL-PCSR in several ways:
  - recurrence-weighted statute propagation from k = 5 neighbours;
  - closed-form linear fusion with dense cosine;
  - no LLM and no GNN;
  - a weight sweep over w.
- This version is a defensible, cheaper baseline-style contribution, not a new paradigm. A fair comparison would be an IL-PCSR-style ensemble or LLM re-ranking on LawMate's data, if that is feasible.
- KELLER and Law-Match push statutes into the representation. LawMate keeps statutes as an explicit, interpretable, separate score term. That transparency (you can see which sections drove the rank) is a real selling point.

### Gaps
- Exact Law-Match gains, and CaseGNN, CaseLink and SAILER numbers, were not extracted.
- IL-PCSR's last approximately 14.5K characters (appendix) were not read. Whether it reports ablations hiding the query's statutes (analogous to LawMate's "half sections hidden" test) is unknown.

## Q2. Using retrieved similar cases to infer statutes or charges (retrieval-augmented LJP / statute identification)

### Takeaway
Inferring labels from retrieved precedents is established in legal judgment prediction:
- PLJP (EMNLP 2023): domain models propose labels and retrieve precedents, then an LLM predicts.
- CBR-RAG (2024): case-based retrieval feeds an LLM.
- LeSICiN (AAAI 2022): statute identification for Indian facts uses a case–statute citation graph.
- IL-PCSR (2025): borrows neighbours' statutes.

No paper found does this specifically from police FIRs (as opposed to court-judgment fact sections), or in Kannada.

### Cited Findings
- **PLJP.** Wu et al., "Precedent-Enhanced Legal Judgment Prediction with LLM and Domain-Model Collaboration," EMNLP 2023, pp. 12060–12075. Domain models give candidate labels and retrieve precedents. The LLM makes the final prediction using the precedents in context. — [ACL Anthology](https://aclanthology.org/2023.emnlp-main.740); [arXiv 2310.09241](https://arxiv.org/abs/2310.09241v1)
  - A third-party leaderboard lists about 83.21 for law-article prediction and 38.24 for term-of-penalty prediction on CAIL2018. **Unverified** against the paper's tables. — [WizWand](https://www.wizwand.com/paper/68fa70d51e209131cea4d832)
- **CBR-RAG.** Wiratunga et al., "CBR-RAG: Case-Based Reasoning for Retrieval Augmented Generation in LLMs for Legal Question Answering," arXiv 2404.04302 (April 2024), ICCBR 2024 conference contribution per the RGU repository. It uses the CBR retrieve stage, indexing vocabulary and similarity knowledge containers to add relevant prior cases to LLM queries. — [arXiv](https://arxiv.org/abs/2404.04302v1); [RGU repository](https://rgu-repository.worktribe.com/output/2383595)
  - A secondary summary says the best setup used AnglEBERT embeddings, hybrid retrieval and k = 3 neighbours, with a gain of about 1.94%. **Unverified.** — [alphaXiv overview](https://www.alphaxiv.org/overview/2404.04302)
  - Follow-up: Abeyratne et al., ensemble LLMs and contextual embeddings for legal CBR, ICCBR-WS 2025. — [RGU repository](https://rgu-repository.worktribe.com/output/2959168/leveraging-ensemble-llms-and-contextual-embeddings-for-case-based-reasoning-in-the-legal-domain)
- **LeSICiN.** Paul, Goyal and Ghosh, AAAI 2022. Legal Statute Identification on facts from major Indian courts labelled with IPC sections. It models statutes and training documents as a heterogeneous graph, which lets it predict links for unseen test documents. It reports clear gains over state-of-the-art baselines, but numbers were not extracted. — [AAAI OJS](https://ojs.aaai.org/index.php/AAAI/article/view/21363); [arXiv 2112.14731](https://arxiv.org/abs/2112.14731v1)
- **IL-PCSR** stage-2 statute expansion from top-ranked precedents' cited statutes: see Q1. Statutes MAP rose from 52.13 (ensemble) to 61.06 (GPT-4.1 re-ranking). — [arXiv HTML](https://arxiv.org/html/2511.00268v1)
- **Knowledge-injected charge prediction.** A multi-source heterogeneous knowledge injected prompt-learning method on CAIL-2018 (arXiv 2408.02233). — [arXiv](https://arxiv.org/pdf/2408.02233)
- **FIRs as a source of statute labels.** FIRs record the "probable provisions under the Indian Penal Code or other enactments." This is the label field LawMate exploits. — [CSJMU course material](https://gyansanchay.csjmu.ac.in/wp-content/uploads/2022/09/pre-trial-procedure-FIR.pdf)
- **Legal framework change.** IPC has been replaced by the Bharatiya Nyaya Sanhita (BNS), 2023, and FIR registration now falls under BNSS s.173. LawMate's IPC-based labels face a mapping issue for current FIRs. — [Legal Service India](https://www.legalserviceindia.com/Legal-Articles/first-information-report-fir-legal-nature-evidentiary-value-and-procedural-safeguards/)

### Inferences
- LawMate's Step B is a non-parametric kNN statute predictor, the simplest form of the precedent-enhanced or CBR family. Its novelty is applying it to FIRs (police documents, Kannada) as the neighbour corpus, rather than to judgment fact sections.
- LawMate's robustness result (0.599 vs 0.322 when half the sections are hidden) is the retrieval-side analogue of statute identification. It could be framed as "kNN statute recovery," and compared against LeSICiN-style or classifier-based statute identification as stronger baselines.

### Gaps
- No search found a kNN-LJP paper (kNN over training cases to predict charges or articles) with numbers. The search returned nothing specific, which does not mean none exists.
- No published dataset or paper on IPC/BNS section prediction from Indian FIRs, let alone Kannada FIRs, was found. Only explainers came up. This is a likely novelty point, but it needs a targeted check (Kaggle, GitHub, FIRE, Indian conferences) before claiming it.

## Q3. General IR analogs: PRF, label propagation, bridge/pivot retrieval, score fusion

### Takeaway
LawMate's Step B is formally pseudo-relevance feedback (RM3-style: take the top-k documents and build a weighted expansion over their terms), done over a controlled statute vocabulary instead of words. Step C is convex-combination hybrid fusion. Both are classic. The "bridge" through a different corpus (FIRs) to search a target corpus (judgments) resembles external-corpus PRF and pivot retrieval, but no paper with this exact FIR-to-judgment construction was found.

### Cited Findings
- **Relevance models / RM3.** Lavrenko and Croft, "Relevance-Based Language Models," SIGIR 2001, is the basis of RM3 (weighted term expansion from top-k feedback documents, interpolated with the original query). [from prior knowledge, not re-verified this session] — [ACM DL](https://dl.acm.org/doi/10.1145/383952.383972)
- **RRF.** Cormack, Clarke and Büttcher, "Reciprocal Rank Fusion outperforms Condorcet and individual rank learning methods," SIGIR 2009. [from prior knowledge, not re-verified this session] — [ACM DL](https://dl.acm.org/doi/10.1145/1571941.1572114)
- **Convex vs RRF.** Bruch, Gai and Ingber, "An Analysis of Fusion Functions for Hybrid Retrieval," ACM TOIS 2023. They report that convex combination of normalised lexical and semantic scores generally outperforms RRF, and that the convex weight can be tuned with few labelled queries. RRF is sensitive to its parameter k. [from prior knowledge, not re-verified this session] — [arXiv 2210.11934](https://arxiv.org/abs/2210.11934)
- **Legal-domain fusion.** IL-PCSR's first-stage ensemble uses a dynamic α between BM25 and GNN scores, a linear fusion with an adaptive weight. — [arXiv HTML](https://arxiv.org/html/2511.00268v1)

### Inferences
- LawMate's w sweep (best around 0.4–0.6) matches the standard convex-fusion practice described by Bruch et al. Reviewers will expect:
  - (a) score normalisation to be stated, because cosine and coverage have different ranges;
  - (b) an RRF baseline;
  - (c) w tuned on held-out queries, or cross-validated, rather than chosen on the test set, to avoid optimistic bias.
- Framing that is accurate and defensible: "statute-space pseudo-relevance feedback via an auxiliary corpus, fused convexly with cross-lingual dense similarity."
- The cross-corpus "bridge" (Kannada FIR corpus → statute vector → English judgment corpus) is a form of external-corpus or pivot PRF. The structured intermediate (statute IDs) is language-independent, so it sidesteps cross-lingual mismatch. This plausibly explains why sections-heavy fusion beats facts-only (0.648 vs 0.490) when cross-lingual embeddings are weak.

### Gaps
- No primary-source verification this session for RM3, RRF or Bruch et al. These are well known, but their exact claims should be rechecked before citing.
- External-corpus PRF and pivot-language CLIR literature (for example, using a high-resource collection for feedback) was not searched in this session.
- No source found for "query → similar doc in corpus X → its metadata → search corpus Y" as a named pattern in legal IR, apart from IL-PCSR's within-corpus version.

## Q4. Cross-lingual dense retrieval quality for Kannada (multilingual-e5 / BGE-M3 / LaBSE)

### Takeaway
Kannada is now covered by Indic retrieval benchmarks. On IndicMSMARCO (monolingual), multilingual-e5-large and BGE-M3 tie at MRR 0.47 for Kannada, at the lower end among the 13 languages. Published Kannada-query → English-document (cross-lingual) results are almost absent. The FIRE 2025 cross-lingual task that covered Kannada had only one valid submission. MIRACL does not include Kannada.

### Cited Findings
- **IndicRAGSuite** (arXiv 2506.01615, 2025), Table 2, MRR on IndicMSMARCO. The paper notes that BGE-M3 leads 8 of 13 languages and e5-large leads 4. — [arXiv 2506.01615](https://arxiv.org/pdf/2506.01615v1)
  - Kannada: mE5-small 0.38, mE5-base 0.44, mE5-large 0.47, LLM2Vec (LLaMA-3.1-8B-Instruct) 0.40, BGE-M3 0.47.
  - Hindi: mE5-large 0.52, BGE-M3 0.52.
  - Telugu: 0.50 for both.
  - Odia: 0.45 for both.
- **IndicMSMARCO construction.** 1,000 MS MARCO dev queries, machine-translated with Llama 3.3 70B, then human-verified. — [arXiv 2506.01615](https://arxiv.org/pdf/2506.01615v1)
- **FIRE 2025 SqCLIR task.** Used IndicMSMARCO with Gujarati, Hindi, Bengali, Kannada and English, in monolingual and cross-lingual subtasks. Six teams registered, but only one submitted a valid run. — [CEUR-WS Vol-4173](https://ceur-ws.org/Vol-4173/T5-1.pdf)
- **IndicIRSuite** (Haq et al., ACL 2024 short). Releases INDIC-MARCO (machine-translated MS MARCO in 11 Indian languages including Kannada) and Indic-ColBERT. It reports a 47.47% average MRR@10 improvement over INDIC-MARCO baselines (for all languages except Oriya). No Kannada-specific or mE5 numbers were extracted. — [arXiv 2312.09508](https://arxiv.org/abs/2312.09508v1); [ACL Anthology](https://aclanthology.org/2024.acl-short.46)
- **MIRACL** (Zhang et al., TACL 2023). 18 languages, including Hindi and Telugu, but not Kannada. [from prior knowledge, not re-verified this session] — [arXiv 2210.09984](https://arxiv.org/abs/2210.09984)

### Inferences
- A Kannada MRR of 0.47 is on monolingual, short, general-domain passages. LawMate's setting is cross-lingual, long and legal (Kannada FIR → English judgments), so cosine quality is likely lower still. That is consistent with facts-only (w = 1) underperforming.
- The statute channel acts as a language-agnostic bridge that compensates. This motivates the hybrid and is worth stating with these numbers.
- LawMate could report BGE-M3 as an ablation against mE5-large, since the two tie on Kannada and BGE-M3 handles long documents (8K tokens; from prior knowledge).

### Gaps
- No published Kannada → English cross-lingual dense retrieval numbers (any model) were found. The FIRE 2025 SqCLIR overview may contain the single team's numbers, but it was not read.
- No LaBSE retrieval numbers for Kannada were found.
- No legal-domain Indic cross-lingual retrieval benchmark was found.

## Q5. Is the exact "bridge via similar police reports → inferred statutes → fuse with cross-lingual semantics to rank judgments" pattern published?

### Takeaway
I found no published instance of the full pipeline. It has three defining parts, and none of the papers checked has all three:
- a separate police-report (FIR) corpus as the neighbour source;
- recurrence-weighted statute propagation;
- linear fusion with cross-lingual (Kannada → English) dense similarity to rank judgments.

The closest work is IL-PCSR (EMNLP 2025). It propagates statutes from retrieved similar cases to help precedent ranking, but it is English-only and judgment-to-judgment, and the fusion is done by an LLM re-ranker. LawMate's novelty is therefore in the setting and the combination (cross-lingual, FIR-to-judgment, training-free, interpretable fusion), not in the components.

### Cited Findings
- IL-PCSR: statute expansion from top-ranked precedents' cited statutes, plus LLM judgment of each precedent using predicted and cited statutes. English Indian judgments only. — [arXiv HTML](https://arxiv.org/html/2511.00268v1)
- KELLER: law articles guide the reformulation but are not a fused score term. Chinese LeCaRD/LeCaRDv2, monolingual. — [arXiv 2406.19760](https://arxiv.org/html/2406.19760v1)
- PLJP and CBR-RAG: precedent retrieval used for prediction or generation, not for ranking judgments through a statute bridge. — [ACL Anthology](https://aclanthology.org/2023.emnlp-main.740); [arXiv 2404.04302](https://arxiv.org/abs/2404.04302v1)
- No FIR-based statute prediction dataset or paper turned up in a general web search. — [search returned only FIR explainers, e.g. Nyaaya](https://nyaaya.org/topic/first-information-report-fir/)

### Inferences
- Honest novelty claim: the components are prior art (dense kNN, PRF / label propagation, convex fusion, statute-aware case retrieval). What appears unpublished is the combination in this setting:
  - (i) a Kannada police-FIR corpus as an auxiliary bridge;
  - (ii) training-free recurrence-weighted statute propagation;
  - (iii) convex fusion with cross-lingual dense similarity to rank English judgments;
  - (iv) lawyer-graded nDCG@5 with a hidden-sections robustness test.
- Must-cite related work: IL-PCSR, KELLER, Law-Match, PLJP, CBR-RAG, LeSICiN, U-CREAT, plus RM3, RRF and Bruch et al. for the IR framing.
- Gains of the same order exist in the literature:
  - IL-PCSR re-ranking: precedent MAP 50.21 → 54.43.
  - KELLER: NDCG@5 79.07 → 85.63 on LeCaRDv2.
  - LawMate's relative jump (nDCG@5 0.490 → 0.648, about +32% relative) comes from a much weaker facts-only baseline in a harder cross-lingual setting. It is not directly comparable.

### Gaps
- No Semantic Scholar forward-citation sweep of IL-PCSR, KELLER or PLJP was done, due to the tool budget. Late-2025 to 2026 follow-ups (for example, IL-PCSR extensions or FIR-based work at NLLP 2025/2026 or FIRE 2025/2026) may exist and should be checked before submission.
- The AILA FIRE 2019/2020 shared tasks (precedent and statute retrieval from Indian situation descriptions) are likely relevant prior art for "query facts → statutes and cases." They were not searched in this session.
