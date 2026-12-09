# FIR / Statute-Prediction / Indic & Cross-Lingual Legal NLP — Closest Prior Work to LawMate

Scope note: research run 2026-10-17. LawMate = Kannada Karnataka-police FIR (OCR'd, broken font maps) -> kNN over 1,725 Kannada FIRs (multilingual-e5-large) -> neighbour-weighted IPC sections (BNS->IPC mapped) -> rank 4,210 English Indian judgments by w*cross-lingual similarity + (1-w)*weighted section coverage; evaluated on 30 synthetic FIRs, 2 lawyers, nDCG@5. Items marked **[UNVERIFIED]** were seen only in search snippets / abstracts, not in full text. 2025–2026 work is flagged **[2025]** / **[2026]**.

## Q1. FIR- and facts-based statute/section identification in India (LeSICiN, ILSI, AILA, FIR papers) — what exists and what numbers are reported?

### Takeaway
The established Indian "statute identification" (LSI) line works almost entirely on **English facts extracted from court judgments** (ILSI, AILA, PROSLEX, ILSIC), not on police FIRs; macro-F1 on the realistic 100-label ILSI task is only ~28%. Genuine FIR-to-IPC-section papers exist but are low-tier (Springer chapters, IJCRT/IJRASET, Research Square), English-only, small/synthetic data, accuracy-only reporting, and none are in an Indic language.

### Cited Findings
**Core peer-reviewed LSI (court facts, English):**
- **LeSICiN** (Paul, Goyal, Ghosh; AAAI 2022): heterogeneous graph over training facts + IPC statute texts + citation edges. Introduces the ILSI dataset. Reported macro-F1 **28.45** (macro-P 27.90, macro-R 31.32, Jaccard 17.57) vs DPAM 23.86, FLA 19.60, DEAL 19.43, HBERT 7.91 — [AAAI PDF](https://cdn.aaai.org/ojs/21363/21363-13-25376-1-2-20220628.pdf); [arXiv 2112.14731](https://arxiv.org/abs/2112.14731); code/data [GitHub Law-AI/LeSICiN](https://github.com/Law-AI/LeSICiN) (numbers via search-tool summary of the paper).
- **ILSI dataset stats** (as re-packaged in IL-TUR): 66,090 documents (facts from criminal cases of the Supreme Court + 6 High Courts), **100 most-frequent IPC sections** as labels, split 42,835/10,200/13,039, avg 2,406 words, avg 3.78 labels/doc; IL-TUR re-anonymised and masked statute mentions — [IL-TUR, ACL 2024](https://aclanthology.org/2024.acl-long.618.pdf).
- **IL-TUR** (ACL 2024) leaderboard: LSI best = **LeSICiN 28.08% macro-F1** (on the masked/anonymised ILSI); hierarchical BERT/LegalBERT/InLegalBERT LSI = 9.24/8.67/7.57 macro-F1; PCR best = event-based model 39.15 µF1@K on IL-PCR (7,070 docs, 1,182 queries, English); BAIL (Hindi, HLDC) best 81% mF1 (TF-IDF + IndicBERT) — [IL-TUR PDF](https://aclanthology.org/2024.acl-long.618.pdf). IL-TUR notes LSI "can also be considered a retrieval task" but follows the classification setting — same source.
- **FIRE 2019 AILA Task 2 (statute retrieval)**: 50 English factual-scenario queries (10 train / 40 test) drawn from Supreme Court judgments; 197 statutes (sections of Indian Acts, anonymised, title+description given); best run MAP **0.1566**. Task 1 (precedent retrieval over 2,914 cases) best MAP **0.1492** (HLJIT, IDF+BM25 reorder). All runs unsupervised — [FIRE 2019 AILA overview, CEUR Vol-2517](https://ceur-ws.org/Vol-2517/T1-1.pdf). (LawMate's judgment pool includes AILA 2019 data.)
- **Paul, Bhatt, Goyal, Ghosh, "Legal Statute Identification: A Case Study using State-of-the-Art Datasets and Methods"**, SIGIR 2024, pp. 2231–2240 — reproduces LSI models on two datasets; challenges = label semantics, long noisy facts, long-tailed labels **[UNVERIFIED numbers; abstract-level only]** — [cited in ILSIC arXiv 2602.00881](https://arxiv.org/html/2602.00881).
- **Vats et al., "LLMs – the Good, the Bad or the Indispensable?"**, Findings of EMNLP 2023: LLMs on Indian Supreme Court statute prediction + judgment prediction; "excellent predictive performance in Statute Prediction", weaker on judgment prediction; gender/religious bias found **[UNVERIFIED numbers]** — [ACL Anthology 2023.findings-emnlp.831](https://preview.aclanthology.org/new-sigs/2023.findings-emnlp.831/).
- **Paul, Prajapati, Goyal, Ghosh**, "An Investigation into the Understanding and Reasoning Capabilities of LLMs for Legal Statute Identification", HHAI-WS 2025 (CEUR Vol-4074) **[2025]**: GPT-4o-mini and DeepSeek-R1-Distill-Llama-70B on ILSI test subset (36 confusing statutes); baseline 17.07% macro-F1, best 30.22% (GPT, fact+knowledge assistance with gold statutes), best fully-automatic 21.75% — [CEUR PDF](https://ceur-ws.org/Vol-4074/short4-3.pdf).
- **PROSLEX** (Adhikary, Bhattacharya, Singh, Sharma, Nigam, Das, Guha, Rudra, K. Ghosh), ICAIL 2026 / arXiv 2608.08830, Aug 2026 **[2026]**: 1,623 expert-annotated Supreme Court case-fact documents (from 33,546 SC docs), **only 7 IPC labels** (147, 201, 302, 376, 420, 498A, 506), 7,450 explanation spans. InLegalBERT best for prediction-only (overall acc 0.82); DeepSeek zero-shot 0.64 macro-F1, few-shot 0.71; GPT-4 + CoT 0.75 macro-F1. Few-shot exemplars selected by a **K-nearest-neighbour** similarity (InLegalBERT [CLS] cosine between statute description and annotated spans), K ∈ {2,4,6} — [arXiv 2608.08830](https://arxiv.org/abs/2608.08830) (full text read).
- **Pawar, Palshikar, Sinha Banerjee, Ramrakhiyani, Ali (TCS Research)**, "Explainable Statute Prediction via Attention-based Model and LLM Prompting", arXiv 2512.21902, Dec 2025 **[2025]**: AoS (attention over sentences, small sentence-transformers) and zero-shot LLMPrompt (+CoT) on "two popular datasets"; numbers not in abstract **[UNVERIFIED datasets/numbers]** — [arXiv 2512.21902](https://arxiv.org/abs/2512.21902).
- **ILSIC** (Paul, Dogra, Goyal, Ghosh), arXiv 2602.00881, Jan 2026 **[2026]**: ~8k English **layperson queries** from kaanoon.com, ~567 Indian statutes; ILSIC-Multi pairs with ~50k SC/HC court facts on 399 shared statutes. Best macro-F1 ≈ 14.8 (GPT-4.1 two-shot with SBERT-selected shots), SBERT retrieval ≈ 9.2 macro-F1; best micro-F1 ≈ 34.2; "no model exceeds ~35% micro-F1". Training on court facts transfers poorly to layperson text. English only; Indic languages listed as future work; no BNS — [arXiv HTML 2602.00881](https://arxiv.org/html/2602.00881).

**FIR / police-complaint -> IPC papers (lower-tier venues; English):**
- **JurisAI: IPC Section Detection System** — Springer LNCS/CCIS-style chapter (DOI 10.1007/978-3-032-19672-9_6), ~Sept 2026 **[2026]**: FIR complaint text -> probable IPC sections with confidence; synthetic FIRs used for augmentation; Random Forest best, accuracy **87.25** **[UNVERIFIED — paywalled; from search snippet]** — [Springer](https://link.springer.com/chapter/10.1007/978-3-032-19672-9_6).
- **"A Novel Machine Learning Techniques for Crime Report Classification to Identify Indian Penal Code Sections"** — Springer chapter (DOI 10.1007/978-3-032-16791-0_13) **[2025/2026]**: Naive Bayes and SVM both accuracy 0.981481 (suggests very small/narrow test set) **[UNVERIFIED]** — [Springer](https://link.springer.com/chapter/10.1007/978-3-032-16791-0_13).
- **"A Novel Method of Indian Penal Code Section Classification for Offence Incident Report"** (Research Square preprint rs-2885274, 2023) and companion **"Text similarity algorithms to determine IPC sections for offence report"**: frame task as similarity between complaint/FIR text and IPC section descriptions; Jaccard/CountVector/TF-IDF "not produced good result", BERT "somewhat better"; note FIR is in complainant's words vs legal language of IPC **[UNVERIFIED numbers]** — [Research Square](https://www.researchsquare.com/article/rs-2885274/v1); [Academia.edu](https://www.academia.edu/77366406/Text_similarity_algorithms_to_determine_Indian_penal_code_sections_for_offence_report).
- **"Identification of IPC for Police Complaint…"** (IJCRT 2022): Universal Sentence Encoder + softmax over IPC sections; officer can add/remove suggested sections — [IJCRT PDF](https://ijcrt.org/papers/IJCRT22A6560.pdf). Also "FIR Analysis using ML for Proper Acts and Sections" (IJRASET) — [IJRASET](https://www.ijraset.com/research-paper/fir-analysis-using-ml-for-proper-acts-and-sections); "Justice: Predicting Criminal Acts According to IPC Section" — [ResearchGate](https://www.researchgate.net/publication/379013698_Justice_A_Predicting_Criminal_Acts_According_To_IPC_Section). Numbers not verified.
- **Indian Legal NLP Benchmarks: A Survey** (arXiv 2107.06056, 2021) explicitly *proposes* an FIR/charge-sheet/judgment -> acts & sections benchmark (labels via pattern matching, accuracy metric) and notes FIRs "often contain a mixture of languages"; it is a proposal, not a released dataset — [arXiv 2107.06056](https://arxiv.org/pdf/2107.06056).
- **FIR document image datasets**: ICDAR 2023 FIR dataset — 544 annotated FIR images with key fields (Police Station, Year, **Statutes**, Complainant name) for field extraction; TransDocAnalyser framework for handwritten+printed semi-structured legal docs — [GitHub FIR_Dataset_ICDAR2023](https://github.com/LegalDocumentProcessing/FIR_Dataset_ICDAR2023); [arXiv 2306.02142](https://arxiv.org/pdf/2306.02142). (Field extraction, not section inference.)
- **Aalap** (OpenNyAI, arXiv 2402.01758, 2024): instruction-tuned Mistral-7B; uses public police **FIRs from Maharashtra and Delhi** but only for *event-timeline creation*; statute labels come from judgments via NER — [arXiv 2402.01758](https://arxiv.org/html/2402.01758v1); [HF dataset card](https://huggingface.co/datasets/opennyaiorg/aalap_instruction_dataset).

### Inferences
- LawMate's ILSI-like setting (IPC from facts) is well studied, but its *input* (Kannada police FIR) and *method* (labels inferred by vote among retrieved FIR neighbours, then used as a retrieval signal for judgments, not as the final output) differ from every LSI paper found.
- The very low macro-F1 of LSI baselines (8–28% on ILSI; ~15% on ILSIC-Lay) is useful framing: LawMate does not need to beat these; it uses noisy section evidence only as a soft re-ranking feature, and its "sections hidden" ablation (0.599 vs 0.322 nDCG@5) is its de-facto statute-recovery evidence.
- FIR->IPC papers in Springer/IJCRT venues report accuracy on unclear/small or synthetic data; reviewers will not treat them as strong baselines but they should be cited to pre-empt "this has been done" objections.

### Gaps
- Could not verify JurisAI / Springer crime-report paper datasets, sizes or languages (paywalled).
- InLegalBERT (Paul et al., ICAIL 2023, arXiv 2209.06049) LSI numbers not extracted in this run.
- No FIR-based dataset in Hindi/Marathi/Bengali/Gujarati/Tamil/Telugu/Kannada with section labels was found in any search (multiple query phrasings); I found no reliable source for "IndicLegal" as a named FIR dataset or for FIRE tasks on FIRs.

## Q2. Kannada legal NLP: Kannada FIR datasets, Karnataka police data, Kannada legal OCR, KSP FIR analysis

### Takeaway
I found **no peer-reviewed paper doing NLP on Kannada FIR narratives**, no public Kannada FIR text corpus, and no Kannada legal IR benchmark. Kannada appears only (i) in structured Karnataka crime metadata, (ii) in hackathon prototypes (KSP Datathon 2024/2026), (iii) in an 18-document Kannada legal corpus used as a RAG scaffold for Tulu (arXiv 2026), and (iv) in machine-translated summaries for outcome prediction.

### Cited Findings
- **Kaggle "FIR Details (Karnataka Police)"**: structured fields (district, crime group, act/section, conviction counts), ~1.6M records; appears tabular, no narrative text **[UNVERIFIED — page did not render; from search snippet]** — [Kaggle](https://www.kaggle.com/datasets/vanshangaria/fir-details-karnataka-police).
- **Karnataka Crime Data 2025** (KSP data via OpenCity CKAN): IPC and BNS crime CSVs, special & local laws — aggregate statistics, not text — [data.opencity.in](https://data.opencity.in/dataset/karnataka-crime-data-2025).
- **eCourtsIndia Karnataka FIR PDFs**: claims 6,89,390 collected Karnataka FIR PDFs (third-party aggregator; licensing unclear) — [ecourtsindia.com](https://ecourtsindia.com/CrimeReports/Karnataka).
- **KSP Datathon 2026 (Hack2Skill)**: challenge "Intelligent Conversational AI for KSP Crime Database"; student repos include DRISHTI (RAG conversational AI, Kannada/Hindi voice), Prajna-AI (English/Kannada/Hindi search), Kadi ("59,985 siloed FIRs joined into one explainable link graph… grounded bilingual (EN/ಕನ್ನಡ) assistant"), and the KSP Datathon 2024 "FIR Redactor" handling English and Kannada FIRs. These are prototypes, not publications — [Hack2Skill](https://hack2skill.com/event/datathon2026); [DRISHTI GitHub](https://github.com/aryanbhojgaria/kspdatathon2026); [Kadi GitHub](https://github.com/adarshcod30/Kadi); [Prajna_AI](https://github.com/maltheshhh/Prajna_AI); [KSP-DATATHON-24](https://github.com/raju-2003/KSP-DATATHON-24).
- **Takshashila policy brief "Smart FIRs"** (Nambiar & Singh, 3 Nov 2025) **[2025]**: proposes AI-assisted FIR registration piloted in **two Karnataka districts** (17 months, ~₹5 crore); AI could "identify or recommend" BNS provisions for officer confirmation; describes no existing AI-FIR system in any state; targets (not results) e.g. 90% FIR accuracy, 70% documentation-time reduction — [Takshashila](https://takshashila.org.in/content/publications/20251103-LEPF-Policy-Brief-AI-Assisted-FIR-Registration.html).
- **Tulu legal comprehension** (Shetty, Setty, Vidra; arXiv 2608.28645, Aug 2026) **[2026]**: classifying legal complaints in Tulu with Llama3/Hex-1/Sarvam; cross-script transliteration; RAG over a Kannada legal corpus (search snippet: **18 lower-court filings from ecourtsindia.com**); Kannada script gave the strongest positive trend; RAG caused fact substitution/confabulation; no headline numbers in abstract — [arXiv 2608.28645](https://arxiv.org/abs/2608.28645).
- **Scientific Reports 2026** "Transformer-based embeddings and stacking classifiers for judgment outcome prediction in multilingual legal texts": English/Telugu/Tamil/Kannada judgment outcome prediction; search snippet says summaries were **machine-translated from English** **[UNVERIFIED — paywall redirect]** — [Nature/Sci Rep](https://www.nature.com/articles/s41598-026-47652-x).
- **Karnataka High Court Kannada translations**: court webpage of AI-assisted Kannada translations (at launch: 28 SC + 169 HC judgments; "no legal effect"); bilingual e-ILR series (English/Kannada) — potential parallel data, access terms unclear — [LiveLaw](https://www.livelaw.in/high-court/supreme-court-judgments-in-kannada-language-karnataka-high-court-judgments-in-kannada-language-website-launched-226739); [LiveLaw e-ILR](https://www.livelaw.in/high-court/karnataka-high-court/karnataka-high-court-launches-bilingual-e-ilr-series-english-and-kannada-250545); [HCK judgments page](https://karnatakajudiciary.kar.nic.in/hck_judgments.php).
- **Kannada legacy-font problem**: Nudi/Baraha fonts store glyph codes, not Unicode, so search/sorting/NLP are impossible without conversion; Govt of Karnataka ASCII->Unicode converter exists (Windows) — [CIS India](https://cis-india.org/openness/blog/converting-from-non-unicode-nudi-baraha-font-encoding-to-unicode-kannada). No academic paper on recovering Kannada text from police-PDF broken font maps was found.
- MILPaC and IL-TUR L-MT **exclude Kannada** (9 languages: BN, HI, GU, ML, MR, TE, TA, PA, OR) — [IL-TUR](https://aclanthology.org/2024.acl-long.618.pdf); [MILPaC arXiv 2310.09765](https://arxiv.org/pdf/2310.09765).

### Inferences
- (a) **Kannada FIR NLP has not been done in the peer-reviewed literature** as far as these searches show; prior activity is hackathon/product-level and metadata-level. LawMate's 1,725-FIR Kannada corpus with OCR/font-map recovery is itself a plausible contribution (pending licensing/ethics of the source PDFs).
- The Takshashila brief gives a policy hook: a Karnataka AI-FIR pilot recommending BNS sections is proposed but not built.

### Gaps
- Could not inspect Kaggle dataset columns, licence, or whether any Kannada narrative text is included.
- Could not confirm whether any KSP Datathon project evaluated section prediction or judgment retrieval.
- No source found on Kannada legal OCR quality / font-map repair specific to police PDFs.

## Q3. Hindi & multilingual Indian legal resources, IndicTrans/MILPaC, cross-lingual legal IR (COLIEE, MultiEURLEX, LexCLiPR)

### Takeaway
Indian multilingual legal NLP covers **Hindi court documents (HLDC/bail)**, **legal MT (MILPaC, 9 languages, no Kannada)**, and **English↔Hindi summarisation (MILDSum)** — but **no benchmark or paper does Indic-language query -> English judgment retrieval**. Cross-lingual legal retrieval exists in Europe (LexCLiPR, MultiEURLEX) and in COLIEE's translated Japanese statutes, not for Indian languages.

### Cited Findings
- **HLDC** (Kapoor et al., Findings of ACL 2022): >900K Hindi legal documents from Uttar Pradesh district courts (eCourts); bail prediction with MTL (summarisation auxiliary); notes most Indian legal NLP systems are English-only — [ACL Anthology](https://aclanthology.org/2022.findings-acl.278/). IL-TUR's BAIL task built from HLDC uses 176K bail docs; best 81% macro-F1 — [IL-TUR](https://aclanthology.org/2024.acl-long.618.pdf).
- **MILPaC** (Mahapatra, Datta, Soni, Goswami, Ghosh; arXiv 2310.09765; ACM journal 2025): English + 9 Indian languages (Hindi, Bengali, Marathi, Punjabi, Gujarati, Oriya, Tamil, Telugu, Malayalam) — **Kannada absent**; MILPaC-IP and MILPaC-CCI-FAQ subsets; for MT benchmarking, also usable for cross-lingual QA — [arXiv](https://arxiv.org/pdf/2310.09765); [ACM DOI 10.1145/3748313](https://dl.acm.org/doi/10.1145/3748313). In IL-TUR, best L-MT = Microsoft Translator (BLEU 0.28, GLEU 0.32, chrF++ 0.57) — [IL-TUR](https://aclanthology.org/2024.acl-long.618.pdf).
- **IL-TUR** is "multi-lingual only concerning the L-MT task"; its PCR task (IL-PCR) is English-only — [IL-TUR](https://aclanthology.org/2024.acl-long.618.pdf).
- **MILDSum** (EMNLP 2023): 3,122 English Indian judgments with English and Hindi summaries (cross-lingual summarisation) — [ACL Anthology](https://aclanthology.org/2023.emnlp-main.321/).
- **IndianBailJudgments-1200** (arXiv 2507.02506, 2025) **[2025]**: 1,200 English bail judgments annotated with IPC sections etc.; Hindi/Marathi/Bengali versions planned, Kannada not mentioned — [arXiv](https://arxiv.org/pdf/2507.02506).
- **NyayaAnumana & INLegalLlama** (COLING 2025) **[2025]**: 702,945 preprocessed Indian cases for judgment prediction; regional-language judgments planned — [arXiv 2412.08385](https://arxiv.org/abs/2412.08385); [ACL](https://aclanthology.org/2025.coling-main.738.pdf).
- **LexCLiPR** (ACL 2025) **[2025]**: cross-lingual paragraph retrieval from ECtHR judgments; multilingual models struggle zero-shot on low-resource languages; fine-tuning on native-language queries helps but generalises poorly to unseen concepts — [ACL Anthology 2025.acl-long.683](https://aclanthology.org/2025.acl-long.683/).
- **MultiEURLEX** (Chalkidis et al., EMNLP 2021): 65k EU laws in 23 languages, EUROVOC labels; single-source fine-tuning of XLM-R/mT5 causes catastrophic forgetting and poor zero-shot transfer; adapters/BitFit help — [arXiv 2109.00904](https://arxiv.org/pdf/2109.00904). Follow-up (Xenouleas et al., 2022): on a non-parallel version, **translation-based methods vastly outperform** cross-lingual fine-tuning — [arXiv 2206.03785](https://arxiv.org/pdf/2206.03785).
- **CrossLex** (arXiv 2608.01292, 2026) **[2026]**: cross-jurisdictional (Chinese / California / German) legal reasoning benchmark, multilingual BM25 RAG baseline — [arXiv](https://arxiv.org/html/2608.01292).
- **LegalRAG** (arXiv 2504.16121, 2025) **[2025]**: Bangla/English RAG over Bangladesh Police Gazettes; conventional multilingual RAG struggles on low-resource, unstructured police documents — [arXiv](https://arxiv.org/html/2504.16121v1).
- **Anveshana** (arXiv 2505.19494, 2025): English query -> Sanskrit document CLIR benchmark (non-legal) — [arXiv](https://arxiv.org/pdf/2505.19494).
- Prior Case Retrieval study (arXiv 2610.07437, Oct 2026) **[2026]**: argues sharing a statute with a query case does not make a precedent relevant; compares lexical, semantic and rhetorical-role signals on IL-PCR (English) — [arXiv](https://arxiv.org/html/2610.07437). (Directly relevant counter-argument to LawMate's section-coverage term.)
- COLIEE statute task (Japanese Civil Code with English translations) — not re-verified this run; treat as general knowledge **[UNVERIFIED]**.

### Inferences
- (d) **Cross-lingual Indic-language -> English Indian judgment retrieval appears not to have been published.** The closest analogues are European (LexCLiPR) or monolingual Indian (IL-PCR). LawMate's Kannada FIR -> English judgment ranking with multilingual-e5 is therefore novel in setting, though it is a straightforward application of off-the-shelf multilingual dense retrieval.
- MultiEURLEX follow-ups suggest reviewers will ask for a **translate-then-retrieve baseline** (e.g., IndicTrans2 Kannada->English, then English retriever / BM25) against LawMate's direct cross-lingual embedding.
- arXiv 2610.07437's finding (shared statute ≠ relevance) supports LawMate's design of mixing semantic similarity with section coverage rather than sections alone, consistent with LawMate's sections-only 0.535 < hybrid 0.648.

### Gaps
- HLDC bail-prediction headline numbers from the original paper not extracted (only IL-TUR's 81% mF1).
- No search found IndicTrans2 evaluated specifically on legal text beyond MILPaC/IL-TUR.
- Did not verify any COLIEE numbers.

## Q4. Chinese charge / law-article prediction (CAIL2018, TopJudge, LADAN) and retrieval/kNN-augmented statute prediction

### Takeaway
Chinese LJP is the mature analog of "facts -> statute" (CAIL2018, 2.6M cases; law-article macro-F1 ~73–77 on CAIL-small). Retrieval of similar cases to aid article/charge prediction exists (CR4LJP 2023, Athena 2024, LAS-SCR 2025, NyayaRAG 2025, PROSLEX kNN exemplars 2026), but these use neighbours as **features, exemplars or correction** — none found uses **label voting over retrieved police reports to infer statutes, then feeds those statutes into a second-stage judgment retriever**, as LawMate does.

### Cited Findings
- **CAIL2018** (Xiao et al., 2018): >2.6 million criminal cases from the Supreme People's Court of China, annotated with law articles, charges, prison terms — [arXiv 1807.02478](https://arxiv.org/abs/1807.02478).
- **LADAN** (Xu et al., ACL 2020) dataset stats: CAIL-small 101,619 train / 26,749 test, **103 law articles**, 119 charges; CAIL-big 1,587,979 / 185,120, 118 articles, 130 charges — [ACL PDF](https://aclanthology.org/2020.acl-main.280.pdf).
- LADAN law-article results (Acc / MP / MR / macro-F1), **CAIL-small**: TopJudge 79.88/79.77/73.67/**73.60**; MPBFN-WCA 79.12/76.30/76.02/74.78; LADAN+MTL 81.20/78.24/77.38/**76.47**; LADAN+TopJudge 81.53/78.62/78.29/**77.10**; LADAN+MPBFN 82.34/78.79/77.59/76.80. **CAIL-big**: TopJudge 95.85/84.84/74.53/77.50; MPBFN-WCA 96.06/85.25/74.82/78.36; LADAN+MTL 96.57/86.22/80.78/**82.36** — [ACL PDF](https://aclanthology.org/2020.acl-main.280.pdf) (tables read directly). TopJudge original: Zhong et al., EMNLP 2018 — [PDF](https://nlp.csai.tsinghua.edu.cn/~tcc/publications/emnlp2018_dag.pdf).
- **CR4LJP** (Zhang & Dou, CCL 2023): retrieves **Top-k (k=5)** most similar historical cases (from a curated pool of 20 cases per charge/article) by cosine similarity, concatenates their **mean vector** with the fact encoding; +0.81 / +0.98 macro-F1 (article / charge) over NeurJudge on CAIL-small, +0.93 / +0.96 on CAIL-big — [ACL Anthology PDF](https://aclanthology.org/2023.ccl-1.68.pdf).
- **Athena** (arXiv 2410.11195, 2024): retrieval-augmented LLM LJP on CAIL2018 using an accusation knowledge base + query rewriting (retrieves accusations, not whole cases) — [arXiv](https://arxiv.org/pdf/2410.11195).
- **LAS-SCR** (J. King Saud Univ. CIS, 2025) **[2025]**: predict-then-correct; contrastive similar-case retrieval corrects confusing charges/articles at decision level — [Springer](https://link.springer.com/article/10.1007/s44443-025-00383-x).
- **NyayaRAG** (Nigam et al., AACL-IJCNLP 2025) **[2025]**: Indian LJP with factual description + statutes + semantically retrieved prior cases; improves accuracy and explanation quality (numbers not in abstract) — [arXiv 2508.00709](https://arxiv.org/abs/2508.00709).
- **PROSLEX** (ICAIL 2026) **[2026]**: kNN exemplar selection for few-shot LLM statute prediction (see Q1) — [arXiv 2608.08830](https://arxiv.org/abs/2608.08830). **ILSIC** (2026): two-shot exemplars chosen by SBERT similarity; also RAG baseline — [arXiv 2602.00881](https://arxiv.org/html/2602.00881).
- CAIL2019-SCM: similar-case matching dataset (triplets) — [arXiv 1911.08962](https://arxiv.org/pdf/1911.08962).

### Inferences
- (c) **FIR -> statute prediction** has been done in English low-tier venues (Q1), and **kNN/retrieval-aided statute prediction** has been done on court facts (CR4LJP, PROSLEX, ILSIC). LawMate's kNN label propagation is the classical ML-kNN idea (Zhang & Zhou, Pattern Recognition 2007, doi:10.1016/j.patcog.2006.12.019 — not fetched this session) applied to Kannada FIRs; novelty lies in the FIR-to-FIR neighbour space and using inferred sections as a ranking signal, not in kNN itself.
- LawMate should report a standalone statute-recovery metric (e.g., micro/macro-F1 or recall@k of neighbour-voted sections vs gold "Act & Section") to be comparable with this literature; otherwise reviewers cannot place it against CR4LJP/ILSI numbers.

### Gaps
- No paper found that does exactly "retrieve similar police complaints -> vote statutes"; absence is from search, not proven.
- CAIL2018 original baseline numbers not extracted.

## Q5. BNS (Bharatiya Nyaya Sanhita 2023) ↔ IPC mapping in NLP / legal-tech research

### Takeaway
BNS↔IPC mapping exists only as **datasets/tables** (Hugging Face, IEEE DataPort, Kaggle, law-firm blogs) and one LLM-based doctrinal comparison; **no NLP paper evaluates statute prediction or retrieval across the IPC->BNS transition**. All Indian LSI benchmarks (ILSI, AILA, PROSLEX, ILSIC) are IPC-era.

### Cited Findings
- BNS in force 1 July 2024; IPC's 511 sections reorganised into 358 BNS sections (20 chapters) — [Wikipedia](https://en.wikipedia.org/wiki/Bharatiya_Nyaya_Sanhita,_2023); [LexisNexis blog](https://www.lexisnexis.com/blogs/in-legal/b/law/posts/reforming-the-indian-penal-code-insights-into-bharatiya-nyaya-sanhita-2023).
- Hugging Face mapping dataset: ipc_to_bns.json with 569 records, plus BNS->IPC, CrPC/BNSS and IEA/BSA pairs — [HF GSMS-B](https://huggingface.co/datasets/GSMS-B/ipc-bns-crpc-bnss-iea-bsa-respective-old-new-sections-mapping).
- IEEE DataPort "Indian Criminal Law Transition Mapping Dataset: IPC–BNS, CrPC–BNSS, IEA–BSA" (Excel, consolidated sheet + data dictionary) — [IEEE DataPort](https://ieee-dataport.org/documents/indian-criminal-law-transition-mapping-dataset-ipc-bns-crpc-bnss-and-iea-bsa); separate scraped BNS text dataset — [IEEE DataPort](https://ieee-dataport.org/documents/bns-indian-law); Kaggle BNS dataset (CC BY-SA 4.0, from Gazette) — [Kaggle](https://www.kaggle.com/datasets/nandr39/bharatiya-nyaya-sanhita-dataset-bns).
- Mapping inconsistencies in secondary sources (e.g., murder IPC 302 -> BNS 101 vs 103 in different guides) — [advocateanakha](https://advocateanakha.com/blog/bharatiya-nyaya-sanhita-bns-ipc-replacement-guide); [LawSikho](https://lawsikho.com/blog/ipc-to-bns-conversion-table/); [lawcentral.ai](https://lawcentral.ai/blog/bns-vs-ipc-complete-section-mapping-guide). (Official BNS: s.101 defines murder, s.103 punishment — verify against [PRS BNS text](https://prsindia.org/files/bills_acts/bills_parliament/2023/Bharatiya_Nyaya_Sanhita,_2023.pdf).)
- "Beyond Human Bias: An LLM-Driven Comparative Analysis of the IPC (1860) and BNS (2023)", Statute Law Review 2025 (DOI 10.1093/slr/hmaf014) — doctrinal comparison, not prediction **[UNVERIFIED content]** — [ResearchGate](https://www.researchgate.net/publication/391344838_Beyond_Human_Bias_An_LLM-Driven_Comparative_Analysis_of_the_Indian_Penal_Code_1860_and_Bharatiya_Nyaya_Sanhita_2023).
- Legal rule (informal source): FIR date determines BNS vs IPC applicability — [LawRato Q&A](https://lawrato.com/criminal-legal-advice/clarification-on-bns-and-ipc-if-incident-is-in-2022-and-fir-in-2025-254082).

### Inferences
- LawMate's BNS->IPC normalisation (so post-July-2024 FIRs can match IPC-era judgments) is an engineering contribution no paper has evaluated; a small table showing how many corpus/test FIRs are BNS-coded and the effect of mapping on nDCG would be a cheap, distinctive result.
- Because mapping is many-to-many in places (sections split/merged), errors in public tables are a known risk; cite the official Gazette/PRS text.

### Gaps
- No arXiv/ACL paper on BNS-era statute identification found across two phrasings.

## Q6. LLM-based (2024–2026) FIR analysis, section recommendation for police, Indian legal RAG taking complaints as input

### Takeaway
2024–2026 Indian legal LLM work centres on court documents (PROSLEX, NyayaRAG, INLegalLlama, Aalap) and layperson queries (ILSIC); police-side LLM tools for FIRs exist only as policy proposals (Takshashila 2025), hackathon prototypes (KSP Datathon 2026) and GitHub projects, with no peer-reviewed evaluation found.

### Cited Findings
- ILSIC (2026): LLMs (GPT-4.1, Llama-3-8B, Gemma-3-12B, Qwen-3-4B, Phi-4-mini) with zero-shot, SBERT two-shot, RAG and QLoRA on lay queries; best micro-F1 ~34, macro-F1 ~15 — [arXiv 2602.00881](https://arxiv.org/html/2602.00881).
- PROSLEX (ICAIL 2026): GPT-4 CoT 0.75 macro-F1 on 7 IPC labels; ToT hurts — [arXiv 2608.08830](https://arxiv.org/abs/2608.08830).
- Paul et al. HHAI-WS 2025: LLM LSI on ILSI 17–30% macro-F1 — [CEUR](https://ceur-ws.org/Vol-4074/short4-3.pdf).
- Pawar et al. 2025: zero-shot LLMPrompt with explanation — [arXiv 2512.21902](https://arxiv.org/abs/2512.21902).
- NyayaRAG (AACL 2025): RAG with statutes + retrieved prior cases for LJP — [arXiv 2508.00709](https://arxiv.org/abs/2508.00709).
- Aalap (2024): Mistral-7B legal assistant; FIR text used only for timelines — [arXiv 2402.01758](https://arxiv.org/html/2402.01758v1).
- Takshashila (Nov 2025): proposed Karnataka AI-assisted FIR pilot, AI may recommend BNS provisions — [Takshashila](https://takshashila.org.in/content/publications/20251103-LEPF-Policy-Brief-AI-Assisted-FIR-Registration.html).
- GitHub "Indian-Law-LLM": Llama3 maps crime descriptions to IPC sections/procedures (no evaluation) — [GitHub](https://github.com/ashutoshbk/Indian-Law-LLM).
- "AI Legal Assistant for Law Enforcement" (PhilArchive) — content not verified **[UNVERIFIED]** — [PhilArchive](https://philarchive.org/rec/PROALA).
- LegalRAG on Bangladesh Police Gazettes (2025) — closest police-document RAG in a low-resource South Asian language — [arXiv 2504.16121](https://arxiv.org/html/2504.16121v1).

### Inferences
- (b) **FIR -> judgment retrieval**: no paper found that takes a police FIR as the query and retrieves court judgments; AILA/IL-PCR use facts extracted *from judgments* as queries, and ILSIC uses lay queries for statutes, not judgments. LawMate's task framing is novel; the closest comparators to cite are AILA 2019 Task 1 (MAP 0.149), IL-PCR (µF1@K 39.15) and ILSIC (court->lay domain shift).
- ILSIC's court->lay transfer failure is a strong motivating citation for LawMate's FIR->FIR neighbour step (staying in the FIR domain before crossing to judgments).

### Gaps
- No peer-reviewed LLM evaluation on real FIR text (any language) located.

## Q7. Novelty verdict on (a)–(d)

### Takeaway
On the evidence gathered: (a) Kannada FIR NLP — **not found in published research** (only hackathons/metadata); (b) FIR -> judgment retrieval — **not found**; (c) FIR -> statute prediction — **done, but only in English, low-tier venues, with small/synthetic data and accuracy-only metrics**; kNN/retrieval-aided statute prediction on court facts is **done** (CR4LJP 2023, PROSLEX 2026, ILSIC 2026); (d) cross-lingual Indic -> English judgment retrieval — **not found** (cross-lingual legal IR exists for EU/ECtHR; Indian multilingual work is MT/summarisation/bail).

### Cited Findings
- (a) Evidence of absence: IL-TUR and MILPaC exclude Kannada — [IL-TUR](https://aclanthology.org/2024.acl-long.618.pdf), [MILPaC](https://arxiv.org/pdf/2310.09765); only Kannada legal corpus in research found is 18 docs used for Tulu RAG — [arXiv 2608.28645](https://arxiv.org/abs/2608.28645); Karnataka FIR work is hackathon-level — [Hack2Skill](https://hack2skill.com/event/datathon2026).
- (b) Query sides of Indian retrieval benchmarks are judgment-derived facts (AILA 2019) or full judgments (IL-PCR) — [AILA overview](https://ceur-ws.org/Vol-2517/T1-1.pdf); [IL-TUR](https://aclanthology.org/2024.acl-long.618.pdf).
- (c) FIR->IPC: JurisAI (acc 87.25, synthetic FIRs), Springer crime-report classifier (acc 0.98), IJCRT USE model — [JurisAI](https://link.springer.com/chapter/10.1007/978-3-032-19672-9_6); [Springer](https://link.springer.com/chapter/10.1007/978-3-032-16791-0_13); [IJCRT](https://ijcrt.org/papers/IJCRT22A6560.pdf). Retrieval-aided: [CR4LJP](https://aclanthology.org/2023.ccl-1.68.pdf); [PROSLEX](https://arxiv.org/abs/2608.08830).
- (d) Cross-lingual legal IR: [LexCLiPR](https://aclanthology.org/2025.acl-long.683/); [MultiEURLEX](https://arxiv.org/pdf/2109.00904); IL-TUR multilingual only for MT — [IL-TUR](https://aclanthology.org/2024.acl-long.618.pdf).

### Inferences
- The defensible novelty claim is the **combination**: first (to our search) Kannada FIR corpus + pipeline that infers IPC sections from FIR neighbours and uses them with cross-lingual dense similarity to retrieve English Indian judgments, with BNS->IPC normalisation and lawyer-graded evaluation. Individual components (multilingual dense retrieval, kNN label voting, hybrid lexical/statute re-ranking) are not novel.
- Likely reviewer asks: translate-then-retrieve baseline (IndicTrans2/MT -> BM25/English dense); BM25 baseline; standalone statute-recovery F1 vs FIR gold sections; comparison to an LLM zero-shot section predictor (ILSIC/PROSLEX style); larger/real (non-synthetic) test set — 30 synthetic FIRs is small relative to AILA's 40 test queries and ILSIC's 836 test queries.
- Suitable venues by precedent: NLLP workshop, FIRE (AILA lineage), ICAIL, JURIX; IL-TUR/ILSIC authors (IIT Kharagpur) are the core reviewer community.

### Gaps
- Searches are web-engine based; Google Scholar/Semantic Scholar were not queried directly, so IEEE/Springer FIR papers in Indic languages could exist without surfacing. Recommend one direct Semantic Scholar query for "FIR" + each language name before claiming novelty in a paper.
- No verification of whether any 2026 FIRE track (post-AILA) uses FIRs or Indic queries.
