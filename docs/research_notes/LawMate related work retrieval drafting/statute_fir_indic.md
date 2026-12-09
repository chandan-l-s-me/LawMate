# Statute/Section Identification, FIR-based Legal NLP, and Multilingual/Indic (Kannada) Legal NLP and Retrieval: Related Work for LawMate

Scope note: research run 2026-11-18. This note **adds to** `research_notes/LawMate novelty and publication readiness/fir_statute_indic.md` (2026-10-17; called "prior note" below). Numbers already in the prior note are only pointed to here, not repeated in full. Items marked **[UNVERIFIED]** come from search-engine summaries or abstracts, not the full text. **[V]** = I read the number in the paper's full text in this run. Dates follow each item.

LawMate in one line, for orientation: Kannada FIR -> top-5 similar FIRs from a 1,725-FIR index (multilingual-e5-large) -> neighbour-weighted IPC section vote -> rank English Indian judgments using those sections.

## Q1. Statute identification from facts (ILSI/LeSICiN, FIRE AILA, BSARD, Chinese CAIL/LJP, ECtHR): best scores and findings

### Takeaway
Reported scores on the same Indian dataset (ILSI) differ by roughly 9x across setups: 7.57 macro-F1 for InLegalBERT under IL-TUR's masked setting, 28.45 for LeSICiN, and 64.58 for HierBERT+InLegalBERT. Statute retrieval in FIRE AILA 2019/2020 is a tiny-query task (MAP 0.16 to 0.39). The Belgian BSARD tops out at 74.8% R@100. Chinese CAIL law-article prediction reaches about 77 to 82 macro-F1. ECtHR article prediction reaches about 72 to 76 macro-F1. So "statute from facts" is unsolved in India, and how the data is set up (masking, number of labels) dominates the reported numbers.

