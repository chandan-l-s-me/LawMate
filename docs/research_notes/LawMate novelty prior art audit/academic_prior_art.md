# Academic prior-art audit of LawMate's retrieval-side novelty claims (as of 18 November 2026)

**Scope and method.** This audit checks each of the eight retrieval-side claims against academic literature only. Patents and commercial products are out of scope; deployed police tools such as NARIT AI and KSP.AI are covered in `novelty_update.md` and appear here only as context. It builds on and does not repeat the earlier passes: `LawMate novelty and publication readiness/` (17 Oct 2026), `LawMate publishability with 4210 results/novelty_update.md` (16 Nov 2026), and `LawMate related work retrieval drafting/case_retrieval.md` and `statute_fir_indic.md` (18 Nov 2026). Works already verified there are cited with the tag **[prior notes]**. All new searching was done on 18 Nov 2026.

Verification tags:
- **[opened]**: the page, PDF or full text was read in this session.
- **[abstract via API]**: the abstract was read through the Crossref, Semantic Scholar or arXiv API. The full text was not read.
- **[record only]**: a registry confirms the work exists (title, venue, date), but no content was read.
- **[snippet only]**: seen only in a search-engine summary. Treat these as leads, not as citable facts.

Not searched directly: Google Scholar, IEEE Xplore full-text search, SpringerLink search, ACM DL search and SSRN search. The substitutes were Crossref bibliographic search, which indexes IEEE, Springer, ACM and SSRN DOIs, the arXiv API, the Semantic Scholar API (mostly rate-limited, HTTP 429), the GitHub repository-search API and a general web search engine. OpenAlex returned HTTP 429 for every query. The full query log is in the last section.

---

## Claim 1. A police FIR as the query for judgment/precedent retrieval (FIR-to-judgment retrieval), in any language

### Takeaway
**Closest prior work:** no academic paper formulates and evaluates FIR-to-judgment ranked retrieval. The nearest works are unevaluated FIR-plus-"past cases" pipelines (JurisMate, IJEMR Apr 2026; IntelliVision, Oct 2026) and a 2026 IEEE chatbot (Neethi AI) that serves police users and retrieves Supreme Court judgment chunks but does not use an FIR as the query or report FIR-to-judgment ranking metrics. Student GitHub prototypes going back to 2019 (CourtCal) pair "FIR creation, section prediction, similar cases fetching". **Pre-empted? No, as an evaluated task. Yes, as a bare idea.** **Rating: Novel as a formulated, evaluated ranked-retrieval task. Hedge with "to our knowledge" and do not claim the idea of linking FIRs to case law.**

