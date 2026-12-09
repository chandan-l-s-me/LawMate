# Legal Case Retrieval (Prior-Case / Precedent Retrieval): Benchmarks, Methods and Reported Numbers, for LawMate's Related Work (as of 18 Nov 2026)

Scope and provenance: this note adds to the October 2026 background notes (`LawMate novelty and publication readiness/case_retrieval_benchmarks.md` and `hybrid_methods.md`) and is meant to stand alone for a writer. **[prior notes]** marks a number taken from those notes, whose authors read the primary source; the URL given is that primary source. Every other number was read from a primary source in this session (arXiv HTML/abstract, organiser PDF, or a team paper's official results table), unless it is flagged **[unverified]** or **[secondary]**. Dates are given as (year of result / venue).

LawMate in one line, for orientation: a Kannada FIR is used to find similar FIRs; IPC sections are inferred with weights from those neighbours; English Indian judgments are then ranked by a fusion of semantic similarity and weighted section match, and a learned reranker is applied on top.

---

## 1. Indian prior case retrieval benchmarks (FIRE AILA 2019/2020, IRLeD, IL-PCR / U-CREAT, IL-PCSR, IL-TUR, CJPE/ILDC, NyayaAnumana)

### Takeaway
India has two families of PCR benchmark. The first is **fact-situation queries** (FIRE AILA 2019/2020: 50+10 queries over about 3k Supreme Court documents), where the best official MAP is only about 0.15 and lexical models won. The second is **full-judgment-with-citations-masked queries** (IRLeD 2017, IL-PCR 2023, IL-PCSR 2025), where the best reported numbers are about 39% micro-F1 (U-CREAT, event-filtered BM25 n-grams) and about 43% macro-F1 / 54% MAP (GPT-4.1 reranker exploiting statute–precedent dependence). CJPE/ILDC and NyayaAnumana are judgment-*prediction* corpora with no retrieval labels. No Indian benchmark uses police FIRs or non-English queries.

### Cited Findings
**FIRE AILA 2019 (Dec 2019) and AILA 2020 (Dec 2020): fact-situation queries**
- AILA 2019 Task 1 (precedents): 50 queries (10 train, 40 test), each a manually extracted, anonymised fact situation with statute mentions removed. The pool is 2,914 Supreme Court documents, with about 10 relevant per query, and gold = cases actually cited. Best run: HLJIT (IDF keywords + BM25), **MAP 0.1492, P@10 0.07, BPREF 0.1286, RR 0.288**. Doc2Vec, Sent2Vec and Word2Vec runs scored MAP ≤0.068 — [AILA 2019 overview](https://ceur-ws.org/Vol-2517/T1-1.pdf) [prior notes]
- AILA 2019 Task 2 (statutes, 197 sections): best thuir (LexPageRank summary + LM), **MAP 0.1566** — [AILA 2019 overview](https://ceur-ws.org/Vol-2517/T1-1.pdf) [prior notes]
- AILA 2020: the pool grows to 3,257 documents and there are 10 new test queries. Precedent best: UB (Terrier KL-divergence), **MAP 0.1573, P@10 0.08**. Statute best: scnu (BERT), **MAP 0.3851, RR 0.5615**. Doc2Vec and GloVe runs scored MAP ≤0.0123 — [AILA 2020 overview](https://ceur-ws.org/Vol-2826/T1-1.pdf) [prior notes]
- A later reproduction on AILA 2019 found that a method claiming MAP 0.58 reproduced at 0.1960, a warning about inflated AILA numbers — [arXiv 2308.01203](https://arxiv.org/pdf/2308.01203) [prior notes; secondary]
- 2025 preprint AQgR (LLM-generated legal questions + RAG) reports MAP 0.36 / MAR 0.67 on a *subset* of FIRE 2019, so the result is not on the official protocol — [arXiv 2508.04710](https://arxiv.org/abs/2508.04710) [prior notes]

**FIRE 2017 IRLeD (precedent retrieval, full-document)**
- As re-used in 2025: 200 queries, 2,000 candidates, English Indian judgments, average 7,801 words per query and 7,294 per candidate — [Premasiri et al., RANLP 2025, arXiv 2507.18455](https://arxiv.org/html/2507.18455v1)
- On IRLeD (2025 results): BM25 MAP 0.20, LEGAL-BERT (supervised) 0.09, SFR-Embedding-2_R (LLM embedder, unsupervised) **0.27** — [arXiv 2507.18455](https://arxiv.org/html/2507.18455v1)

**IL-PCR / U-CREAT (Joshi et al., ACL 2023)**
- 7,070 English IndianKanoon judgments; 1,182 queries (237 test, **1,727 test candidates**). The query is a full judgment with citations replaced by `<CITATION>`, and statute text is left in. Metric: micro-F1@K — [U-CREAT, arXiv 2307.05260](https://arxiv.org/html/2307.05260v1) [prior notes]; test-set sizes and average length (6,766 query / 7,046 candidate words) confirmed in [arXiv 2507.18455](https://arxiv.org/html/2507.18455v1)
- Best: U-CREAT (events extracted, BM25 quad-grams) **µF1 39.15%** (P 40.12, R 38.22, K=7). BM25 bigram scored 28.59, unigram 13.85, SBERT 5.94 — [U-CREAT](https://arxiv.org/html/2307.05260v1) [prior notes]
- 2025: unsupervised LLM embedders on IL-PCR reached **MAP 0.47 (SFR-Embedding-2_R), 0.44 (stella_en_1.5B_v5), 0.42 (bge-en-icl)**, against BM25 0.16 and supervised LEGAL-BERT 0.27. Best F-score was 0.34 at k=5 — [Premasiri, Ranasinghe, Mitkov, RANLP 2025](https://arxiv.org/html/2507.18455v1)
- 2025: TraceRetriever (rhetorical-role queries + BM25 + vector DB + cross-encoder, RRF) reported IL-PCR MAP 0.3784 (Facts+Issue+Reasoning) vs 0.3484 (full document) — [arXiv 2508.00679](https://arxiv.org/abs/2508.00679) [prior notes]
- Oct 2026: Sha et al. on the official IL-PCR test set report full-text TF-IDF@10 **MAP 0.4376, nDCG 0.5932, MRR 0.7385**, BM25 MAP 0.1492, and a final pipeline µF1 0.2549. They also find that neural rankers with internal MRR up to 0.97 scored about 0.14 MRR on official labels — [arXiv 2610.07437](https://arxiv.org/abs/2610.07437) [prior notes]

**IL-TUR (Joshi, Paul, Sharma, Goyal, Ghosh, Modi; ACL 2024, Bangkok, Aug 2024; arXiv 2407.05399)**
- A benchmark suite (CJPE, BAIL, LSI, PCR, summarisation, MT, among others). PCR re-uses IL-PCR, with best baseline **39.15 µF1@K (U-CREAT)**. LSI (statute identification from facts, ILSI) best baseline **28.08 mF1 (LeSICiN)** — [IL-TUR site](https://exploration-lab.github.io/IL-TUR/) (citation and arXiv ID verified this session); numbers [prior notes]

**IL-PCSR (Paul, Ghumare, Goyal, Ghosh, Modi; EMNLP 2025 main; arXiv 2511.00268, Oct 2025)**
- 6,271 query judgments (5,021/627/627), pools of **936 statutes and 3,183 precedents**, built from SC and HC judgments from 1950–2019. Queries are full judgments. Metrics: macro-F1@k, MAP, MRR — [IL-PCSR](https://arxiv.org/html/2511.00268v1) [prior notes]
- PCR: BM25 5-gram F1 33.29 / MAP 43.98. The first-stage ensemble (Para-GNN + BM25, dynamic α) reaches F1 38.77 / MAP 50.21 / MRR 63.81. The **GPT-4.1 two-stage reranker** using statute↔precedent dependence reaches **F1 43.31 / MAP 54.43 / MRR 68.88**. Statute retrieval best: F1 46.11 / MAP 61.06 / MRR 81.55 — [IL-PCSR](https://arxiv.org/html/2511.00268v1) [prior notes]

**CJPE / ILDC (Malik et al., ACL 2021)** is a prediction-and-explanation corpus of about 35k SC cases; the best model reached about 78% accuracy against 94% for experts. It has no retrieval task — [arXiv 2105.13562](https://arxiv.org/abs/2105.13562) [prior notes]

**NyayaAnumana / INLegalLlama (Nigam, Patnaik, Mishra; arXiv 2412.08385, 11 Dec 2024)**
- Described as the largest Indian legal judgment-prediction corpus, with **702,945 preprocessed cases** from IndianKanoon across court levels. INLegalLlama is a LLaMA model with two-phase domain training that predicts outcomes and generates explanations. It is a prediction resource, not retrieval — [arXiv 2412.08385](https://arxiv.org/html/2412.08385v1) (via search summary of the arXiv page)
- Secondary summaries quote "~90%" performance but disagree on whether that is F1 or accuracy — [Moonlight review](https://www.themoonlight.io/review/nyayaanumana-inlegalllama-the-largest-indian-legal-judgment-prediction-dataset-and-specialized-language-model-for-enhanced-decision-analysis) **[secondary, metric unverified]**

### Inferences
- The Indian evidence on "lexical vs dense" is split by query type and by when the work was done. On full-judgment queries, pre-2024 sentence encoders were disastrous (SBERT 5.94 F1 vs BM25 n-gram 28–39). 2025 LLM-based long-context embedders (32k tokens) beat *unigram* BM25 by a wide margin (MAP 0.47 vs 0.16). No head-to-head against U-CREAT's event-filtered n-gram BM25 under the same metric was found: 39.15 µF1@K and SFR's best F of 0.34@5 are not the same protocol.
- For LawMate, AILA is the only Indian fact-query benchmark with public qrels (and LawMate's corpus re-uses AILA 2019 documents). IL-PCSR is the only Indian benchmark that couples statutes with precedents, and it is the closest prior art for the section-fusion idea.

### Gaps
- The IL-TUR leaderboard sub-page was not reachable from the main page, so newer PCR/LSI submissions are unknown.
- NyayaAnumana's venue and exact headline metric were not verified.
- No InLegalBERT (Paul et al., ICAIL 2023) PCR numbers were found in a primary source this session.

---

## 2. COLIEE Task 1 (case retrieval) and Task 2 (case entailment), 2021–2026: winners, F1, role of BM25 / dense / LLM

### Takeaway
COLIEE Task 1 (Canadian Federal Court; full-case query; gold = "noticed" cases; micro-F1 over a returned set) has stayed hard. Winning F1 by year: **0.3715 (2022, UA)**, about 0.30 (2023, THUIR) **[unverified]**, **0.4432 (2024, TQM)**, **0.3353 (2025, JNLP)**, **0.4220 (2026, NOWJ)**. Winners are almost always lexical prefilter + feature-based learning-to-rank (gradient boosting, LightGBM, random forest, MLP) + per-query cutoff, with dense or LLM signals entering as *features*. Task 2 (paragraph entailment) was won by fine-tuned **monoT5** cross-encoders through 2024 (**F1 0.6512, AMHR**). LLM voting and verification took over in 2025–2026 (**0.3195 in 2025; 0.490 best official in 2026**), and the 2025 drop suggests the task or data got harder.

### Cited Findings
**Dataset statistics across editions**
- COLIEE2022 Task 1: 898 train queries / 4,415 train candidates; 300 test queries / 1,563 test candidates. COLIEE2023: 959 / 4,400 train; 319 / 1,335 test. Average case length 5,566–6,785 tokens — [CaseGNN, arXiv 2312.11229](https://arxiv.org/html/2312.11229)
- COLIEE2020: 650 queries, 200 candidates per query, average 3,232 words, 5.15 relevant per query. COLIEE2021: 900 queries over a 4,415-case corpus (no per-query pool), average 1,274, 4.73 relevant per query — [LeCaRDv2 Table 1, arXiv 2310.17609](https://arxiv.org/abs/2310.17609) (PDF read this session). This conflicts mildly with "950 queries (650/250)" cited from the same paper's related-work text [prior notes].
- 2024 Task 1: 1,278 train / 400 test queries; 1,734 test candidates — [TQM, arXiv 2404.00947](https://arxiv.org/html/2404.00947v1) [prior notes]. 2025 Task 1: 7,350 training cases (about 4.1 relevant per query); test = 400 queries / 2,159 pool files — [NOWJ@COLIEE 2025, arXiv 2509.08025](https://arxiv.org/html/2509.08025v1)

**Task 1 winners and official numbers**
- **2021:** Rosa et al.'s vanilla BM25 (Pyserini, first 25 windows of each case) "got second place, well above the median of submissions" — [Rosa, Rodrigues, Lotufo, Nogueira, "Yes, BM25 is a Strong Baseline for Legal Case Retrieval", arXiv 2105.05686](https://arxiv.org/abs/2105.05686v2). The exact F1 is inconsistent across sources: 0.0937 in the paper's table against a best of 0.1917, per a search snippet of [arXiv PDF](https://arxiv.org/pdf/2105.05686), versus "third and fifth with F1 0.0456 and 0.0330" in a COLIEE summary per [Springer](https://link.springer.com/10.1007/s12626-022-00105-z) **[conflict; unverified]**
- **2022:** UA ranked first, using a gradient-boosting classifier to decide which candidates are "noticed" plus pre/post-processing heuristics. siat was second. 9 teams, 26 runs — [COLIEE 2022 summary](https://sites.ualberta.ca/~miyoung2/Papers/COLIEE2022_summary.pdf) (via search summary). UA's F1 is **0.3715 (P 0.4111, R 0.3389)**, as quoted as previous SOTA in [RPRS, arXiv 2303.01200](https://arxiv.org/pdf/2303.01200) **[secondary quote of official table]**
- **2023:** 8 teams / 22 runs (Task 1); 7 teams / 18 runs (Task 2). The organisers note Task 1 F1 is "generally low" because the task became harder — [Goebel et al., Overview of COLIEE 2023, Rev. Socionetwork Strategies 2024](https://link.springer.com/10.1007/s12626-023-00152-0) (via search summary; PMC full text blocked by CAPTCHA). The winner is THUIR (structure-aware PLMs + LTR) — [THUIR@COLIEE 2023](https://paperswithcode.com/paper/thuir-coliee-2023-incorporating-structural) [prior notes]. **Its F1 (≈0.30) is unverified.**
- **2024:** TQM first, **F1 0.4432 (P 0.5057, R 0.3944)**, with UMNLP second at 0.4134. Method: BM25 / QLD / BM25-ngram + SAILER + DELTA as 14 features into **LightGBM learning-to-rank**, plus trial-date filtering and dynamic cutoff — [TQM, arXiv 2404.00947](https://arxiv.org/html/2404.00947v1) [prior notes]
- **2025 official Task 1 table:** JNLP **0.3353** (P 0.3042, R 0.3735); UQLegalAI 0.2962; AIIR Lab 0.2171; NOWJ_run3 0.1984; OVGU 0.1498; UB_2025 0.1363; SIL 0.0058 — [NOWJ@COLIEE 2025, Table 3, arXiv 2509.08025](https://arxiv.org/html/2509.08025v1). JNLP extended a pairwise BM25+SAILER-feature classifier, and BM25 prefiltering gave 76–85% recall in the top 100–200 — [NOWJ@COLIEE 2026, arXiv 2607.16603](https://arxiv.org/abs/2607.16603) [prior notes]
- 2025 NOWJ Task 1 ablation (evaluated on the 2024 test set): pre-ranking F1 0.1701 → fine-tuned BGE-m3 0.2262 → LLM2Vec (Llama-3-8B) 0.2167 → majority voting **0.2611**. LLM summarisation (Qwen-2.5-14B) raised BGE-m3 pre-ranking R@200 from 0.7387 to 0.7784 — [arXiv 2509.08025](https://arxiv.org/html/2509.08025v1)
- **2026:** NOWJ submission_2 **F1 0.4220 (P 0.4235, R 0.4206)**, then NOWJ 0.4200, JNLP random forest 0.4126, JNLP ensemble 0.4040. Pipeline: temporal/French filtering, dense retrieval (Octen-Embedding-8B / E5-Mistral-7B; R@100 0.766–0.786), then a fine-tuned Qwen3-Reranker-4B/8B (LoRA) **or an MLP feature reranker (the MLP won)**, then adaptive cutoff — [NOWJ@COLIEE 2026, arXiv 2607.16603](https://arxiv.org/abs/2607.16603) [prior notes]

**Task 2 (case entailment: which paragraph of a noticed case entails the query's decision)**
- **2023:** CAPTAIN reports first place in Task 2 (and Task 3) — [CAPTAIN at COLIEE 2023 review](https://www.themoonlight.io/review/captain-at-coliee-2023-efficient-methods-for-legal-information-retrieval-and-entailment-tasks) **[secondary]**. The COLIEE 2024 organiser slides call the 2023 winner model "based on a fine-tuned monoT5" — [COLIEE 2024 Task 2 summary](https://jurisinformaticscenter.github.io/jurisin2024/COLIEE2024_task2summary.pdf). The often-quoted 2023 best F1 of 0.7456 comes only from an aggregator — [emergentmind topic page](https://api.emergentmind.com/topics/complex-legal-information-extraction-entailment-coliee) **[unverified]**
- **2024 (official):** train 725 queries / 25,783 paragraphs; test 100 queries / 3,651 paragraphs; 6 teams, 18 runs. Results: **AMHR F1 0.6512 (P 0.6364, R 0.6667)**; CAPTAIN 0.6360; JNLP 0.6320; NOWJ 0.6117; OVGU 0.5962; MIG 0.4701. AMHR fine-tuned monoT5 (MS MARCO-pretrained) with BM25-mined hard negatives and a score-ratio threshold of 6.619 for returning one or two paragraphs. Its Legal-BERT triplet-loss variant "resulted in overfitting". CAPTAIN added zero- and few-shot FlanT5 prompting on top of monoT5 — [COLIEE 2024 Task 2 summary (organiser PDF)](https://jurisinformaticscenter.github.io/jurisin2024/COLIEE2024_task2summary.pdf)
- **2025 (official):** **NOWJ run3 F1 0.3195** (P 0.3788, R 0.2762); OVGU 0.2454; JNLP 0.2412; AIIR 0.2368; CAPTAIN 0.1882; UA 0.1778. NOWJ: BM25 prefilter, fine-tuned BERT/monoT5 rerank, then **DeepSeek-V3 + QwQ-32B LLM voting**. Run progression without LLM 0.2782 → QwQ-32B on top-20 0.2865 → two-LLM voting on top-35 0.3195 — [arXiv 2509.08025, Table 4](https://arxiv.org/html/2509.08025v1)
- **2026:** best official Task 2 F1 **0.490** across 35 runs. Team DU's monoT5 + few-shot LLM run scored 0.343 (rank 22/35). Changing only the prompt from single- to multi-selection raised it to 0.555 post-hoc on released gold labels — [Team DU, arXiv 2607.11400](https://arxiv.org/abs/2607.11400) (via search summary of the paper)

### Inferences
- Across five editions, **BM25 or BM25-style features are never absent from a winning Task 1 system**. The gains since 2022 come from learned feature fusion (GBDT, LightGBM, RF, MLP) and cutoff prediction, not from replacing lexical matching. In 2026 an MLP over features beat fine-tuned 4–8B generative rerankers. This directly supports LawMate's choice of a lightweight learned reranker over fused, interpretable features.
- LLM rerankers or verifiers help in Task 2 (2025: +0.04 F1 from LLM voting), but the absolute level fell from about 0.65 (2024) to about 0.32–0.49 (2025–2026), so year-to-year numbers are not comparable.
- COLIEE F1 depends on predicting *how many* to return, which LawMate's top-5 nDCG does not test.

### Gaps
- The official COLIEE 2022, 2023, 2025 and 2026 overview tables were not read directly. The PMC copy of the 2023 overview was blocked, and the 2025/2026 numbers come from participant papers reproducing the official tables.
- The 2023 Task 1 winning F1 and the 2023 Task 2 winning F1 are unverified.
- The reason for the 2024→2025 Task 2 F1 drop (data, labels or task change) was not established.

---

## 3. Chinese (LeCaRD, LeCaRDv2, CAIL), European (ECtHR-PCR, BSARD) and US (CLERC) benchmarks

### Takeaway
Chinese benchmarks use **criminal fact-description queries with expert-graded, pooled relevance** (the closest design to LawMate's evaluation). There, BM25/QL are strong zero-shot (LeCaRD NDCG@30 about 0.82–0.89) and are beaten only by retrieval-oriented or legal-structure pre-training (SAILER) and charge- or element-aware models (KELLER, GLIER). On LeCaRDv2's large corpus, **BM25 still has the best R@100/R@200 even against fine-tuned dense retrievers**. In the US, CLERC (2024) finds **BM25 the best zero-shot retriever (R@1K 48.3%), and off-the-shelf rerankers *hurt***. Only fine-tuned legal dense models win (ft-LegalBERT-DPR R@1K 68.5%). In Belgian statute retrieval (BSARD, 2022), fine-tuned dense retrievers win (best R@100 74.8%). On ECtHR facts-only queries, BM25 MAP is 9.65.

### Cited Findings
**Dataset statistics (LeCaRDv2 Table 1)**
- LeCaRDv1: 107 queries, 100 candidates per query, average 8,275 characters, 10.33 relevant per query. CAIL2019-SCM: 8,264 queries × 2 candidates, average 676, 1 relevant. **CAIL2022-LCR: 130 queries, 100 candidates per query, average 2,707, 11.53 relevant per query**. LeCaRDv2: 800 queries, 55,192 candidates, average 4,766, **20.89 relevant per query** — [LeCaRDv2, arXiv 2310.17609](https://arxiv.org/abs/2310.17609) (PDF read this session). CAIL2019-SCM is cited as 8,964 triplets in the same paper's related-work section [prior notes] **[internal conflict]**
- LeCaRD: 107 queries, top-30 per query graded by a legal expert team, unlabelled candidates treated as irrelevant. Baselines: BM25 P@5 0.406 / NDCG@30 0.888; fine-tuned criminal-law BERT P@5 0.470 / NDCG@30 0.899 — [LeCaRD GitHub](https://github.com/myx666/LeCaRD) [prior notes]. LeCaRDv2 inter-annotator κ (overall) is 0.519 — [arXiv 2310.17609](https://arxiv.org/abs/2310.17609) [prior notes]

**LeCaRDv2 retrieval baselines (Li, Shao, Wu, Ai, Ma, Liu; arXiv Oct 2023; venue SIGIR 2024 per secondary sources [unverified])**
- Zero-shot over the full 55k corpus: **BM25 R@100 0.6262 / R@1000 0.7207; QLD 0.5984 / 0.7424**. Chinese-BERT-WWM 0.1165 / 0.2805; Chinese-RoBERTa-WWM 0.3753 / 0.7126; criminal-law BERT_xs 0.0453 / 0.1343; Lawformer 0.2432 / 0.4833; SEED 0.3544 / 0.6657 — [LeCaRDv2 Table 2](https://arxiv.org/abs/2310.17609)
- Fine-tuned (640 train / 160 test): **BM25 R@100 0.6050 (still best at R@100/R@200)**; RetroMAE 0.4210 / R@1000 **0.8174** (best); SEED 0.4201 / 0.8132; coCondenser 0.3998 / 0.8036; Lawformer 0.3651 / 0.7629; BERT_xs 0.2074 / 0.4941 — [LeCaRDv2 Table 2](https://arxiv.org/abs/2310.17609)
- The authors conclude that "traditional retrieval methods show competitive performance" in both settings, that domain-pretrained BERT_xs is *worse* than generic BERT (they suspect its objectives damage the [CLS] embedding), that retrieval-oriented pre-training beats generic pre-training, and that PLMs suffer from "length restrictions and different relevance definitions" — [LeCaRDv2 §4.3](https://arxiv.org/abs/2310.17609)

**SAILER (Li, Ai, Chen, Dong, Wu, Liu, Chen, Tian; SIGIR 2023): legal-structure-aware pre-training**
- Zero-shot LeCaRD: BM25 NDCG@10 0.7115 / NDCG@30 0.8172; QL 0.7157 / 0.8373; Chinese RoBERTa 0.7438 / 0.7897; Lawformer 0.6216 / 0.6362; **SAILER 0.7979 / 0.8485** — [SAILER Table 3, arXiv 2304.11370](https://arxiv.org/html/2304.11370)
- Zero-shot CAIL2022-LCR: BM25 NDCG@10 0.7303 / @30 0.8304; QL 0.7535 / 0.8545; **SAILER 0.8319 / 0.8660** — [SAILER Table 3](https://arxiv.org/html/2304.11370)
- Fine-tuned COLIEE2020: BM25 F1 0.5192, MRR@10 0.7875; LEGAL-BERT 0.4817 / 0.7571 (**the worst dense model**); SEED 0.6019; **SAILER 0.6164 / 0.8823**. COLIEE2021: BM25 F1 0.1014, R@100 0.4671; QL R@100 0.5222; LEGAL-BERT R@100 0.3783; **SAILER F1 0.1332, R@100 0.5298** — [SAILER Table 4](https://arxiv.org/html/2304.11370)

**KELLER (EMNLP 2024) and GLIER (ACL 2026): within-pool protocol**
- KELLER (fine-tuned): LeCaRD NDCG@5 82.42 / MAP 66.84; LeCaRDv2 NDCG@5 85.63 / MAP 68.29. BM25 on LeCaRDv2 scored 72.51 / 55.20 — [arXiv 2406.19760](https://arxiv.org/abs/2406.19760) [prior notes]
- **GLIER (Li, Lv, Zhang, Zhou; ACL 2026 main; arXiv 2604.23779, Apr 2026)**, MAP / P@3: LeCaRD BM25 49.13 / 42.42; SAILER 58.28 / 53.51; KELLER 61.81 / 55.88; GLIER 58.61 / 56.06. LeCaRDv2 BM25 58.43 / 66.67; SAILER 73.60 / 84.37; KELLER 76.22 / 85.62; **GLIER 76.58 / 86.58** (NDCG@5 84.64) — [GLIER Table 1](https://arxiv.org/html/2604.23779). GLIER's re-run KELLER MAP (61.81 on LeCaRD) is lower than KELLER's self-reported 66.84 **[cross-paper conflict; protocol differences likely]**
- 2026 charge audit: on LeCaRDv2, ranking by shared primary charge with BM25 tie-break gives NDCG@10 0.8762 vs KELLER 0.8774, closing 99.2% of the BM25→SOTA gap. On CAIL2022: Qwen3-8B-Reranker 0.8511, SAILER 0.8155, KELLER 0.8016, BM25 0.7638 — [arXiv 2606.12993](https://arxiv.org/abs/2606.12993) [prior notes]

**MUSER (CIKM 2023; Chinese civil)**: 100 queries, 4,024 candidates (1,038 per the 2025 re-use table), multi-view relevance including "law statutory" — [arXiv 2310.15602](https://arxiv.org/abs/2310.15602) [prior notes]; [arXiv 2507.18455](https://arxiv.org/html/2507.18455v1). The 2025 results are MAP: BM25 0.12, stella 0.14, SFR 0.12, bge-en-icl 0.10, so **BM25 ties or beats two of three LLM embedders** on this Chinese civil set — [arXiv 2507.18455 Table 2](https://arxiv.org/html/2507.18455v1)

**ECtHR-PCR (LREC-COLING 2024) and LeCoPCR (NAACL Findings 2025)**: facts-only queries; 3,231 test queries; about 14,102 candidates per query. BM25 R@100 27.82 / MAP 9.65; dense bi-encoder R@1000 67.31 but MAP 6.72. LeCoPCR legal-concept generation lifts Longformer MAP 11.59 → 13.68 — [arXiv 2404.00596](https://arxiv.org/abs/2404.00596); [arXiv 2501.14114](https://arxiv.org/abs/2501.14114) [prior notes]

**CLERC (Hou, Weller, Qin, Yang, Lawrie, Holzenberger, Blair-Stanek, Van Durme; arXiv 2406.17186, June 2024; US case law, Caselaw Access Project)**
- 1.84M documents (average 2,279 words; 20.7M citations); 23.7M passages of 350 words; about 105k queries. A query is a 300-word window around a citation, with the central citation, or all citations, removed — [CLERC](https://arxiv.org/html/2406.17186v2)
- Results (R@10 / R@100 / R@1K / nDCG@10, %): **BM25 11.7 / 27.8 / 48.3 / 5.40**; ColBERTv2 2.2 / 7.1 / 17.6 / 1.05; Jina-ColBERT (4096) 2.2 / 6.9 / 16.1 / 1.19; DPR 4.9 / 13.1 / 26.2 / 2.24; BGE-en-v1.5 7.7 / 23.2 / 42.4 / 3.43; E5-v2 8.4 / 24.3 / 42.3 / 3.67; Contriever-MSMARCO 9.3 / 24.8 / 41.4 / 4.22; **fine-tuned DPR 18.6 / 40.9 / 63.1 / 11.59; fine-tuned LegalBERT-DPR 23.2 / 46.9 / 68.5 / 14.67** — [CLERC Table 3](https://arxiv.org/html/2406.17186v2)
- **Rerankers hurt:** reranking E5's top 100 dropped nDCG@10 from 3.67 to 2.14 (RankLLaMA), 2.00 (MonoT5-3B) and 2.14 (FollowIR), which the authors attribute to domain mismatch. BM25 recall peaks at about 300-word queries, and longer queries add distractors — [CLERC Tables 2, 6](https://arxiv.org/html/2406.17186v2)
- On generation, GPT-4o gets the best ROUGE but hallucinates the most — [CLERC](https://arxiv.org/abs/2406.17186)

**BSARD (Louis & Spanakis; ACL 2022; arXiv 2108.11792)**: statute (article) retrieval for 1,100+ French lay legal questions labelled by jurists over 22,600+ Belgian law articles. Lexical and dense models were benchmarked zero-shot and supervised, and **fine-tuned dense retrievers "significantly outperform" the rest; best R@100 74.8%** — [BSARD abstract](https://arxiv.org/abs/2108.11792)

### Inferences
- The consistent cross-jurisdiction finding is that **zero-shot general-domain dense retrievers lose to BM25 on legal case retrieval** (LeCaRDv2, CLERC, COLIEE 2020/2021 via SAILER's tables, IL-PCR pre-2024). Dense retrieval wins only after in-domain fine-tuning (CLERC, BSARD, LeCaRDv2 at R@1000), with retrieval-oriented or legal-structure pre-training (SAILER), or with 2024+ long-context LLM embedders (IL-PCR 2025).
- Pure legal-domain MLM pre-training is *not* reliably helpful: BERT_xs and LEGAL-BERT are among the weakest in LeCaRDv2, SAILER and CaseGNN tables. CLERC is the exception, where LegalBERT is the best initialisation for fine-tuned DPR.
- LawMate's evaluation design (expert grades over a judged pool, NDCG@5) matches LeCaRD/KELLER/GLIER, where BM25 already scores about 0.66–0.73 NDCG@5 and SOTA about 0.82–0.86. That is the right yardstick, with the caveat that charge or offence matching explains most of it.

### Gaps
- BSARD per-model numbers (BM25 vs zero-shot dense vs fine-tuned) were not extracted, because only the abstract was read.
- CLERC's peer-reviewed venue was not verified.
- CAIL2019-SCM SOTA accuracy was not extracted.
- MUSER's original per-model numbers were not extracted.

---

## 4. Methods: lexical vs dense vs hybrid; event / legal-element retrieval; citation- and statute-aware retrieval; learned and LLM rerankers; long documents and domain models

### Takeaway
(i) **BM25 is the default strong baseline and nearly always a component of the best system**, especially with n-grams (U-CREAT, IL-PCSR), passage windows (Rosa 2021; Fink 2022) or event filtering. (ii) **Hybrid or feature fusion wins competitions** (COLIEE 2022–2026: GBDT, LightGBM, RF, MLP over BM25 + SAILER/DELTA/dense features). (iii) **Legal-element and charge reformulation** (KELLER, GLIER, LeCoPCR, LegalSearchLM) is the main recent research direction. (iv) **Learned feature rerankers ≥ LLM rerankers** in several head-to-heads (COLIEE 2026; CLERC rerankers degrade). LLM rerankers help when they inject *legal structure*: IL-PCSR's statute-aware GPT-4.1 adds +4.5 F1 and +4.2 MAP. (v) **Long documents** (avg 5–8k words) break 512-token encoders. Fixes are passage-level scoring with aggregation, event or summary compression, or 32k-context LLM embedders.

### Cited Findings
**Lexical vs dense**
- CaseGNN one-stage COLIEE2022 (P@5 / Mi-F1 / MAP / NDCG@5, %): **BM25 17.9 / 19.4 / 25.4 / 33.6**; LEGAL-BERT 4.47 / 4.85 / 7.47 / 10.9; **MonoT5 0.71 / 0.60 / 1.41 / 1.73**; SAILER 16.6 / 14.0 / 18.5 / 25.1; PromptCase 17.1 / 18.5 / 33.9 / 38.7; CaseGNN 35.5 / 38.4 / 64.4 / 69.3. COLIEE2023: BM25 16.5 / 21.4 / 20.4 / 23.7; SAILER 12.8 / 16.6 / 25.3 / 29.3; CaseGNN 17.7 / 23.0 / 37.7 / 42.8 — [CaseGNN, arXiv 2312.11229 (Dec 2023)](https://arxiv.org/html/2312.11229). BM25 beats SAILER on COLIEE2022 P@5 and MAP, and an MS MARCO cross-encoder (MonoT5) used zero-shot is near zero.
- In 2025, unsupervised LLM embedders (SFR-Embedding-2_R, stella_en_1.5B_v5, bge-en-icl) beat BM25 and supervised LEGAL-BERT on IL-PCR, COLIEE-2022 (MAP 0.32 vs BM25 0.26 vs LEGAL-BERT 0.14) and IRLeD. They do not clearly beat BM25 on MUSER. MTEB rank did not predict PCR rank (bge-en-icl is top on MTEB, not on PCR) — [Premasiri et al., RANLP 2025](https://arxiv.org/html/2507.18455v1)
- The fine-tuned LeCaRDv2, CLERC and SAILER numbers in Q3 show the same pattern: dense models need in-domain supervision or retrieval-oriented pre-training to pass BM25.

**Event- and legal-element-based retrieval**
- U-CREAT event extraction + BM25 n-grams: 39.15 µF1 on IL-PCR; 27.32 F1 on COLIEE'21 vs supervised MTFT-BERT 22.05 — [arXiv 2307.05260](https://arxiv.org/html/2307.05260v1) [prior notes]
- GLIER (ACL 2026): jointly generates the charge and legal elements from the query, then fuses generative confidence, a **binary charge-match** feature, **element-overlap fraction** and **max-normalised BM25** in a 5-feature MLP trained with BM25-mined hard negatives. It stays robust with 10% of the training data — [GLIER](https://arxiv.org/html/2604.23779)
- KELLER (EMNLP 2024): LLM reformulates each case into crime- and article-level sub-facts. Results in Q3 — [arXiv 2406.19760](https://arxiv.org/abs/2406.19760) [prior notes]
- LegalSearchLM / LEGAR BENCH (Korean, 2025): legal-element generation, +6–20% P@5 — [arXiv 2505.23832](https://arxiv.org/abs/2505.23832) [prior notes]

**Citation- and statute-aware retrieval**: see Q5.

**Learned rerankers (LTR / feature fusion)**
- COLIEE 2022 UA: gradient boosting decides which candidates to "notice" — [COLIEE 2022 summary](https://sites.ualberta.ca/~miyoung2/Papers/COLIEE2022_summary.pdf) (search summary). COLIEE 2024 TQM: LightGBM over 14 lexical + dense features — [arXiv 2404.00947](https://arxiv.org/html/2404.00947v1) [prior notes]. COLIEE 2026 JNLP: random forest 0.4126. NOWJ: an MLP feature reranker beat LoRA-tuned Qwen3-Reranker-4B/8B — [arXiv 2607.16603](https://arxiv.org/abs/2607.16603) [prior notes]
- GLIER ablation: replacing the learned MLP with rule-based fusion drops LeCaRDv2 MAP from 76.58 to **61.38** — [GLIER](https://arxiv.org/html/2604.23779)

**Cross-encoder and LLM rerankers on legal data**
- Help: IL-PCSR GPT-4.1 statute-aware reranking, PCR MAP 50.21 → 54.43, F1 38.77 → 43.31 — [arXiv 2511.00268](https://arxiv.org/html/2511.00268v1) [prior notes]. COLIEE 2025 Task 2 LLM voting: F1 0.2782 → 0.3195 — [arXiv 2509.08025](https://arxiv.org/html/2509.08025v1). Fine-tuned monoT5 won COLIEE Task 2 in 2023–2024 (2024 F1 0.6512) — [COLIEE 2024 Task 2 summary](https://jurisinformaticscenter.github.io/jurisin2024/COLIEE2024_task2summary.pdf). Qwen3-8B-Reranker was the best system on CAIL2022 (NDCG@10 0.8511) — [arXiv 2606.12993](https://arxiv.org/abs/2606.12993) [prior notes]
- Hurt or no help: CLERC zero-shot RankLLaMA / MonoT5-3B / FollowIR all reduced nDCG@10 (3.67 → 2.00–2.14) — [CLERC](https://arxiv.org/html/2406.17186v2). NOWJ 2026: generative rerankers lost to an MLP — [arXiv 2607.16603](https://arxiv.org/abs/2607.16603) [prior notes]. NOWJ 2025 Task 1: LLM2Vec reranker (0.2167) below fine-tuned BGE-m3 (0.2262) — [arXiv 2509.08025](https://arxiv.org/html/2509.08025v1)
- Calibration: in a multi-phase legal retrieval study, GPT-3.5 variants gave higher relevance scores and eliminated fewer candidates, while GPT-4 behaved like a BERT reranker — [arXiv 2403.18093](https://arxiv.org/pdf/2403.18093) (via search snippet) **[secondary]**
- 2026 Task 2 prompt sensitivity: a single-selection vs multi-selection prompt changed F1 from 0.343 to 0.555 — [arXiv 2607.11400](https://arxiv.org/abs/2607.11400) (via search summary)

**Long documents and domain models**
- Case lengths: COLIEE 5,566–6,785 tokens — [CaseGNN](https://arxiv.org/html/2312.11229); IL-PCR about 6.8–7.0k words; IRLeD about 7.3–7.8k words — [arXiv 2507.18455](https://arxiv.org/html/2507.18455v1); LeCaRDv1 average 8,275 and LeCaRDv2 4,766 characters — [LeCaRDv2](https://arxiv.org/abs/2310.17609)
- Fixes that worked:
  - BM25 over passage windows (Rosa 2021, second place) — [arXiv 2105.05686](https://arxiv.org/abs/2105.05686v2)
  - passage-level retrieval + rank fusion beat document-level (Fink et al., JURISIN 2022) — [arXiv 2304.08188](https://arxiv.org/abs/2304.08188)
  - LLM summarisation before dense pre-ranking (R@200 +0.04) — [arXiv 2509.08025](https://arxiv.org/html/2509.08025v1)
  - 32k-context LLM embedders — [arXiv 2507.18455](https://arxiv.org/html/2507.18455v1)
  - 350-word passage chunking with about 300-word queries in CLERC — [CLERC](https://arxiv.org/html/2406.17186v2)
- Lawformer (long-document legal Longformer) is weak as a zero-shot dense retriever: LeCaRDv2 R@100 0.2432; LeCaRD NDCG@30 0.6362 vs BM25 0.8172 — [LeCaRDv2](https://arxiv.org/abs/2310.17609); [SAILER](https://arxiv.org/html/2304.11370)

### Inferences
- LawMate's architecture (dense semantic channel + interpretable statute channel → learned reranker) is aligned with the 2022–2026 competition-winning pattern (feature fusion + learned ranker), and with GLIER's 2026 design in particular. LawMate should be framed as *applying* that pattern to a new query type (Kannada FIRs) and a new statute source (sections inferred from neighbouring FIRs), not as a new ranking paradigm.
- Reviewers will expect a BM25 (or BM25 + translation) baseline and a cross-encoder or LLM-reranker baseline. The literature gives grounds to expect that an off-the-shelf reranker may *not* beat a feature-based learned reranker on legal text (CLERC, COLIEE 2026).
- LawMate queries FIRs (short narratives) against long judgments, so it faces the query–document length asymmetry seen in AILA and ECtHR-PCR. Passage-level max-scoring of judgments is the standard remedy, should facts-only scores look weak.

### Gaps
- No primary numbers were extracted for Law-Match (SIGIR 2023), CaseLink (SIGIR 2024) or PromptCase beyond the CaseGNN tables.
- No RankGPT-style *listwise* LLM reranker evaluation on LeCaRD or COLIEE Task 1 with numbers was found. The search surfaced only theses and statute-retrieval work (e.g. LegalMALR, [arXiv 2601.17692](https://arxiv.org/pdf/2601.17692), zero-shot Qwen-Max reranking of Chinese statutes, numbers not extracted).
- Whether InLegalBERT helps Indian PCR as a retriever was not established from a primary source.

---

## 5. Work combining statute/section (or charge) signals with case-fact similarity: closest to LawMate's fusion

### Takeaway
Fusing legal-label signals with text similarity is well established, and the closest analogues are (a) **GLIER (ACL 2026)**: charge-match + element-overlap + BM25 → learned MLP; removing charge features costs 16.4 MAP on LeCaRDv2. (b) **IL-PCSR (EMNLP 2025)**: an Indian statute↔precedent coupled LLM reranker that borrows statutes cited by retrieved precedents. (c) **Hier-SPCNet / "You Need Both Network and Text" (SIGIR 2020; IP&M 2022)**: Indian SC case similarity from a statute-hierarchy citation network fused with text, improving agreement with expert similarity by 11.8% over the best text-only and 20.6% over the best network-only method. (d) **Statute-enhanced lexical retrieval (COLIEE 2022)**. (e) **LeCaRDv2 IPF** and **KELLER**. The 2026 counter-evidence: charge match alone explains most of the measured NDCG on LeCaRDv2 (99.2% of the gap), and on IL-PCR statute–statute similarity does not separate positives from hard negatives.

### Cited Findings
- **GLIER (Li, Lv, Zhang, Zhou; ACL 2026; arXiv 2604.23779).** Five features: two generative-confidence features (charge, elements), a binary **charge-match**, **element-overlap fraction**, and **max-normalised BM25**, combined by an MLP. LeCaRDv2 MAP ablation: full model **76.58**; w/o charge features 60.19 (−16.39, the largest legal-feature drop); w/o element features 73.60; w/o BM25 50.23; only charge features 48.26; only BM25 58.43; rule-based fusion (no MLP) 61.38; LLM+prompt instead of the trained generator 74.78. The authors describe charge as acting as "a coarse primary filter" — [GLIER](https://arxiv.org/html/2604.23779)
- **IL-PCSR (EMNLP 2025).** The premise is that "similar cases tend to cite similar statutes". Stage-2 expands the query's candidate statutes with the statutes cited by top-ranked precedents, and the LLM judges each precedent against predicted + cited statutes. PCR F1 rises from 38.77 to 43.31 and MAP from 50.21 to 54.43 — [arXiv 2511.00268](https://arxiv.org/html/2511.00268v1) [prior notes]
- **Hier-SPCNet (Bhattacharya, Ghosh, Pal, Ghosh; SIGIR 2020 short; arXiv 2007.03225).** It adds statutes (case→statute citations, statute→statute links, and Act hierarchy of parts, chapters, topics and sections) to the precedent citation network (PCNet) and embeds with metapath2vec. The resulting similarity is significantly better than PCNet-only on Indian SC documents — [arXiv 2007.03225](https://arxiv.org/abs/2007.03225) (via search summary)
- **"Legal Case Document Similarity: You Need Both Network and Text" (same authors; Information Processing & Management 59(6), Nov 2022; arXiv 2209.12474).** Gold similarity came from law experts at two Indian law institutes. Hier-SPCNet is SOTA among network methods, and the best network+text combination improves correlation with expert judgments by **11.8% over the best text-only and 20.6% over the best network-only method**. The "best method can retrieve citable, similar cases" — [arXiv 2209.12474](https://arxiv.org/abs/2209.12474). (Whether the gains are relative or absolute is not stated on the abstract page.)
- **Statute-enhanced lexical retrieval (Fink, Recski, Kusa, Hanbury; JURISIN 2022; arXiv 2304.08188).** Extracted statute mentions are appended to both queries and documents for BM25 on COLIEE 2022 Task 1, together with passage-level retrieval + rank fusion. Statutes improved results on training data. The submitted runs had high recall but low precision, and no ablation numbers appear in the abstract — [arXiv 2304.08188](https://arxiv.org/abs/2304.08188)
- **LeCaRDv2 IPF.** Law-article overlap weighted by Inverse Provision Frequency (log |D| / freq) is one of three candidate-pooling channels — [arXiv 2310.17609](https://arxiv.org/abs/2310.17609) [prior notes]
- **KELLER (EMNLP 2024).** Crime and law-article knowledge drives sub-fact reformulation, giving NDCG@5 +6.6 over SAILER on LeCaRDv2 (85.63 vs 78.99) — [arXiv 2406.19760](https://arxiv.org/abs/2406.19760) [prior notes]
- **MUSER (CIKM 2023)** uses "law statutory" as one of three relevance views — [arXiv 2310.15602](https://arxiv.org/abs/2310.15602) [prior notes]
- **Charge audit (Liu, Tan, Liu; arXiv 2606.12993, Jun 2026).** Shared-charge + BM25 recovers 99.2% (LeCaRDv2) and 84.3% (LeCaRDv1) of the BM25→SOTA NDCG@10 gap. A *predicted*-charge cascade recovers 76.6% / 6.6% / −25.5% (LeCaRDv2 / v1 / CAIL2022). Within charge, KELLER's advantage over BM25 shrinks from +0.103 to +0.026 — [arXiv 2606.12993](https://arxiv.org/abs/2606.12993) [prior notes]
- **Counterpoint (Sha et al., arXiv 2610.07437, Oct 2026).** On IL-PCR, Statute–Statute role-pair importance is 1.6516 for positives vs 1.6690 for hard negatives. The authors conclude that "statute similarity is not discriminative" and that a same-statute prior case "can be legally irrelevant" — [arXiv 2610.07437](https://arxiv.org/abs/2610.07437) [prior notes]

### Inferences
- **GLIER is now the closest published analogue of LawMate's scorer.** Both infer legal labels for the query (GLIER: charge and elements generated from facts; LawMate: weighted IPC sections from neighbouring FIRs), compute label overlap with candidate judgments, fuse it with a text-similarity score, and learn the combination. GLIER's ablations mirror LawMate's: label-only < text-only < fused, and learned fusion ≫ rule-based fusion (76.58 vs 61.38). The differences that keep LawMate novel are (i) label inference by kNN over a separate *FIR* corpus rather than generation from the query, (ii) graded section *weights* rather than a binary charge match, (iii) a cross-lingual Kannada→English query, and (iv) police-stage queries.
- The Hier-SPCNet line is the Indian precedent for "statutes + text beat either alone" with expert-judged similarity, which is a useful citation for LawMate's fusion over its single-signal ablations (sections-only, facts-only).
- The charge audit and Sha et al. bound the claim. Section matching is a strong but coarse offence-type filter. LawMate should report within-offence (same primary section) ranking quality, and should show the section channel's value when sections are missing or wrong, which is where GLIER's "predicted label" and the audit's "predicted-charge cascade" also sit.

### Gaps
- Hier-SPCNet's absolute correlation values and dataset size were not extracted.
- Fink et al.'s official 2022 F1 and statute-ablation numbers were not extracted.
- No paper was found that infers statutes from a *different* document collection (e.g. police reports) and uses them to rank court judgments. This remains the specific gap LawMate fills, subject to the caveat that absence of evidence comes from search, not exhaustive review.