### Cited Findings
**India: ILSI / LeSICiN / InLegalBERT**
- **InLegalBERT / InCaseLawBERT** (Paul, Mandal, Goyal, Ghosh; ICAIL 2023; arXiv 2209.06049). Pre-training corpus: about 5.4M Indian legal documents, about 27 GB of raw text **[V]**. LSI results on **ILSI** with a HierBERT (LSTM + attention) encoder, as macro-P / macro-R / macro-F1 **[V]**: BERT 82.12/49.07/**59.11**; LegalBERT 83.98/53.83/63.89; CaseLawBERT 82.89/54.72/64.53; **InLegalBERT 82.42/55.16/64.58**; InCaseLawBERT 81.07/55.64/64.44; CustomInLawBERT 82.48/54.46/64.29. The paper quotes the "best result in original paper" (LeSICiN) as 27.90/31.32/**28.45**. The same table on **ECtHR-B**: InLegalBERT macro-F1 **75.88** vs BERT 72.95, LegalBERT 75.09, and Chalkidis et al.'s best of 74.7 (LegalBERT; CaseLawBERT 70.3). Differences are significant by the Wilcoxon signed-rank test — [arXiv 2209.06049 PDF](https://arxiv.org/pdf/2209.06049).
- **Conflict to flag:** IL-TUR (ACL 2024) reports hierarchical BERT / LegalBERT / InLegalBERT LSI at only **9.24 / 8.67 / 7.57 macro-F1**, with LeSICiN best at 28.08. IL-TUR re-anonymised ILSI and masked statute mentions in it (prior note; [IL-TUR](https://aclanthology.org/2024.acl-long.618.pdf)). This contradicts the 64.58 in [InLegalBERT](https://arxiv.org/pdf/2209.06049). Neither paper, as read, reconciles the two.
- **FIRE 2020 AILA Task 1b (statute retrieval)** (Bhattacharya, Mehta, K. Ghosh, S. Ghosh, Pal, A. Bhattacharya, Majumder) **[V]**. Training data = AILA-2019 (50 queries, 197 statutes given as title + description). Test = **10 new English factual-scenario queries**. Metrics: MAP (primary), BPREF, recip_rank, P@10. There were 26 runs from 10 teams. Best statute run: **scnu_1 (BERT, the only supervised team): MAP 0.3851, BPREF 0.3054, RR 0.5615, P@10 0.18**. Next: SSNCSE_NLP TF-IDF 0.3423; IMS_UNIPD TF-IDF stemmed 0.3383; BM25 runs 0.23 to 0.30 (SSN_NLP BM25 0.2975; LAWNICS BM25 0.2962). LAWNICS Law2Vec embeddings scored 0.2962 and GloVe 0.1462. Best Task 1a (precedent) MAP was **0.1573**, and every precedent run was unsupervised. Organisers' finding: Doc2Vec/GloVe embeddings performed poorly, "probably because these methods require a huge amount of data", while BERT trained on only 50 queries "shows promising results" — [CEUR Vol-2826 T1-1](https://ceur-ws.org/Vol-2826/T1-1.pdf). For comparison, AILA 2019 best statute MAP was 0.1566 (prior note).
- **AILA 2021** (third edition) dropped statute retrieval. It ran rhetorical-role labelling and summarisation only (15 teams, 74 runs) **[UNVERIFIED, search summary]** — [AILA 2020 site / search](https://sites.google.com/view/aila-2020/task-1-precedent-statute-retrieval).

**Belgium: BSARD**
- **BSARD** (Louis & Spanakis, ACL 2022; arXiv 2108.11792): more than 1,100 French native-speaker legal questions, labelled by experienced jurists against a corpus of more than 22,600 Belgian statutory articles. Best: a fine-tuned dense two-tower RoBERTa bi-encoder at **R@100 = 74.8** (74.78), Siamese bi-encoder 71.63, BM25 51.33. The arXiv v1 (unsupervised baselines only) reported a best of 50.8 R@100. Finding: fine-tuned dense retrieval "significantly outperforms" other systems **[UNVERIFIED per-model numbers, from leaderboard summaries]** — [arXiv 2108.11792](https://arxiv.org/abs/2108.11792v1); [ACL 2022.acl-long.468](https://preview.aclanthology.org/author-url/2022.acl-long.468/); [GitHub maastrichtlawtech/bsard](https://www.github.com/maastrichtlawtech/bsard).

**China: CAIL / TopJudge / LADAN**
- Already in the prior note: CAIL-small law-article macro-F1 is TopJudge 73.60, LADAN+TopJudge 77.10, LADAN+MTL 76.47. CAIL-big: LADAN+MTL 82.36 — [LADAN ACL 2020](https://aclanthology.org/2020.acl-main.280.pdf). CR4LJP's retrieve-top-5 method adds about +0.8 to +1.0 macro-F1 — [CCL 2023](https://aclanthology.org/2023.ccl-1.68.pdf).
- **Luo et al. (EMNLP 2017), "Learning to Predict Charges for Criminal Cases with Legal Basis"**: jointly predicts charges and extracts relevant law articles (attention over articles). Its related work notes that early charge prediction (Liu et al.) used **kNN over shallow textual features for 12 and 6 Taiwanese charges** **[UNVERIFIED details]** — [arXiv 1707.09168](https://arxiv.org/html/1707.09168).

**Europe: ECtHR article prediction**
- ECHR dataset (Chalkidis et al., ACL 2019): **11,478 ECtHR cases**, as cited in [HLDC](https://aclanthology.org/2022.findings-acl.278.pdf) **[V, the citing text]**.
- **LexGLUE** (Chalkidis et al., ACL 2022; arXiv 2110.00976). ECtHR Task A predicts which articles were violated and Task B which were allegedly violated, over 10 ECHR articles. Task A is harder. Published macro-F1 is about 64 to 68 on Task A and about 71 to 77 on Task B depending on model and version (e.g., RoBERTa-large 67.6 / 71.6 per the GitHub README) **[UNVERIFIED, version-dependent]** — [arXiv 2110.00976](https://arxiv.org/pdf/2110.00976); [GitHub coastalcph/lex-glue](https://github.com/coastalcph/lex-glue).
- Precedent-augmented ECtHR LJP (arXiv 2409.18644, 2024): baseline macro-F1 64.18 (Task A) / 73.56 (Task B). The authors report that adding retrieved precedents improves both **[UNVERIFIED, abstract/snippet]** — [arXiv 2409.18644](https://arxiv.org/pdf/2409.18644).

### Inferences
- The 7.57 vs 64.58 split on "the same" ILSI dataset suggests ILSI performance is very sensitive to masking or leakage of statute mentions in the facts. LawMate's FIR narratives may mention sections explicitly, and the "Act & Section" field is separate. LawMate should therefore state whether section strings are stripped from FIR text before embedding. Otherwise reviewers may suspect leakage like ILSI's.
- AILA statute retrieval used only 10 to 50 queries and still produced a citable shared task. LawMate's 30 synthetic FIRs is a comparable query count by that precedent, but AILA used real, judgment-derived queries.
- The pattern "supervised BERT beats BM25/TF-IDF even with 50 training queries" (AILA 2020), together with BSARD's fine-tuned-dense > BM25 result, supports LawMate using a dense retriever. Reviewers will still expect BM25 as a baseline.

### Gaps
- Did not read the LexGLUE paper's tables directly, so the ECtHR A/B per-model numbers are approximate.
- BSARD per-model numbers are from leaderboard aggregators, not the ACL PDF.
- CAIL2018's original baseline numbers and TopJudge's own reported numbers were not extracted in this run. The only TopJudge numbers available are the LADAN re-runs in the prior note.
- Could not find a published explanation reconciling the IL-TUR and InLegalBERT ILSI numbers.

## Q2. FIR-specific work: section/charge prediction from FIRs (any Indian language), FIR classification/summarisation, police complaint datasets, FIR-to-judgment retrieval

### Takeaway
Beyond the low-tier English FIR->IPC papers in the prior note, the only sizeable police-complaint NLP dataset found is the **I4C Hinglish cybercrime-complaint set** (HingRoBERTa: 74.41% accuracy, 71.49 F1). It predicts crime category, not statute. No Hindi, Marathi, Bengali or Kannada FIR text corpus with section labels was found, and no paper retrieves judgments from FIRs.

### Cited Findings
- **Rani, Singh, Saha, Shukla (IIT Kanpur), "Automated Classification of Cybercrime Complaints using Transformer-based Language Models for Hinglish Texts"**, arXiv 2412.16614, 21 Dec 2024. Real complaints from the **Indian Cybercrime Coordination Centre (I4C)**, released for the CyberGuard AI Hackathon 2024, in code-mixed Hinglish. Models: HingBERT, HingRoBERTa. Best is **HingRoBERTa at 74.41% accuracy and 71.49% F1** — [arXiv 2412.16614](https://arxiv.org/abs/2412.16614). A search summary gives about 85,875 complaints in 14 crime categories **[UNVERIFIED size/categories]** — same source.
- **Research Square rs-2885274** (IPC classification for offence incident reports) covers IPC chapters 14, 15, 16 and 22, with an IPC knowledge base of 251 rows **[UNVERIFIED, search summary]** — [Research Square](https://www.researchsquare.com/article/rs-2885274/v1); [ResearchGate](https://www.researchgate.net/publication/370575173_A_Novel_Method_of_Indian_Penal_Code_Section_Classification_for_Offence_Incident_Report). The prior note covers JurisAI (RF accuracy 87.25 on synthetic FIRs), the Springer crime-report classifier and IJCRT USE.
- **TransDocAnalyser / ICDAR 2023 FIR dataset**: this run's search summary says "over 1,300 FIRs" annotated with fields including statutes. The prior note recorded **544 annotated FIR images** from the GitHub page. The counts conflict, and the dataset may have several versions **[UNVERIFIED]** — [arXiv 2306.02142](https://arxiv.org/pdf/2306.02142); [GitHub FIR_Dataset_ICDAR2023](https://github.com/LegalDocumentProcessing/FIR_Dataset_ICDAR2023).
- **GitHub "AI-Based-FIR-Analysis-System"**: plain-language crime description -> ranked **BNS** section suggestions (text classification + NER), with optional Hindi and Marathi. A project repo with no peer-reviewed evaluation — [GitHub mryashe](https://github.com/mryashe/AI-Based-FIR-Analysis-System).
- **Bengali crime text classification** (news, not police records): a transformer model reports about 94% F1 for crime vs non-crime and about 97% F1 for crime type on Bengali news **[UNVERIFIED]** — [IEEE 10441195](https://ieeexplore.ieee.org/document/10441195). Bengali crime-headline classification — [ResearchGate](https://www.researchgate.net/publication/366701211_Bengali_Crime_News_Classification_Based_on_Newspaper_Headlines_using_NLP).
- **IMLJD** (arXiv 2605.19346, 2026): Indian matrimonial-litigation judgment dataset. Surfaced in the FIR search because of IPC labels, but it contains court judgments, not FIRs **[UNVERIFIED content]** — [arXiv 2605.19346](https://arxiv.org/pdf/2605.19346).
- A targeted search for 2025 to 2026 arXiv papers on **BNS section prediction from FIRs/police complaints with LLMs** returned **no relevant results** (search on 2026-11-18).

### Inferences
- The I4C Hinglish dataset is the closest real police-complaint NLP benchmark in India. It shows that code-mixed complaint text is hard (about 74% accuracy even for a coarse category). LawMate's Kannada FIRs are similarly informal and in the complainant's own voice, which supports going FIR->FIR first.
- **FIR-to-judgment retrieval remains unreported** after a second round of searches (see also prior note Q6).

### Gaps
- Could not confirm the I4C dataset's size, label set or availability from the full text.
- No Hindi, Marathi, Bengali, Tamil, Telugu or Kannada FIR text dataset with statute labels was found. This is an absence in web search results, not proof that none exists.
- No FIR summarisation paper (any language) surfaced in this run.

## Q3. Indic legal NLP: MILPaC, Indian-language legal datasets, legal MT, Kannada legal NLP, cross-lingual legal retrieval in any jurisdiction

### Takeaway
Indian multilingual legal NLP is dominated by **MT** (MILPaC, InLegalTrans, the JUST-NLP 2025 shared task) and **Hindi** court data (HLDC). **Kannada is absent from every benchmark found.** Cross-lingual legal retrieval has been studied only in Europe (LexCLiPR: ECtHR, 7 languages), Malta, Switzerland and Taiwan. LexCLiPR finds that **translating queries to English helps multilingual retrievers, and monolingual English retrievers on translated queries beat multilingual ones**. That makes a translate-then-retrieve baseline the obvious reviewer request for LawMate.

### Cited Findings
**Legal MT for Indian languages**
- **MILPaC** (Mahapatra et al., arXiv 2310.09765; ACM 2025): English plus 9 Indian languages, **no Kannada** (prior note). In the English->Indic table, commercial systems lead, e.g. Microsoft **31.0 BLEU** and Google 27.7 on MILPaC-IP **[UNVERIFIED, search summary of the table]** — [arXiv 2310.09765](https://arxiv.org/html/2310.09765v2).
- **InLegalTrans-En2Indic-1B** (law-ai, IIT Kharagpur group): IndicTrans2 fine-tuned on legal text. On a 10% MILPaC test split it beats base IndicTrans2 on every En->Indic pair, e.g. **Hindi BLEU 41.0 -> 56.9**, **Odia 6.6 -> 14.2**. Self-reported on the model card **[UNVERIFIED]** — [HF model card](https://huggingface.co/law-ai/InLegalTrans-En2Indic-1B).
- **JUST-NLP 2025** (workshop at IJCNLP-AACL 2025) had an English-Hindi legal MT shared task. One system (QLoRA-tuned IndicTrans2) reports **BLEU 46.67, chrF 70.03**. Another reports fine-tuned InLegalTrans giving the top BLEU (0.48) **[UNVERIFIED, search summary]** — [2025.justnlp-main.13](https://preview.aclanthology.org/ingest-ijcnlp-aacl/2025.justnlp-main.13.pdf); [2025.justnlp-main.15](https://preview.aclanthology.org/ingest-ijcnlp-aacl/2025.justnlp-main.15.pdf).

**Indian-language legal corpora**
- **HLDC** (Kapoor, Dhawan, Goel, Arjun, Bhatnagar, V. Agrawal, A. Agrawal, A. Bhattacharya, Kumaraguru, Modi; IIIT Hyderabad / IIIT Delhi / IIT Kanpur; Findings of ACL 2022) **[V]**. It crawled **1,221,950** Uttar Pradesh district-court documents from eCourts, kept more than 900K after cleaning, and has a **176,849-document bail corpus**. **Hindi text was extracted with Tesseract OCR** because lower-court documents are "highly unstructured and noisy". Bail-prediction splits are 70:10:20, with about a 60:40 positive:negative ratio. The best model (MTL, summarisation as the auxiliary task) reaches **78.53% accuracy in the district-wise setting** and beats all baselines. Performance is lower district-wise than all-districts — [ACL 2022.findings-acl.278](https://aclanthology.org/2022.findings-acl.278.pdf). (IL-TUR's BAIL version: 81% macro-F1, prior note.)
- **Kannada**: nothing new beyond the prior note's findings: the Tulu-RAG 18-document Kannada corpus, the Sci Rep 2026 machine-translated Kannada outcome prediction, the Karnataka HC Kannada translations, and the KSP Datathon prototypes.

**Cross-lingual legal retrieval (any jurisdiction)**
- **LexCLiPR** (Upadhya & Santosh T.Y.S.S., TU Munich; ACL 2025) **[V]**. Queries are concept headers from ECtHR case-law guides in **7 languages** (Eng 1,889 unique queries; Fre 1,269; Ita 971; Romanian 1,334; Rus 207; Turk 1,223; Ukr 420). Documents are English/French ECtHR judgments with about 112 to 129 paragraphs each. About 2.2 to 2.5% of paragraphs per query-judgment pair are relevant. Queries average 54 tokens and paragraphs 140 tokens. The metric is Recall@5%. Zero-shot averages are around **39 to 45 Recall@5%** on seen queries (e.g., mDPR two-tower 44.36 original / 44.61 translated; monolingual DPR on translated queries 44.55). Fine-tuned models on **unseen** queries fall to about 25 to 34 (best: BERT Siamese on translated data, 34.08). Findings: (i) retrieval-fine-tuned mDPR beats generic mBERT/mLegalBERT; (ii) **multilingual models do better with English-translated queries than with native-language queries, especially for low-resource languages**; (iii) **monolingual BERT/DPR beat multilingual models even with translated queries**; (iv) mDPR fine-tuned on native queries can close the gap but generalises poorly to unseen legal concepts. The paper names **India** as a multilingual jurisdiction that needs such CLIR — [ACL 2025.acl-long.683 PDF](https://aclanthology.org/2025.acl-long.683.pdf).
- **Maltese case law CLIR** ("Translating Justice", Springer 2024, DOI 10.1007/978-3-031-56069-9_24): NMT translates Maltese small-claims judgments into English so users can query in either language, and the system also labels rhetorical roles **[UNVERIFIED details]** — [ACM DL](https://dl.acm.org/doi/10.1007/978-3-031-56069-9_24).
- **"One Law, Many Languages"** (arXiv 2306.09237): Swiss multilingual legal benchmark (DE/FR/IT) with legal document-to-document retrieval. Reports that long documents and cross-lingual factors make retrieval harder **[UNVERIFIED numbers]** — [arXiv 2306.09237](https://arxiv.org/pdf/2306.09237).
- **Cross-lingual statutory article retrieval** (EasyChair preprint 15251): English legal questions -> Taiwanese (Chinese) statutes, for non-native speakers **[UNVERIFIED]** — [EasyChair](https://easychair.org/publications/preprint/lNSB/open).
- **LOIS project**: a multilingual legal WordNet for CLIR, noting that legal terms cannot be translated one-to-one **[UNVERIFIED]** — [Leiden repository](https://scholarlypublications.universiteitleiden.nl/access/item:2867420/view).

### Inferences
- LexCLiPR is the strongest citation for LawMate's design risk. Native low-resource queries against English judgments underperform translated queries. LawMate should report (a) a Kannada->English MT (IndicTrans2) -> BM25/English-dense baseline, and (b) its FIR->FIR monolingual Kannada step as a way to *avoid* direct cross-lingual matching for the statute signal. The second point is a defensible design argument grounded in LexCLiPR's finding that monolingual retrieval > cross-lingual.
- HLDC's use of Tesseract on noisy Hindi lower-court documents is the nearest precedent for LawMate's OCR/font-map recovery of Kannada FIR PDFs. It is worth citing as "OCR-noisy Indic legal text is standard".

### Gaps
- MILPaC base-IndicTrans2 numbers were not read from the PDF. The InLegalTrans gains are self-reported.
- No Kannada legal MT evaluation or Kannada->English legal CLIR paper was found.
- I did not read the full JUST-NLP 2025 overview, so the full shared-task list (e.g., whether any Indic retrieval or statute task exists) is unconfirmed.

## Q4. Multilingual embedding models (e5, LaBSE, BGE-M3, IndicBERT, MuRIL) for legal and Indic retrieval, and cross-lingual performance

### Takeaway
No benchmark combines **legal**, **Indic** and **cross-lingual** retrieval. On Indic general retrieval, **BGE-M3 generally beats multilingual-e5, and both far outperform LaBSE**. multilingual-e5 is specifically hurt on long documents by its 512-token limit, which is directly relevant to long FIRs and judgments in LawMate. On legal retrieval (English-centric MLEB), legal-domain-adapted commercial embedders lead.

### Cited Findings
- **Hindi-BEIR** (arXiv 2408.09437, 2024; extended in the NAACL 2025 paper "Benchmarking and Building Zero-Shot Hindi Retrieval Model with Hindi-BEIR and NLLB-E5"). Average nDCG@10: **BGE-M3 47.29, mE5 39.93, LaBSE 18.72** (LASER 3.26). Retrieval-fine-tuned models "vastly outperform" task-agnostic sentence encoders (LASER, LaBSE). mE5's "shorter context length of 512 tokens hurts [its] performance compared to BGE-M3, which can handle 8192 tokens" **[UNVERIFIED, numbers quoted in search snippet]** — [arXiv 2408.09437](https://arxiv.org/pdf/2408.09437); [NAACL 2025.naacl-long.220](https://aclanthology.org/2025.naacl-long.220.pdf).
- **IndicRAGSuite / IndicMSMarco** (Prasanjith, More, Kunchukuttan, Dabre; arXiv 2506.01615, June 2025, "WIP"): 1,000 MS MARCO-dev queries manually translated into **13 Indian languages**, plus LLM-generated training data from Wikipedias of 19 Indian languages — [arXiv abs](https://arxiv.org/abs/2506.01615). Per a search summary, **BGE-M3 has the best or near-best MRR in 8 of 13 languages, and multilingual-e5-large is best in 4** **[UNVERIFIED; Kannada-specific numbers not obtained]** — [arXiv PDF](https://arxiv.org/pdf/2506.01615).
- **Persona/instruction retrieval in 12 Indian languages** (arXiv 2601.10205, Jan 2026): 8 frozen multilingual encoders. **E5-Large-Instruct** has the best Recall@1, **27.4% monolingual and 20.7% cross-lingual**. LaBSE and BGE-M3 cover all 12 languages, E5-Large-Instruct 11 **[UNVERIFIED]** — [arXiv 2601.10205](https://arxiv.org/abs/2601.10205v1).
- **Kannada FLORES cross-lingual sentence retrieval** (IndicXtreme), from the Vyakyarth model card (Krutrim): **MuRIL 88.4, IndicBERT 89.1, jina-embeddings-v3 96.8, Vyakyarth 99.2**. mE5 and LaBSE are not listed. This is vendor-reported **[UNVERIFIED]** — [HF krutrim-ai-labs/Vyakyarth](https://huggingface.co/krutrim-ai-labs/Vyakyarth).
- **L3Cube-IndicSBERT** (arXiv 2304.11434): IndicSBERT beats mBERT, MuRIL and LaBSE on STS benchmarks across 10 Indic languages including Kannada (similarity, not retrieval) **[UNVERIFIED numbers]** — [arXiv 2304.11434](https://arxiv.org/pdf/2304.11434).
- **MLEB, Massive Legal Embedding Benchmark** (Butler, Butler, Malec, Isaacus; arXiv 2510.19365, Oct 2025): 10 evaluation sets, 7 newly built to fill domain and jurisdiction gaps. Initial leaderboard (21 Oct 2025) by nDCG@10: **Kanon 2 Embedder 86.03, Voyage 3 Large 85.71, Voyage 3.5 84.07**. Legal-domain-adapted models lead. A secondary review says Gemini Embedding, #1 on MTEB, ranks only 7th on MLEB **[UNVERIFIED secondary claim]**. Cohere could not be evaluated because of its terms of service — [arXiv 2510.19365](https://arxiv.org/html/2510.19365v1); [review](https://www.themoonlight.io/review/the-massive-legal-embedding-benchmark-mleb).
- **LexCLiPR** (Q3) did not test e5/BGE-M3. Its multilingual models (mBERT, mLegalBERT, mDPR) trail monolingual models on translated queries — [ACL 2025](https://aclanthology.org/2025.acl-long.683.pdf).
- On cross-lingual fact-checked claim retrieval (SemEval-2025 Task 7), BGE-M3 beat LaBSE **[UNVERIFIED]** — [arXiv 2512.20950](https://arxiv.org/pdf/2512.20950).

### Inferences
- LawMate's choice of multilingual-e5-large is reasonable (retrieval-tuned, and better than LaBSE on Indic retrieval). The literature suggests **BGE-M3 as the natural ablation**, especially for long FIRs and judgments, because e5's 512-token truncation is a documented weakness (Hindi-BEIR).
- No paper reports e5 or BGE-M3 on Kannada legal text. LawMate's lawyer-graded results would be the first data point. The paper should state the truncation strategy (first 512 tokens vs chunk-and-pool).

### Gaps
- Kannada-specific MRR/nDCG for mE5-large vs BGE-M3 (IndicMSMarco) was not obtained. The arXiv HTML returned 404 and the abstract has no numbers.
- No legal-domain benchmark includes Indian-language queries. MLEB's jurisdictions were not checked for India.

## Q5. Hindi/Indic legal LLM or benchmark efforts touching statutes (IL-TUR, HLDC, others)

### Takeaway
Indic-language legal benchmarks are either exam-QA (BhashaBench-Legal: English plus Hindi), bail prediction (HLDC), or MT (MILPaC/IL-TUR L-MT). **None evaluates statute identification in an Indian language.** Across the board, LLMs score lower in Hindi than in English.

### Cited Findings
- **BhashaBench V1** (BharatGen; arXiv Oct 2025). Search summaries say it appeared in Findings of EMNLP 2026 **[UNVERIFIED venue]**. It has 74,166 exam-derived QA pairs (52,494 English, 21,672 Hindi) across Agriculture, **Legal**, Finance and Ayurveda, and evaluates 29+ LLMs. Models do better on English than Hindi in every domain. **GPT-4o: 76.49% on Legal** vs 59.74% on Ayurveda **[UNVERIFIED, search summary]** — [aitopics record](https://aitopics.org/doc/arxivorg:79FD241E); [review](https://www.themoonlight.io/review/bhashabench-v1-a-comprehensive-benchmark-for-the-quadrant-of-indic-domains).
- **BhashaBench-Legal (BBL)** HF release (CC BY 4.0, gated): **24,365 questions (17,047 English, 7,318 Hindi)** from 50+ government exams across 20+ legal subject domains. Hindi accuracy is lower than English. Constitutional Law, Legal Theory and Corporate Law reach about 80% — [HF bharatgenai/BhashaBench-Legal](https://huggingface.co/datasets/bharatgenai/BhashaBench-Legal). No Kannada.
- **HLDC bail**: MTL 78.53% accuracy (district-wise), as in Q3 **[V]** — [ACL](https://aclanthology.org/2022.findings-acl.278.pdf). IL-TUR BAIL: 81% macro-F1. IL-TUR LSI: LeSICiN 28.08 macro-F1 (prior note) — [IL-TUR](https://aclanthology.org/2024.acl-long.618.pdf).
- Prior note already covers: ILSIC (2026; lay English queries, best macro-F1 about 14.8), PROSLEX (ICAIL 2026; 7 IPC labels, GPT-4 CoT 0.75 macro-F1), the HHAI-WS 2025 LLM-LSI work (17 to 30 macro-F1), Vats et al. (EMNLP Findings 2023), NyayaRAG (AACL 2025), INLegalLlama (COLING 2025) and Aalap.

### Inferences
- The "English > Hindi" gap on BhashaBench supports LawMate's design. It never asks an LLM to reason over Kannada statutes. It uses a Kannada neighbour vote, then English judgments.
- A statute-identification benchmark in an Indian language is an open slot. LawMate's 1,725 FIRs with gold "Act & Section" fields could become one (licensing and ethics permitting).

### Gaps
- BhashaBench's venue and legal-subset numbers were not verified from the PDF.
- No Marathi, Bengali or Tamil legal benchmark touching statutes was found in this run.

## Q6. Neighbour voting / kNN over similar cases to infer statutes or charges

### Takeaway
kNN with majority or weighted voting is an **old and simple baseline** in legal classification: Taiwanese charges (Liu et al.), Mauritian judgments (83.5% accuracy with segment voting), and nearest-case label imputation for ECHR. Recent work uses retrieved neighbours as **features or few-shot exemplars** (CR4LJP k=5, PROSLEX, ILSIC; see prior note). No work found uses neighbour-voted statutes **as a re-ranking signal for a second retrieval stage**, which is what LawMate does.

### Cited Findings
- **Liu et al.**: kNN over shallow character, word and phrase features to classify **12 and 6 Taiwanese criminal charges**, as cited in Luo et al. EMNLP 2017 **[UNVERIFIED details]** — [arXiv 1707.09168](https://arxiv.org/html/1707.09168).
- **Pudaruth et al. (2018), "An innovative multi-segment strategy for the classification of legal judgments using the k-nearest neighbour classifier"**: 401 judgments in 18 categories. Each judgment is split into equal segments, each segment is classified by kNN, and a plurality vote gives the label. **83.5% accuracy**, about 10.5 points better than classifying whole documents **[UNVERIFIED, search summary]** — [ResearchGate](https://www.researchgate.net/publication/316442210_An_innovative_multi-segment_strategy_for_the_classification_of_legal_judgments_using_the_k-nearest_neighbour_classifier).
- **"Label Indeterminacy in AI & Law"** (arXiv 2510.17463, Oct 2025): describes imputing ECHR Chamber-case labels from the most similar Grand Chamber case (1-NN). It notes this assumes "similar cases should share decisions" **[UNVERIFIED details]** — [arXiv 2510.17463](https://arxiv.org/pdf/2510.17463).
- Already in the prior note: **CR4LJP** (top-5 similar cases, mean vector, +0.81 to +0.98 macro-F1 on CAIL), **PROSLEX** (kNN few-shot exemplars, K in {2, 4, 6}), **ILSIC** (SBERT-selected 2-shot exemplars; SBERT retrieval about 9.2 macro-F1), **LAS-SCR** (similar-case correction) and **ML-kNN** (Zhang & Zhou 2007).
- A counter-view relevant to section-based re-ranking (prior note): arXiv 2610.07437 (Oct 2026) argues that sharing a statute does not make a precedent relevant on IL-PCR — [arXiv](https://arxiv.org/html/2610.07437).

### Inferences
- LawMate's weighted neighbour vote is an instance of distance-weighted ML-kNN label propagation. It should be framed that way, not as a new method. The novelty is the **FIR->FIR neighbour space in Kannada** plus **using the voted sections as a soft feature for cross-lingual judgment ranking**.
- The ILSIC SBERT-retrieval figure (about 9.2 macro-F1 on lay queries) and the ILSI range (8 to 65 macro-F1, setup-dependent) are reasonable reference points if LawMate reports a standalone section-recovery F1 for its 5-NN vote.

### Gaps
- No paper reports kNN statute voting over **police reports** specifically.
- The Pudaruth et al. and Liu et al. numbers were not checked against the original papers.