### Cited Findings
- The arXiv API for `all:FIR AND (all:police OR all:judgment OR all:precedent OR all:"Nyaya Sanhita")` returns only one relevant paper, TransDocAnalyser (2023, FIR form-image extraction). `all:"police report" AND (retrieval OR "case law" OR precedent)` returns one Brazilian femicide-risk LSTM paper (arXiv 2401.12980), which does no case-law retrieval [opened, API] — [arXiv API](https://export.arxiv.org/api/query?search_query=all:%22police+report%22+AND+(all:retrieval+OR+all:%22case+law%22+OR+all:precedent)); [TransDocAnalyser](https://arxiv.org/abs/2306.02142)
- **Neethi AI** (Ramani Bai V et al.; IEEE ICIICE, 18 Apr 2026) is a "judiciary chatbot" built on CrewAI multi-agents. It uses hybrid RAG (BGE-M3 dense plus BM25 sparse in Qdrant) over 12 statutes, including BNS/BNSS/BSA, and **37,965 Supreme Court judgment chunks**. Its pipeline is "role-aware", adapting output for "citizens, lawyers, legal advisors, and **police personnel**". It drafts "bail applications, **FIR drafts**, legal notices", and offers voice interaction "in 12 Indian languages using Sarvam AI". The evaluation is described only as "high retrieval precision, sub-300ms latency … strong user satisfaction", with no FIR query set and no ranking metric in the abstract [abstract via API] — [DOI 10.1109/ICIICE69672.2026.11565303](https://doi.org/10.1109/ICIICE69672.2026.11565303); [Semantic Scholar](https://www.semanticscholar.org/paper/05a0726fed3b26866ebaf09d2dc2b47d14250042)
- **JurisMate** (IJEMR 16(2), Apr 2026) does FIR structuring with Gemini 1.5 and uses pgvector to "retrieve relevant laws and past cases". It names no dataset and reports no retrieval metrics [prior notes] — [IJEMR](https://ijemr.vandanapublications.com/index.php/j/article/view/1854)
- **IntelliVision** (IRE Journals 10(4), Oct 2026) is an FIR draft generator with an unspecified "similar-case retrieval" step and reports no retrieval results [prior notes] — [IRE Journals](https://www.irejournals.com/paperhtml/1723768/1723768.html)
- **"AI-Powered System for Smart Case Prediction and IPC Guidance"** (Dubey et al., IEEE ICSCSS, 20 Aug 2025) applies OCR and LLMs to **handwritten case descriptions** and produces "contextually relevant IPC recommendations". "Case prediction" here means classification. The abstract mentions no judgment retrieval [abstract via API] — [DOI 10.1109/icscss64956.2025.11501095](https://doi.org/10.1109/icscss64956.2025.11501095); [Semantic Scholar](https://www.semanticscholar.org/paper/e49faaa3052d6e59dd7d31f27f3f5875cbbc1acb)
- **"Legal Ease: AI-Powered FIR Assistant for Police Officers"** (Pokhriyal, Joon, Mishra, Chugh; *Journal of Multi Disciplinary Engineering Technologies* 19(1), 20 Dec 2025). No abstract is deposited and the publisher site failed TLS, so its content is unknown [record only] — [DOI 10.64992/jmdet.vol.19.issue.1.10](https://doi.org/10.64992/jmdet.vol.19.issue.1.10)
- **LexCopilot** (IEEE ICACT, Sept 2026) drafts legal notices (not FIRs) and includes "real-time case precedent search integrated with the Indian Kanoon legal database". It reports drafting time, not retrieval metrics [abstract via API] — [DOI 10.1109/ICACT70625.2026.11748567](https://doi.org/10.1109/ICACT70625.2026.11748567)
- **"Augmented Question-guided Retrieval (AQgR) of Indian Case Law"** (Vishnuprabha et al., arXiv 2508.04710, Jul 2025) generates legal questions from factual scenarios to retrieve Indian case law and is evaluated on a subset of FIRE 2019 (AILA). Queries are AILA fact situations, not FIRs [abstract via API] — [arXiv 2508.04710](https://arxiv.org/abs/2508.04710)
- **Legal Lens** (Srija Lakshmi, Anita Sofia, Kumuthaveni; IJSRSET 13(5), 11 Oct 2026) answers natural-language "factual, statutory, or issue-based" queries over 26,690 Supreme Court judgments. It is evaluated on AILA 2019 Task 1 and never mentions FIRs or police [opened, Zenodo record] — [Zenodo](https://zenodo.org/records/23295595)
- GitHub prototypes (not peer-reviewed) that pair FIRs with past cases:
  - **CourtCal** (2019): "FIR creation, Section prediction, similar cases fetching, Case assignment" [opened README; one line only] — [GitHub MSobiya/CourtCal](https://github.com/MSobiya/CourtCal)
  - **Indian Legal Advisor AI**: "InLegalBERT & FAISS RAG Retrieval … retrieves similar precedents" plus "FIR Document Analysis: Uploads scanned FIRs for OCR text extraction, timeline generation, and risk assessment". In the README, precedent retrieval and FIR analysis are separate features [opened README] — [GitHub bharath24-cloud/LEGAL-CHATBOT-ADVISOR](https://github.com/bharath24-cloud/LEGAL-CHATBOT-ADVISOR)
  - **LegalQuestor** (2025): "auto-generated FIRs, and access to past case precedents" [repo description only] — [GitHub Divyaverma31/LegalQuestor](https://github.com/Divyaverma31/LegalQuestor)
- Police-report work outside India is report-to-report similarity, not report-to-case-law (Brazil, ICMLA 2021; Springer 2023) [prior notes] — see `novelty_update.md` Q1.

### Inferences
- The defensible claim is the one the 16 Nov pass proposed: "to our knowledge, the first **formulation and evaluation** of judgment retrieval with police FIRs as queries". Neethi AI is a new entry the paper should cite, because it combines police-user framing, FIR drafting and SC-judgment retrieval in one IEEE paper. A reviewer could read it as "FIR + judgments already done". The difference is that Neethi's queries are chatbot questions, not FIRs, and it reports no ranked-retrieval evaluation.
- Prototype repositories show that "FIR → similar cases" is a common student-project idea. That is why the claim must rest on the **evaluation** (graded relevance, metrics, baselines), not on the pipeline.

### Gaps
- IEEE Xplore full-text and Google Scholar were not queried, and IEEE conference abstracts are often not deposited with Crossref (VeriFIR, Legal Ease, LexCopilot and Neethi AI had none there; Semantic Scholar had three). An unindexed Indian college IEEE paper that evaluates FIR-to-judgment retrieval cannot be ruled out.
- Semantic Scholar keyword queries "police report case law retrieval" and "first information report precedent retrieval" failed with HTTP 429 again, so they remain unrun.

---

## Claim 2. Cross-lingual legal retrieval: Kannada (or any Indian-language) query, English judgments

### Takeaway
**Closest prior work (new):** "Democratizing Legal Information in India through Multilingual Semantic Retrieval" (Bangwal, Gusain, Rana, Sharma, Kumar; Maharaja Agrasen Institute of Technology, New Delhi; PDF on GitHub, repo created 21 Jul 2026, venue not stated). It evaluates **100 queries in Indian languages** (Hindi, Bengali, Tamil, Telugu, Marathi, Gujarati "and other languages") against **English Indian legal cases** (the LeSICiN corpus) with **three-tier expert-assigned relevance**, using translate-then-embed (IndicTrans2 to English, then MiniLM). **Pre-empted? Yes for the generic claim "first Indian-language-query to English Indian-case retrieval evaluation". No for Kannada and no for police-document queries against real judgments.** **Rating: Incremental for the generic cross-lingual claim; Novel in combination only as "Kannada FIR queries → English court judgments".**

### Cited Findings
- **MAIT paper, full text read.** The framework lets users "access the semantically relevant legal cases in twenty-two Indian regional languages", based on IndicTrans2 and a transformer embedding model that "encode[s] legal texts into the common English embedding semantic space". Queries "posed in local languages are translated and embedded" and matched by HNSW vector search. The model is MiniLMv2 (cited) run through ONNX. The case corpus is "taken out of the LeSICiN of cases database … It contains 42,835 annotated cases". The evaluation set is "100 queries written in different Indian languages, such as Hindi, Bengali, Tamil and Telugu, and Marathi, Gujarati and other languages … annotated manually and … assigned a three-tier relevance ranking of legal case, according to the opinion of experts". Reported results: P@1 0.9833, P@3 0.5222, P@5 0.3133; NDCG@1 0.9833, NDCG@3 0.6203, NDCG@5 0.4483. The paper claims "fifteen to twenty percent improvements in NDCG at rank 3 relative to … BM25". **Kannada is not named anywhere in the text** (grep). It contains no FIRs, no statute signal and no venue or publication statement [opened] — [GitHub repo](https://github.com/your-rajat/democrartic_legal_research_paper); [PDF](https://raw.githubusercontent.com/your-rajat/democrartic_legal_research_paper/main/Legal%20Research%20paper.pdf)
- The repository description says "Published research … achieving 98.33% Precision@1", but neither the repo nor the PDF names a venue. An exact-title web search found no indexed publication [opened; snippet search] — [GitHub API repo record](https://api.github.com/repos/your-rajat/democrartic_legal_research_paper)
- **"Robust Cross-Lingual Legal Question Pair Similarity Analysis for English-Marathi"** (Pathak, Penurkar, Daryapurkar; IJETT 74(10), 10 Nov 2026) is question-pair matching, not judgment retrieval. Its design is close to LawMate's bridging idea: "language-independent legal anchoring signals in the form of statutes/sections/articles in Latin and Devanagari scripts" alongside a multilingual encoder. Results: English F1 0.935 vs Marathi 0.852 with an English-tuned threshold, rising to 0.867 with a few Marathi labels; MRR ≈ 0.82 [abstract via API] — [DOI 10.14445/22315381/ijett-v74i10p118](https://doi.org/10.14445/22315381/ijett-v74i10p118)
- **"Bridging Legal Language Barriers Using Explainable AI"** (Manish Thirunavu D; IJLTEMAS, 16 Jul 2026) does multilingual (English, Hindi, Tamil) QA over 21 Indian acts via translation, FAISS and Mistral, reaching "78.4% precision@5". Its retrieval targets **statute passages**, not judgments [abstract via API] — [DOI 10.51583/ijltemas.2026.150600109](https://doi.org/10.51583/ijltemas.2026.150600109)
- Neethi AI (Claim 1) offers voice input in 12 Indian languages over SC judgment chunks, but its abstract reports no cross-lingual retrieval evaluation [abstract via API] — [DOI](https://doi.org/10.1109/ICIICE69672.2026.11565303)
- **Tulu legal comprehension** (Shetty, Setty, Vidra; arXiv 2608.28645, 13 Aug 2026) has LLMs classify **legal complaints written in Tulu**, transliterated across Dravidian scripts (Kannada script worked best), with RAG over "a corpus of Kannada legal papers". This is classification, not ranked judgment retrieval, and the retrieval corpus is Kannada, not English [abstract via API] — [arXiv 2608.28645](https://arxiv.org/abs/2608.28645)
- **Insaafai** (Vishwakarma & Vishwakarma; IJARSCT, 14 Sept 2026) is SBERT retrieval over 575 IPC/BNS **statute** records with "multilingual presentation". The authors state it "does not include an expert-labelled benchmark" [abstract via Crossref] — [DOI 10.48175/ijarsct-38266](https://doi.org/10.48175/ijarsct-38266)
- Bengali-language legal RAG exists for **Bangladesh** jurisdiction only: LegalRAG on bilingual Bangla/English Police Gazettes (IJCNN 2025), and a smartphone RAG over statutes (arXiv 2609.24177, 21 Sept 2026) whose abstract excludes "queries that require judicial precedent or case-law reasoning" [abstract via API] — [arXiv 2504.16121](https://arxiv.org/abs/2504.16121); [arXiv 2609.24177](https://arxiv.org/abs/2609.24177)
- FIRE 2025's IR tracks found by a Crossref container scan include SqCLIR (spoken-query CLIR for Indic languages), CLMIR (math), CMIR (code-mixed social media) and a Sanskrit–English CLIR paper. **None is legal** [record only, titles] — [SqCLIR 2025 findings DOI](https://doi.org/10.1145/3777867.3778262); [Sanskrit–English CLIR DOI](https://doi.org/10.1145/3777867.3777871). SqCLIRIL (*Pattern Recognition Letters* 2026) is general-domain spoken CLIR [record only] — [DOI 10.1016/j.patrec.2025.08.022](https://doi.org/10.1016/j.patrec.2025.08.022)
- JUST-NLP 2025 (IJCNLP-AACL workshop on Indian legal NLP) has 19 legal papers. None is cross-lingual retrieval; the language work is English→Hindi legal MT and summarisation. The only retrieval paper is Nyay-Darpan (English consumer law) [opened, volume listing] — [ACL Anthology 2025.justnlp-main](https://aclanthology.org/volumes/2025.justnlp-main/)
- Outside India: LexCLiPR (ECtHR, 7 languages, ACL 2025), LEMUR (EU legislation, 25 languages, EACL SRW 2026) and Vietnamese labour-law cross-lingual QA (arXiv 2609.27376) [abstracts via API; LexCLiPR in prior notes] — [LexCLiPR](https://aclanthology.org/2025.acl-long.683/); [LEMUR, arXiv 2602.09570](https://arxiv.org/abs/2602.09570); [arXiv 2609.27376](https://arxiv.org/abs/2609.27376)

### Inferences
- The 16 Nov judgement "first Indic-language-query to English-judgment retrieval evaluation: defensible with hedge" **no longer holds as worded**. The MAIT paper did exactly that (several Indian languages, English Indian case documents, three-level expert relevance, P@k/NDCG@k, BM25 baseline). It is unrefereed or of unknown venue, but it is public, and a reviewer who finds it will reject the broad claim. Narrow it to: "to our knowledge, the first **Kannada**-query legal retrieval evaluation, and the first with **police FIRs** as queries against **court judgments**".
- The MAIT paper is also a useful baseline citation. Its pipeline (IndicTrans2 → English embedding) is exactly the translate-then-retrieve baseline that LexCLiPR's findings recommend and that LawMate should report.
- The MAIT figures look internally inconsistent. With 100 queries, P@1 must be a multiple of 0.01, so 0.9833 implies about 60 or 120 effective queries or averaging over runs. NDCG@1 equalling P@1 also suggests binary rather than graded scoring at rank 1. Cite it for its setup, not its numbers.
- The English–Marathi paper pre-empts the specific argument that **statute/section strings are a language-independent anchor across Indian languages**, though only for question-pair similarity. LawMate should cite it when it argues that section identifiers "carry" a Kannada query to English judgments.

### Gaps
- The MAIT paper's venue, whether it was peer reviewed, and its exact language list (Kannada is unconfirmed; "22 languages" is claimed for the system, not the test set) are unknown.
- Kannada-specific legal CLIR results are absent from every source found.
- ICON 2025 proceedings could not be scanned (ACL Anthology volume and event URLs returned 404 from this environment).

---

## Claim 3. Statute evidence inferred by neighbour voting over a separate same-language FIR corpus, then used to rank judgments in a different language and corpus

### Takeaway
**Closest prior work:** IL-PCSR (EMNLP 2025) borrows the statutes cited by top-ranked precedents to re-rank precedents, which is statute feedback **within one English judgment corpus**. GLIER (ACL 2026) and the predicted-charge cascade in the June 2026 charge audit use **generated or predicted** charges from the query itself. In other fields, kNN voting of controlled-vocabulary labels from neighbours (MeSH indexing; IPC codes in CLEF-IP patent search) is decades old. **Pre-empted? Only piecewise.** No work found infers statute labels from a **different document collection of a different genre** (police FIRs) and uses them as a pivot to rank **another-language** corpus (English judgments). **Rating: Novel in combination.** kNN label voting and statute feedback are each established; the cross-corpus, cross-genre, cross-language pivot is not found.

### Cited Findings
- **IL-PCSR**: stage 2 expands the query's candidate statutes with those cited by top-ranked precedents and re-ranks, raising PCR F1 from 38.77 to 43.31 and MAP from 50.21 to 54.43. It works on one corpus of English SC/HC judgments [prior notes] — [arXiv 2511.00268](https://arxiv.org/abs/2511.00268)
- **GLIER**: the charge is generated from the query facts and a binary charge-match feature is fused with BM25 and element overlap. Removing charge features costs 16.39 MAP on LeCaRDv2 [prior notes] — [arXiv 2604.23779](https://arxiv.org/abs/2604.23779)
- **Charge audit** (Liu, Tan, Liu; arXiv 2606.12993): a predicted-charge cascade recovers 76.6% / 6.6% / −25.5% of the BM25→SOTA gap on LeCaRDv2 / LeCaRDv1 / CAIL2022 [prior notes] — [arXiv 2606.12993](https://arxiv.org/abs/2606.12993)
- **kNN label voting from neighbours in biomedical indexing**: Huang, Névéol & Lu, "Recommending MeSH terms for annotating biomedical articles" (JAMIA 18(5), Sept 2011) [record only] — [DOI 10.1136/amiajnl-2010-000055](https://doi.org/10.1136/amiajnl-2010-000055). NLM's Medical Text Indexer uses a "PubMed Related Citations" modified-kNN step that extracts MeSH headings from neighbouring citations. Related systems rank candidate terms by how many neighbours carry them, or by distance-weighted votes ("inverse squared estimated distances as weights") [snippet only] — [PMC article (search result)](https://pmc.ncbi.nlm.nih.gov/articles/PMC4765864); [NLM LHNCBC PDF](https://www.lhncbc.nlm.nih.gov/LHC-publications/PDF/pub2007036.pdf)
- **Classification codes as a retrieval signal in patent prior-art search (CLEF-IP 2009–2011)**: [snippet only for each]
  - Ranked lists were filtered to documents sharing an IPC class with the query patent — [CLEF-IP tasks page](https://www.ifs.tuwien.ac.at/~clef-ip/tasks.shtml)
  - Verma & Varma, "Exploring Keyphrase Extraction and IPC Classification Vectors for Prior Art Search" (CLEF 2011) — [webis anthology](https://ir.webis.de/anthology/2011.clef_workshop-2011w.35)
  - The BiTeM group used kNN for IPC coding, with a ~2% gain from multi-collection classification — [CEUR Vol-1176](https://ceur-ws.org/Vol-1176/CLEF2010wn-CLEF-IP-TeodoroEt2010.pdf)
  - Giachanou, Salampasis & Paltoglou, "Multilayer source selection as a tool for supporting patent search and classification" (*Information Retrieval Journal*, Oct 2015) suggests relevant IPC codes to support a filtered search and reports gains on CLEF-IP 2011 — [DOI 10.1007/s10791-015-9270-2](https://doi.org/10.1007/s10791-015-9270-2)
- **Pseudo-relevance feedback can hurt head precision in statute retrieval**: in a 2026 Polish statutory-retrieval study, dense-PRF scored 46.2% Hit@1 vs 52.3% for dense, but gained 6.1 points at k=20 and 9.9 at k=100 [snippet only] — [arXiv 2608.30929](https://arxiv.org/pdf/2608.30929)
- **Statute strings as a language-independent anchor** (English–Marathi question pairs, Nov 2026) is detailed under Claim 2 [abstract via API] — [DOI](https://doi.org/10.14445/22315381/ijett-v74i10p118)
- kNN/ML-kNN voting for legal labels (Liu et al., Taiwanese charges; Pudaruth et al. 2018; CR4LJP top-5; PROSLEX and ILSIC kNN exemplars) is established [prior notes] — see `statute_fir_indic.md` Q6.
- The arXiv API for `all:"case retrieval" AND all:"charge" AND (predicted OR prediction) AND all:"similar cases"` and for `all:legal AND all:retrieval AND (all:"nearest neighbor" OR all:kNN) AND (statute OR charge OR "law article")` returned **zero** results [opened, API] — [arXiv API](https://export.arxiv.org/api/query?search_query=all:%22legal%22+AND+all:%22retrieval%22+AND+(all:%22nearest+neighbor%22+OR+all:kNN)+AND+(all:statute+OR+all:charge+OR+all:%22law+article%22))

### Inferences
- The mechanism should be framed as **distance-weighted kNN label propagation (as in MeSH indexing) used as statute-space pseudo-relevance feedback (as in IL-PCSR), with the feedback corpus deliberately chosen to be monolingual with the query**. Only the last part (feedback from a *separate, same-language, different-genre* corpus, crossing languages through statute identifiers) is distinctive.
- The patent literature is a strong, rarely cited analogue. CLEF-IP systems inferred or borrowed IPC codes and used them to filter or re-rank prior-art candidates. A reviewer from IR may raise it, and citing it pre-emptively makes the "novel in combination" framing more credible.
- The Polish PRF result is a caution. Neighbour-derived labels add recall but can disorder the head, which is consistent with LawMate needing a learned reranker (Claim 5).

### Gaps
- No search was run in Chinese-language venues (CNKI) for "similar-case law-article feedback".
- The MeSH and CLEF-IP details are from search summaries. The papers were not opened.

---

## Claim 4. Fusion of semantic similarity with weighted section coverage (α = 0.6), declared sections at full weight, act-aware section keys

### Takeaway
**Closest prior work:** GLIER (ACL 2026) fuses label match, element overlap and BM25. Two new 2026 Indian items were found. **Legal Lens** (IJSRSET, Oct 2026) re-ranks SC judgments with a 13-feature logistic regression that includes separate **"act similarity"** and **"section similarity"** features. **IHLawRecommender** (J. Cognitive HCI, 2026) combines semantic similarity with IPC-keyword relevance and crime severity in a "weighted payoff function". Act-qualified section identifiers are standard (ILSIC, OpenNyAI, IL-PCSR). **Pre-empted? Yes for the fusion form and for act-aware keys.** The specific weighting (declared sections at full weight, neighbour sections down-weighted) is a design detail not seen elsewhere. **Rating: Not novel for the fusion and act-aware keys. At most Incremental for the declared-vs-inferred weighting.**

### Cited Findings
- **Legal Lens** has two stages: TF-IDF, BM25 and 100-dimensional LSA candidates, then 13 features: "semantic similarity, lexical similarity, BM25 score, legal issue similarity, **Act similarity**, **Section similarity**, factual similarity, procedural similarity, passage similarity, title similarity", plus three chunk-level measures. These feed a "supervised Logistic Regression with feature standardization, followed by probability calibration". Evaluation is on AILA 2019 Task 1 (50 queries, 2,914 candidates, 195 relevance pairs): Top-1 90.00%, MRR 0.9367, NDCG@10 0.8361, P@5 0.4400, P@10 0.2820, R@10 0.8811. The baselines are not named on the record page [opened, Zenodo record] — [Zenodo](https://zenodo.org/records/23295595)
- **IHLawRecommender** (Gautham Praveen Ramalingam, Dharini Ramalingam, A. Farhan; Syed Ammal Engineering College and Government Law College, Madurai; received Jan 2026, accepted Mar 2026; JCHCI 11(2):05–09) uses BiLSTM semantic vectors, an "IPC-specific keyword map" that scores relevance, legal-aware filters separating sexual from non-sexual violent crimes, and a "weighted payoff function" over similarity, keyword relevance and severity. Its evaluation is only qualitative, on a "curated IPC dataset" [opened, publisher page] — [publisher page](https://www.americaspg.com/journal/25/article/4389); [DOI 10.54216/JCHCI.110202](https://doi.org/10.54216/JCHCI.110202)
- **GLIER**: learned fusion 76.58 MAP vs rule-based fusion 61.38 on LeCaRDv2 [prior notes] — [arXiv 2604.23779](https://arxiv.org/abs/2604.23779)
- **Hier-SPCNet / "You Need Both Network and Text"** (SIGIR 2020; IP&M 2022): statute-network plus text similarity beats the best text-only method by 11.8% and the best network-only method by 20.6% against Indian expert similarity [prior notes] — [arXiv 2209.12474](https://arxiv.org/abs/2209.12474)
- **LeCaRDv2 Inverse Provision Frequency**, **KELLER** and **Fink et al. statute-enhanced BM25 (COLIEE 2022)** [prior notes] — [LeCaRDv2](https://arxiv.org/abs/2310.17609); [KELLER](https://arxiv.org/abs/2406.19760); [Fink et al.](https://arxiv.org/abs/2304.08188)
- **Act-qualified identifiers**: ILSIC requires Section–Act pairs and act-name agreement for a match; OpenNyAI NER attaches a statute to every provision; IL-PCSR's 936-statute pool spans 92 acts [prior notes] — [ILSIC](https://arxiv.org/abs/2602.00881); see `novelty_update.md` Q4
- **Counter-evidence**: on IL-PCR "statute similarity is not discriminative" (Sha et al., Oct 2026) [prior notes] — [arXiv 2610.07437](https://arxiv.org/abs/2610.07437)
- **Name-collision disambiguation**: "Section-Weighted Hybrid Approach for Legal Case Retrieval" (Arulanandam & de Silva; ICNLP 2026; arXiv 2606.03138) uses **structural** sections (facts, issues, decision, reasoning) with z-normalised BM25 and dense scores and learned section weights, on COLIEE data. Also "The EUR-Lex Retrieval Dataset: A Section-Aware and Human-Annotated Dataset for Long-Form Similar Case Retrieval" (NLLP 2026) [abstract via API; EUR-Lex record only] — [arXiv 2606.03138](https://arxiv.org/abs/2606.03138); [DOI 10.18653/2026.nllp-1.11](https://doi.org/10.18653/2026.nllp-1.11)

### Inferences
- Legal Lens pre-empts the strongest Indian version of "semantic + act + section signals in one learned ranker on AILA-era SC judgments". It is a low-tier journal paper with an implausibly high Top-5 of 100% on AILA, where the best official MAP was about 0.15. It must still be cited, because LawMate's corpus reuses AILA 2019 judgments and a reviewer may know it.
- The publishable content of Claim 4 is the **ablation** (declared-only vs neighbour-only vs both; bare-number vs act-qualified keys; the effect on the five NI-Act cheque cases), not the mechanism.

### Gaps
- Legal Lens's full text (feature definitions, whether act/section similarity comes from extracted citations, train/test split on 50 queries) was not read.
- IHLawRecommender's full text and dataset were not available.

---

## Claim 5. A learned reranker over fused candidates with nested-CV model selection on 30 graded queries (P@5 0.800 vs 0.660 for fusion)

### Takeaway
**Closest prior work:** learned feature-based rerankers on small legal query sets are common. Examples: Legal Lens (logistic regression, 13 features, AILA's 50 queries); GLIER (5-feature MLP); Team DU at COLIEE 2026 (34-feature learning-to-rank, F1 0.31); ABAI at COLIEE 2026 (LightGBM meta-learner, cross-validated F1 0.311 vs official 0.177). Nested CV is textbook (Cawley & Talbot 2010). **Pre-empted? Yes.** **Rating: Not novel.** It is good methodological practice, and the P@5 gain is a result, not a contribution. ABAI's CV-vs-official gap is the citation a reviewer will use to question a 30-query CV estimate.

### Cited Findings
- **Team DU, COLIEE 2026** (Alshehri, Bencomo, Atapour-Abarghouei; arXiv 2607.11400, 13 Jul 2026): "For Task 1 (legal case retrieval), a learning-to-rank system combining lexical and semantic retrieval with structural, citation authority, and temporal features (34 in total) achieves F1 = 0.31…" [abstract via API] — [arXiv 2607.11400](https://arxiv.org/abs/2607.11400)
- **ABAI, COLIEE 2026**: a LightGBM meta-learner over BM25 and RRF features reports cross-validated F1 0.311 but official F1 0.177 [prior notes; snippet only there] — [arXiv 2609.26237](https://arxiv.org/pdf/2609.26237)
- **Legal Lens**: logistic regression with standardisation and probability calibration, trained and evaluated on AILA 2019's 50 queries (split not stated on the record page) [opened, Zenodo record] — [Zenodo](https://zenodo.org/records/23295595)
- **GLIER**: 5-feature MLP; "robust with 10% of the training data" [prior notes] — [arXiv 2604.23779](https://arxiv.org/abs/2604.23779)
- **Cawley & Talbot (JMLR 2010)**: selection bias from tuning on the same CV can be "of comparable magnitude to differences in performance" between learners; nested CV is the fix [prior notes] — [JMLR](https://www.jmlr.org/papers/v11/cawley10a.html)
- A Crossref search for "learning to rank nested cross-validation small number of queries legal case retrieval" (from 2025) returned only non-IR nested-CV studies plus "LegalNexus: Hierarchy-Aware Legal Case Retrieval Using Hyperbolic Graph Learning and Multi-Agent Refinement" (SSRN 2026, unrelated method) [record only] — [Crossref query](https://api.crossref.org/works?query.bibliographic=learning+to+rank+nested+cross-validation+small+number+of+queries+legal+case+retrieval&filter=from-pub-date:2025-01-01&rows=15)

### Inferences
- Nested CV on 30 queries is a *strength* for honesty, not a novelty. Present it in Methods, not Contributions.
- The ABAI gap (0.311 CV vs 0.177 official) is direct legal-IR evidence that small-sample CV over-estimates. LawMate's 0.800 should carry a bootstrap CI and a statement of every design choice made outside the inner loop (see `evaluation_practice.md` Q5).

### Gaps
- No IR or legal-IR paper was found that studies nested CV for rerankers on fewer than about 50 queries. This matches the earlier finding.

---

## Claim 6. Robustness evaluation with about half the query FIR's specific sections hidden, including FIRs with deliberately wrong sections

### Takeaway
**Closest prior work:** several benchmarks remove or mask statutes in queries **by design**: AILA 2019 removed statute mentions; IL-TUR masked statute mentions in ILSI; IL-PCR/COLIEE mask citations; ECtHR-PCR uses facts-only queries. The June 2026 charge audit measures a **predicted-charge** cascade, which is the nearest test of noisy labels. **None perturbs the query's own statute set (partial hiding, wrong sections) and measures how a statute-aware ranker degrades.** IL-PCSR reports no such ablation. VeriFIR (IEEE, Dec 2025) states the problem ("FIRs are often drafted with incorrect or missing legal sections") but solves it by section recommendation, not retrieval robustness. **Pre-empted? No.** **Rating: Novel in combination.** Masking statutes is known, but partial and adversarial perturbation of FIR sections as a robustness protocol for statute-aware retrieval was not found.

### Cited Findings
- **AILA 2019 Task 1**: query facts were extracted by hand and anonymised, and "dates and statute mentions were removed" [prior notes] — [AILA 2019 overview](https://ceur-ws.org/Vol-2517/T1-1.pdf)
- **IL-TUR** re-anonymised and **masked statute mentions** in the ILSI facts [prior notes] — [IL-TUR, ACL 2024](https://aclanthology.org/2024.acl-long.618.pdf)
- **ECtHR-PCR** uses facts-only queries and argues that full-document queries with only references masked are unrealistic [prior notes] — [arXiv 2404.00596](https://arxiv.org/abs/2404.00596)
- **Charge audit**: the predicted-charge cascade recovers 76.6% / 6.6% / −25.5% of the gap (LeCaRDv2 / v1 / CAIL2022). Noisy predicted labels can **hurt** [prior notes] — [arXiv 2606.12993](https://arxiv.org/abs/2606.12993)
- **IL-PCSR** reports no hidden- or noisy-statute ablation in the portion read [prior notes] — [arXiv HTML](https://arxiv.org/html/2511.00268v1)
- **VeriFIR** (Bailke, Deshpande, Gadekar, Gaikwad, Gejage, Ghavate et al.; IEEE IC2NC, 1 Dec 2025): "FIRs are often drafted with incorrect or missing legal sections … This challenge is further amplified by the recent introduction of the Bharatiya Nyaya Sanhita" [abstract via API] — [DOI 10.1109/ic2nc67409.2025.11376263](https://doi.org/10.1109/ic2nc67409.2025.11376263); [Semantic Scholar](https://www.semanticscholar.org/paper/08ce630f9320d31bf545b9a8fe00bea69b0994d5)
- "Uncertainty-aware evidential learning for legal case retrieval with noisy correspondence" (*Information Sciences*, 2025) concerns noisy **training-pair** labels, not perturbed query statutes [record only, by title] — [DOI 10.1016/j.ins.2025.121915](https://doi.org/10.1016/j.ins.2025.121915)
- The arXiv API for `all:"legal" AND all:"retrieval" AND (all:"masked statute" OR all:"statute masking" OR all:"without statutes" OR all:"statute mentions removed")` returned **zero** results. `all:"case retrieval" AND (law article OR statute OR charge) AND (robust OR noisy OR missing)` returned only GLIER, KELLER, NOWJ@COLIEE 2025, network+text and a COLIEE 2026 system paper, none with a query-statute perturbation study [opened, API] — [arXiv API](https://export.arxiv.org/api/query?search_query=all:%22case+retrieval%22+AND+(all:%22law+article%22+OR+all:statute+OR+all:charge)+AND+(all:robust+OR+all:noisy+OR+all:missing))

### Inferences
- The defensible wording: "Prior benchmarks remove statutes from queries entirely (AILA, IL-TUR). Prior statute-aware rankers either use gold or predicted labels without perturbation (IL-PCSR, GLIER) or show that predicted labels can hurt (charge audit). We test the realistic police case in between: **some sections missing, some wrong**." This sits squarely in the gap VeriFIR describes.
- Because AILA queries have **all** statutes removed, running LawMate on official AILA queries would be the "100% hidden" end of the same robustness curve. That would turn a home-made test into a comparison against a published benchmark.

### Gaps
- No search was run for robustness work in LJP (law-article prediction) with perturbed inputs in Chinese venues. The arXiv hits (e.g., arXiv 2408.09422, confusing-charge LJP) were not opened.

---

## Claim 7. A synthetic benchmark where an LLM generates both queries (Kannada FIRs) and documents (case summaries), with relevance fixed by construction and weighted by real offence-type frequency

### Takeaway
**Closest prior work:** fully synthetic IR test collections are a 2025–2026 trend. **SPECTRA** (arXiv 2605.31575, May 2026) generates synthetic corpora and queries with **deterministic relevance oracles** and controlled distractors. **A taxonomy-driven synthetic HR benchmark** (arXiv 2611.09178, 6 Nov 2026) has an **LLM generate both queries (project briefs) and documents (profiles)**, multilingual and grounded in a taxonomy built from 660K real profiles, but it assigns graded relevance with an LLM judge, not by construction. Rahmani et al. (SIGIR 2024; CIKM 2025) synthesise queries and/or labels over a real corpus. **In the legal domain no fully synthetic query-and-document collection was found.** The closest is a Saudi benchmark of 200 synthetic case narratives retrieved against **real** statutes, with labels fixed "by construction in the source corpus". **Pre-empted? The general method, yes. The legal or FIR instance, no.** **Rating: Incremental.** It is a domain transfer of an established 2026 idea. Offence-frequency weighting is a design detail, and the closest analogue (HR) grounds its taxonomy in real data but does not sample to match real frequencies.

### Cited Findings
- **SPECTRA** (Eric Liang; arXiv 2605.31575, 29 May 2026): "a reproducible framework for generating synthetic text corpora and retrieval test collections through a separation of latent topical structure, surface text realization, metadata controls, query intent generation, and **deterministic relevance oracles**". It produced "graded relevance labels for 96 queries", and BM25 nDCG@10 fell "from 1.00 at 2% distractors to 0.43 at 36% distractors". It is positioned "as a diagnostic complement to Cranfield-style and TREC-style evaluation, not as a replacement for human assessment" [abstract via API] — [arXiv 2605.31575](https://arxiv.org/abs/2605.31575)
- **Taxonomy-driven synthetic HR dataset** (Jouanneau, Hoffmann, Jouffroy, Palyart; arXiv 2611.09178, 6 Nov 2026) [opened, HTML]:
  - Profiles use "constrained LLM generation (Gemini 2.5 Pro …) where taxonomic vectors serve as deterministic anchors", and briefs come from "a parallel, symmetrical pipeline".
  - Relevance comes from prompting "Gemini 3.5 Flash-Lite" for "a relevance score alongside a reasoning justification", graded −2…3. Three annotators checked 80 pairs.
  - The taxonomy is derived from "660K anonymized freelancer profiles and 124K historical project records", but the paper does not sample to match real frequencies.
  - Synthetic profiles average 2.25 paragraphs vs 3.58 real.
  - [arXiv 2611.09178](https://arxiv.org/abs/2611.09178)
- **Rahmani et al., "Towards Understanding Bias in Synthetic Data for Evaluation"** (CIKM 2025; arXiv 2506.10301): LLMs "generate synthetic queries, labels, or both". Bias "could be significant for … absolute system performance" but "may not be as significant in comparing relative system performance". The **documents remain real** [abstract via API] — [arXiv 2506.10301](https://arxiv.org/abs/2506.10301). The SIGIR 2024 paper and SynDL (WWW 2025) are covered in [prior notes] — [arXiv 2405.07767](https://arxiv.org/abs/2405.07767); [arXiv 2408.16312](https://arxiv.org/abs/2408.16312)
- **STCALIR** (Hatem, Batata, Mammasse, Azouaou; arXiv 2604.00731, 1 Apr 2026) is a **semi**-synthetic Algerian legal test collection: real corpus, automated multi-stage topic and judgment construction with open models, "99% reduction in manual annotation". Validated on Mr. TyDi with Kendall τ 0.89 and Spearman ρ 0.92 vs human-based rankings [snippet only] — [arXiv 2604.00731](https://arxiv.org/abs/2604.00731)
- **Statutory Article Retrieval from Arabic Judicial Narratives** (Shibli, Alhothali, Alharigy; arXiv 2610.38336, 28 Oct 2026; submitted to MLNLP 2026) [opened, HTML]:
  - The benchmark is "200 synthetic Saudi Arabic judicial cases", "taken unmodified from a synthetic Saudi family-court simulation corpus", "validated in the source corpus through legal-expert review".
  - Gold labels: "By construction in the source corpus, citations are extracted from Reasoning and Judgment while the query uses only Fact."
  - The 381 statute articles are real.
  - The paper does not report sampling by real case frequency, and relevance appears binary.
  - [arXiv 2610.38336](https://arxiv.org/abs/2610.38336)
- The arXiv API for `all:legal AND ("synthetic cases" OR "synthetic case") AND (retrieval OR generation) AND all:LLM` returned **zero** results, and `abs:"synthetic corpus" AND abs:retrieval AND abs:LLM AND abs:relevance` returned **zero** [opened, API] — [arXiv API](https://export.arxiv.org/api/query?search_query=all:legal+AND+(all:%22synthetic+cases%22+OR+all:%22synthetic+case%22)+AND+(all:retrieval+OR+all:generation)+AND+all:LLM)
- Simulated known-item collections (Azzopardi et al.) are the older precedent for fully simulated query–document relevance [prior notes] — see `evaluation_practice.md` Q4.

### Inferences
- The wording "the first fully synthetic test collection" is **untenable** after SPECTRA and the HR dataset. "To our knowledge, the first legal-domain diagnostic benchmark in which both queries and documents are LLM-generated with relevance fixed by construction" survives, but it is a thin novelty and should be framed as a **controlled diagnostic**, citing SPECTRA's own positioning.
- The Saudi paper is the closest *legal* analogue for "synthetic narrative queries with construction-derived labels". Cite it next to Rahmani.
- Weighting generation by real offence-type frequency is LawMate's best answer to the HR paper's documented realism gap (synthetic text shorter and less varied than real). It is a methodological plus, not a headline contribution.

### Gaps
- No legal-domain fully synthetic (query + document) benchmark was found. This rests on arXiv and Crossref absence only.
- The source corpus of the Saudi paper ("Synthetic legal data generation for Saudi family law courts using multi-role simulation") was not located or read.

---

## Claim 8. Evaluation on synthetic Kannada FIRs graded 0–3 against real judgments

### Takeaway
**Closest prior work:** the MAIT multilingual retrieval paper (Claim 2) uses **Indian-language queries against real English Indian cases with three-tier expert relevance**, but its queries were "manually curated", not LLM-synthetic, and are not FIRs. Rahmani et al. (SIGIR 2024) established synthetic queries against a real corpus with human judgments. The Saudi narratives paper uses synthetic case queries against real statutes with binary labels. Synthetic FIRs have been used before, for **classification** training (JurisAI; "Smart IPC Section Prediction"), not for retrieval evaluation. **Pre-empted? Structurally yes (synthetic queries + real corpus + graded judgments). The FIR genre and Kannada are new.** **Rating: Incremental.**

### Cited Findings
- **MAIT paper**: 100 Indian-language queries, "annotated manually and … assigned a three-tier relevance ranking … according to the opinion of experts", against English LeSICiN cases [opened] — [PDF](https://raw.githubusercontent.com/your-rajat/democrartic_legal_research_paper/main/Legal%20Research%20paper.pdf)
- **Rahmani et al. 2024**: synthetic queries with human judgments gave Kendall τ 0.8151 against real-query rankings, and scores were "consistently higher on synthetic collections" [prior notes] — [arXiv 2405.07767](https://arxiv.org/abs/2405.07767)
- **Saudi synthetic judicial narratives vs real statutes**, with construction-derived binary labels (details under Claim 7) [opened] — [arXiv 2610.38336](https://arxiv.org/abs/2610.38336)
- **"Smart IPC Section Prediction Using Machine Learning"** (Kuppachi; IJRASET, 31 May 2025): DistilBERT/TinyBERT "trained on a diverse dataset consisting of real and **synthesized case summaries**" for IPC classification, with no retrieval [abstract via Crossref] — [DOI 10.22214/ijraset.2025.70627](https://doi.org/10.22214/ijraset.2025.70627)
- **JurisAI** (Springer, ~Sept 2026): synthetic FIRs for augmentation of FIR→IPC classification, RF accuracy 87.25 [prior notes; snippet only there] — [Springer](https://link.springer.com/chapter/10.1007/978-3-032-19672-9_6)
- **"An NLP Framework for Automated Legal Complaint & FIR Generation"** (IEEE ICDSBS, May 2026) generates FIRs; it is not an evaluation resource [record only] — [DOI 10.1109/icdsbs69077.2026.11634990](https://doi.org/10.1109/icdsbs69077.2026.11634990)
- **"Domain-Partitioned Hybrid RAG for Legal Reasoning … for India"** (Goel et al.; arXiv 2602.23371) evaluates on a "40 question synthetic legal question answer benchmark" with an LLM-as-judge (70% vs 37.5% pass rate). It is QA, not graded retrieval [abstract via API] — [arXiv 2602.23371](https://arxiv.org/abs/2602.23371)
- Crossref searches for "synthetic FIR dataset generated large language model" and "synthetic first information reports generated LLM Indian police dataset" (from 2025) returned **no FIR-related** synthetic dataset [record only] — [Crossref query](https://api.crossref.org/works?query.bibliographic=synthetic+FIR+dataset+generated+large+language+model&filter=from-pub-date:2025-01-01&rows=15)
- The GitHub repo "cipher" describes a crime-intelligence assistant "over **synthetic CCTNS-aligned records**", which is synthetic police data for QA, not retrieval evaluation [repo description only] — [GitHub trickymind1324/cipher](https://github.com/trickymind1324/cipher)

### Inferences
- "Synthetic Kannada FIRs graded 0–3 against real judgments" is new in its **instance** (genre, language, jurisdiction), but the **design** (synthetic or curated queries, real corpus, graded human judgments) has precedent, including an Indian multilingual one (MAIT). The paper should describe the collection, not claim the evaluation design as a contribution.
- Who graded matters. MAIT says "experts" without detail. LawMate's grading provenance (LLM grading plus expert review, per the project's own notes) should be stated exactly. The earlier notes flag this.

### Gaps
- No Kannada synthetic legal dataset of any kind was found in academic sources.

---

## Q9. Are there 2025–2026 papers (including IEEE/Springer student papers, theses or arXiv preprints) on FIR-based section prediction plus case retrieval in Indian languages?

### Takeaway
**None found that does both and evaluates both.** The 2025–2026 Indian student and low-tier literature splits into three groups: (a) **multilingual FIR/complaint → section** recommenders with no case retrieval (VeriFIR); (b) **multilingual legal chatbots** that retrieve judgments or statutes for free-text questions but do not use FIRs as queries (Neethi AI, IJLTEMAS EN/HI/TA, Insaafai); (c) **FIR + "past cases"** pipelines with no language support stated and no evaluation (JurisMate, IntelliVision). Kannada appears only in hackathon repositories (KSP Datathon 2026) that answer analytics questions over FIR databases, not judgment retrieval.

### Cited Findings
- **VeriFIR** (IEEE IC2NC, Dec 2025; Pune-area authors): "supports multilingual inputs, applies translation and NLP techniques", embeds with "fine-tuned … MiniLM and LegalBERT", and compares "against vectorized BNS section representations using cosine similarity, returning a ranked list". There is no precedent retrieval, and the results are described only qualitatively [abstract via API] — [DOI](https://doi.org/10.1109/ic2nc67409.2025.11376263)
- **Neethi AI** (IEEE ICIICE, Apr 2026): 12-language voice, BNS statutes plus 37,965 SC judgment chunks, police role, FIR drafting. No FIR→judgment evaluation [abstract via API] — [DOI](https://doi.org/10.1109/ICIICE69672.2026.11565303)
- **AI-Powered System for Smart Case Prediction and IPC Guidance** (IEEE ICSCSS, Aug 2025): handwritten descriptions → IPC sections via OCR + LLM. No language beyond English is stated and no retrieval [abstract via API] — [DOI](https://doi.org/10.1109/icscss64956.2025.11501095)
- **Smart IPC Section Prediction** (IJRASET, May 2025), **Insaafai** (IJARSCT, Sept 2026), **Legal Ease** (JMDET, Dec 2025; content unknown) — [IJRASET DOI](https://doi.org/10.22214/ijraset.2025.70627); [Insaafai DOI](https://doi.org/10.48175/ijarsct-38266); [Legal Ease DOI](https://doi.org/10.64992/jmdet.vol.19.issue.1.10)
- **Tulu legal complaints** (arXiv Aug 2026): complaint classification in Tulu with a Kannada legal corpus for RAG. This is the only arXiv paper that pairs an Indian-language complaint with Kannada legal text [abstract via API] — [arXiv 2608.28645](https://arxiv.org/abs/2608.28645)
- **GitHub (not peer-reviewed)** [repo descriptions only, GitHub API search 18 Nov 2026]:
  - Kannada/English conversational analytics over Karnataka FIR databases from KSP Datathon 2026, e.g. "Asks in English or Kannada over 500k FIRs, shows the SQL" — [ksp-crime-intelligence-v2](https://github.com/bhusareprem/ksp-crime-intelligence-v2); "59,985 siloed FIRs joined into one explainable link graph" — [Kadi](https://github.com/adarshcod30/Kadi)
  - Hindi/Hinglish voice FIR filing — [nyay-ai](https://github.com/dhanashree23112003/nyay-ai)
  - A Kannada/English/Hindi legal consultation bot — [Legal_Listen](https://github.com/yashaswinishubha2005-coder/Legal_Listen)
  - None retrieves judgments for an FIR with evaluation.
- Earlier-verified items unchanged: I4C Hinglish cybercrime complaints (category, not statute) and JurisAI (English) [prior notes] — [arXiv 2412.16614](https://arxiv.org/abs/2412.16614); [JurisAI](https://link.springer.com/chapter/10.1007/978-3-032-19672-9_6)

### Inferences
- The two halves of LawMate's pipeline (FIR → sections; Indic query → English cases) each now have 2025–2026 student-paper counterparts (VeriFIR; MAIT). The **combination**, with sections from neighbouring FIRs used to rank judgments plus an evaluation, still has none. The related-work section should cite VeriFIR and MAIT explicitly as the nearest Indian student-tier work, because they are the papers most likely to be found by reviewers searching IEEE Xplore.

### Gaps
- IEEE Xplore and Springer were not searched directly, and Crossref lacks most IEEE abstracts. Theses (Shodhganga, institutional repositories) were not searched.

---

## Q10. Are there papers on BNS section recommendation from FIRs that also retrieve precedents?

### Takeaway
**No academic paper found that does both with evaluation.** VeriFIR recommends BNS sections from complaints but retrieves no precedents. Neethi AI indexes BNS and SC judgments and serves police users, but neither recommends sections from an FIR nor evaluates FIR-to-precedent retrieval in its abstract. Temporal Legal-RAG cross-references IPC↔BNS and does no case retrieval. The deployed NARIT AI (Gujarat, NDPS) is the only FIR-in, judgment-grounded system found, and it is out of scope here (see `novelty_update.md`).

### Cited Findings
- **VeriFIR**: BNS section ranking from complaints (details above) [abstract via API] — [DOI](https://doi.org/10.1109/ic2nc67409.2025.11376263)
- **Neethi AI**: BNS/BNSS/BSA plus SC judgments, police role, FIR drafting [abstract via API] — [DOI](https://doi.org/10.1109/ICIICE69672.2026.11565303)
- **Temporal Legal-RAG** (Unnati, Ranjan, Raj, Jindal; IEEE CLICK, Jul 2026): a LangGraph self-correcting RAG that cross-references IPC 1860 and BNS 2023. It was "tested in 511 sections", finding "84.2% of the laws had not changed significantly, while 15.8% … had undergone substantial modifications". It does no FIRs and no case retrieval [abstract via API] — [DOI 10.1109/click68749.2026.11741776](https://doi.org/10.1109/click68749.2026.11741776); [Semantic Scholar](https://www.semanticscholar.org/paper/9bb15ce08e5e5abcbbe28ee4f0677010412ff740)
- GitHub prototypes combining FIR + BNS + grounding [repo descriptions only]:
  - JURIESMIND: "AI-assisted legal document review for Indian case/FIR PDFs, with BNS section matching and source-grounded answers" — [GitHub](https://github.com/Its-PrashantTechie/JURIESMIND)
  - "Intelligent-FIR-Section-Recommendation-System-using-RAG": RAG over BNS, BNSS, police manuals and legal documents — [GitHub](https://github.com/Utsavgarg771/Intelligent-FIR-Section-Recommendation-System-using-RAG)
  - crimegpt-datathon: "FIR drafting, BNS 2023 legal section mapping, and case intelligence reporting" — [GitHub](https://github.com/brundhasria/crimegpt-datathon)
- arXiv metadata search `all:"Bharatiya Nyaya Sanhita" OR (all:BNS AND all:legal)` again found only arXiv 2505.22003 (lightweight Indian legal LLM adaptation) as relevant [opened, API] — [arXiv 2505.22003](https://arxiv.org/abs/2505.22003)

### Inferences
- LawMate's BNS→IPC normalisation plus precedent retrieval has no academic counterpart that **evaluates** the combination. VeriFIR (BNS section recommendation) and Temporal Legal-RAG (IPC↔BNS mapping) should be cited as the nearest pieces.

### Gaps
- Full texts of VeriFIR and Neethi AI were not available, so whether either includes an unreported precedent-retrieval module is unknown.

---

## Q11. Summary: closest prior work per claim, pre-emption and rating; search log

### Takeaway
Two claims move compared with the 16 Nov assessment. **Claim 2** (Indic query → English judgments) is now **pre-empted in its generic form** by the MAIT multilingual retrieval paper, so narrow it to Kannada and FIRs. **Claim 7** (fully synthetic benchmark) is pre-empted as a **general method** by SPECTRA and the taxonomy-driven HR dataset (2026). Claims 1, 3 and 6 remain the defensible core. Claims 4 and 5 are not novel.

### Cited Findings

| # | Claim | Single closest prior work | Pre-empts? | Rating | One-line justification |
|---|---|---|---|---|---|
| 1 | FIR as query for judgment retrieval | Neethi AI, IEEE ICIICE 2026 ([DOI](https://doi.org/10.1109/ICIICE69672.2026.11565303)); JurisMate, IJEMR 2026 ([link](https://ijemr.vandanapublications.com/index.php/j/article/view/1854)) | No (idea yes, evaluated task no) | **Novel** (as an evaluated ranked-retrieval task; hedge) | Prototypes link FIRs to cases or police users to judgments, but none uses FIRs as queries with a retrieval evaluation. |
| 2 | Kannada/Indic query → English judgments | Bangwal et al., "Democratizing Legal Information in India through Multilingual Semantic Retrieval" (MAIT; [PDF](https://raw.githubusercontent.com/your-rajat/democrartic_legal_research_paper/main/Legal%20Research%20paper.pdf)) | Yes for the generic claim; no for Kannada + FIR | **Incremental** (generic) / **Novel in combination** (Kannada FIRs → judgments) | 100 Indian-language queries vs English LeSICiN cases with 3-tier expert relevance already exist; Kannada and police documents do not. |
| 3 | Neighbour-voted sections from a separate FIR corpus as a ranking signal across languages | IL-PCSR, EMNLP 2025 ([arXiv](https://arxiv.org/abs/2511.00268)) | Partially (statute feedback within one corpus) | **Novel in combination** | kNN label voting (MeSH, CLEF-IP IPC) and statute feedback (IL-PCSR) exist; feedback from a different-genre, same-language corpus pivoting to another language does not. |
| 4 | Semantic + weighted section coverage (α=0.6), declared at full weight, act-aware keys | GLIER, ACL 2026 ([arXiv](https://arxiv.org/abs/2604.23779)); Legal Lens 2026 ([Zenodo](https://zenodo.org/records/23295595)) | Yes | **Not novel** (Incremental at most for declared-vs-inferred weighting) | Learned and linear fusion of text plus act/section similarity is published, including on Indian SC judgments; act-qualified keys are standard (ILSIC). |
| 5 | Learned reranker + nested CV on 30 queries | Team DU COLIEE 2026 LTR ([arXiv](https://arxiv.org/abs/2607.11400)); Legal Lens LR on 50 AILA queries | Yes | **Not novel** | Feature-based LTR on small legal sets is routine; nested CV is textbook (Cawley & Talbot 2010). |
| 6 | Robustness with about half the sections hidden and wrong-section FIRs | Charge audit predicted-charge cascade ([arXiv](https://arxiv.org/abs/2606.12993)); AILA 2019 statute removal ([CEUR](https://ceur-ws.org/Vol-2517/T1-1.pdf)) | No | **Novel in combination** | Statute masking and predicted-label tests exist; partial or wrong query-statute perturbation of a statute-aware ranker was not found. |
| 7 | LLM-generated queries and documents, relevance by construction, frequency-weighted | SPECTRA ([arXiv 2605.31575](https://arxiv.org/abs/2605.31575)); taxonomy-driven HR dataset ([arXiv 2611.09178](https://arxiv.org/abs/2611.09178)) | Yes (method); no (legal instance) | **Incremental** | Fully synthetic collections with relevance oracles appeared in 2026; the legal/FIR application and frequency weighting are domain adaptations. |
| 8 | Synthetic Kannada FIRs graded 0–3 vs real judgments | MAIT paper (Indic queries, 3-tier expert relevance, real cases); Rahmani et al. SIGIR 2024 ([arXiv](https://arxiv.org/abs/2405.07767)) | Structurally yes | **Incremental** | Synthetic or curated queries graded against a real corpus are established, including an Indian multilingual case; the FIR genre and Kannada are new. |

### Search queries run (18 Nov 2026), for repetition

**arXiv API** (`export.arxiv.org/api/query`, sorted by submission date):
1. `all:FIR AND (all:police OR all:judgment OR all:precedent OR all:"Nyaya Sanhita")`
2. `all:"police report" AND (all:retrieval OR all:"case law" OR all:precedent)`
3. `all:"legal case retrieval" AND (all:Hindi OR all:Indic OR all:Kannada OR all:Marathi OR all:Tamil OR all:Telugu OR all:Bengali OR all:Malayalam OR all:Gujarati)`
4. `all:"cross-lingual" AND all:legal AND (all:India OR all:Indian OR all:Hindi)`
5. `all:"Bharatiya Nyaya Sanhita" OR all:BNS AND all:legal`
6. `all:"synthetic" AND all:"legal" AND all:retrieval AND all:benchmark AND (all:generated OR all:LLM)`
7. `all:"case retrieval" AND (all:"law article" OR all:statute OR all:charge) AND (all:robust OR all:noisy OR all:missing)`
8. `all:"legal" AND all:"retrieval" AND (all:"nearest neighbor" OR all:kNN) AND (all:statute OR all:charge OR all:"law article")` (0 hits)
9. `all:"synthetic" AND (all:"test collection" OR all:benchmark) AND all:"documents" AND all:"queries" AND (all:"fully synthetic" OR all:"by construction" OR all:"generated corpus")`
10. `abs:"synthetic corpus" AND abs:retrieval AND abs:LLM AND abs:relevance` (0 hits)
11. `all:legal AND (all:"synthetic cases" OR all:"synthetic case") AND (all:retrieval OR all:generation) AND all:LLM` (0 hits)
12. `all:"legal" AND all:"retrieval" AND (all:"masked statute" OR all:"statute masking" OR all:"without statutes" OR all:"statute mentions removed")` (0 hits)
13. `all:"legal judgment prediction" AND (all:robustness OR all:perturbation) AND (all:statute OR all:"law article" OR all:charge)`
14. `all:"cross-lingual" AND all:"legal" AND all:retrieval`
15. `all:"legal case retrieval" AND (all:synthetic OR all:generated) AND all:LLM AND (all:queries OR all:benchmark)`
16. `all:"case retrieval" AND all:"charge" AND (all:predicted OR all:prediction) AND all:"similar cases"` (0 hits)
17. `all:"relevance feedback" AND all:legal AND (all:statute OR all:"law article" OR all:charge)`
18. `all:Indian AND all:legal AND all:retrieval AND (all:multilingual OR all:Hindi OR all:vernacular)`

**Semantic Scholar API** (`/graph/v1/paper/search`, years 2023–2026): "FIR judgment retrieval India police" (ran; no relevant hit beyond Neethi AI). These returned **HTTP 429** and remain unrun: "police report case law retrieval", "FIR section prediction IPC BNS", "first information report precedent retrieval". DOI lookups for abstracts succeeded for VeriFIR, Smart Case Prediction & IPC Guidance, LexCopilot, Neethi AI and Temporal Legal-RAG.

**OpenAlex** (`/works?search=`, from 2024): `"first information report" retrieval judgments`; `FIR IPC section prediction similar cases retrieval`; `Bharatiya Nyaya Sanhita section prediction FIR`; `Kannada legal retrieval`. **All returned HTTP 429** and remain unrun.

**Crossref** (`query.bibliographic`, from 2025-01-01 unless noted):
- FIR section prediction similar case retrieval Bharatiya Nyaya Sanhita
- police complaint legal section recommendation precedent retrieval India
- multilingual FIR analysis Hindi Marathi legal sections
- VeriFIR legal complaint analysis BNS section recommendation
- FIR analysis BNS section prediction similar case retrieval large language model
- IPC section prediction FIR transformer case law recommendation
- Kannada legal text classification FIR police
- Hindi FIR section classification police complaint
- Tamil legal document retrieval
- Telugu legal judgment retrieval
- cross-lingual legal case retrieval Indian languages English judgments
- statute prediction nearest neighbour similar cases case retrieval ranking
- legal case retrieval robustness noisy statutes missing charges
- synthetic legal case retrieval benchmark LLM generated queries and documents
- synthetic FIR dataset generated large language model
- learning to rank nested cross-validation small number of queries legal case retrieval
- synthetic first information reports generated LLM Indian police dataset
- Kannada legal documents dataset natural language processing court
- Forum for Information Retrieval Evaluation 2025 legal (from 2025-06-01; container scan of FIRE 2025 ACM proceedings)

**ACL Anthology volume scans:** `2025.justnlp-main` (scanned; 19 legal titles, none FIR or cross-lingual retrieval). `2025.icon-main` and `events/icon-2025` returned **404** (not scanned).

**GitHub repository search API** (sorted by last update): "FIR section prediction"; "FIR IPC section"; "FIR BNS section"; "FIR precedent"; "FIR similar cases judgments" (0); "Kannada legal"; "Kannada FIR"; "legal case retrieval India"; "cross-lingual legal retrieval Indian".

**Web search engine:**
- VeriFIR legal complaint analysis BNS section recommendation IC2NC 2025
- IHLawRecommender deep semantic modelling IPC case recommendation legal domain constraints
- Insaafai retrieval-assisted multilingual legal information prototype Indian criminal law
- FIR BNS section prediction similar case judgments retrieval multilingual Hindi Marathi Kannada 2026 paper
- kNN neighbors MeSH term recommendation voting similar articles query expansion retrieval
- CLEF-IP prior art search IPC classification codes of retrieved patents reranking filter
- STCALIR semi-synthetic test collection Algerian legal information retrieval LLM generated
- FIR police complaint relevant precedents case law retrieval system IEEE conference 2025 2026 India BNS sections similar judgments
- legal case retrieval law articles of top-ranked similar cases pseudo relevance feedback statute expansion rerank
- detect incorrect or missing sections in FIR machine learning wrong IPC sections police robustness
- Kannada FIR dataset NLP OR "Kannada" legal case retrieval OR "Kannada" police complaints classification 2025 2026
- "cross-lingual" legal case search 22 Indian languages semantic retrieval framework multilingual legal NLP paper
- "Democratizing Legal Information in India through Multilingual Semantic Retrieval"

**Recommended manual repeats (not possible from this environment):**
- Google Scholar, 2025–2026: `"first information report" retrieval judgments`; `FIR "case law" retrieval India`; `Kannada legal retrieval`; `"BNS" section recommendation FIR precedents`; `"Democratizing Legal Information in India"` (to find the MAIT paper's venue)
- IEEE Xplore: `("FIR" OR "first information report") AND (precedent OR judgment OR "case law")`; `"BNS" AND (section prediction OR recommendation)`
- SpringerLink: `FIR IPC section prediction`; `Indian legal cross-lingual retrieval`

### Inferences
- **Suggested contribution wording (as of 18 Nov 2026):** "To our knowledge, this is the first evaluated study of retrieving court judgments with police FIRs as queries, and the first with Kannada-language queries. Our ranking function is not new (cf. GLIER; Legal Lens; IL-PCSR). What is new is where the statute evidence comes from: a separate, same-language corpus of FIRs whose sections are voted by nearest neighbours, so that language-independent section identifiers bridge Kannada FIRs to English judgments. We also test robustness when the FIR's own sections are partly missing or wrong." Avoid: "first cross-lingual Indian legal retrieval", "first fully synthetic benchmark", "novel hybrid/section-weighted ranking", "novel act-aware matching".
- New related-work citations this pass adds: MAIT multilingual retrieval (GitHub PDF); English–Marathi legal anchoring (IJETT 2026); VeriFIR (IEEE 2025); Neethi AI (IEEE 2026); Legal Lens (IJSRSET 2026); IHLawRecommender (JCHCI 2026); SPECTRA (arXiv 2026); taxonomy-driven synthetic HR (arXiv 2026); Saudi synthetic narratives (arXiv 2026); STCALIR (arXiv 2026); Team DU COLIEE 2026; Temporal Legal-RAG (IEEE 2026); and the MeSH-kNN and CLEF-IP IPC analogues.

### Gaps
- Every "not found" verdict rests on arXiv metadata, Crossref titles, partial Semantic Scholar access, GitHub and web-engine searches. Google Scholar, IEEE Xplore and SpringerLink full-text searches, which are where Indian undergraduate IEEE/Springer papers are most findable, were not run, and OpenAlex was fully rate-limited.
- FIRE 2026 (17–20 Dec 2026) and JURIX 2026 (8–10 Dec 2026) proceedings are not yet public and should be re-checked before camera-ready.
- [snippet only] items (STCALIR details, MeSH/MTI kNN mechanics, CLEF-IP IPC filtering papers, Polish PRF numbers) should be opened before being cited in the paper.
