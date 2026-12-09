# Prior-art audit of patents and deployed police/legal-tech products overlapping with LawMate (as of 18 November 2026)

Scope note. These notes build on two earlier passes: `LawMate novelty and publication readiness/systems_patents_llm.md` (17 Oct 2026) and `LawMate publishability with 4210 results/novelty_update.md` (16 Nov 2026). Items already well documented there (KSP.AI 2024, DeepEye, AI-CopWriter, NARIT AI, Pune Baner pilot, Punjagutta, CN107818138B, CN109783640A, US11734321B2 (TCS), SUVAS, Kerala Adalat AI mandate, SCC Online AI Pro, MahaCrimeOS) are only cross-referenced here. This pass adds new or re-checked items. Academic papers are out of scope.

LawMate claim codes used in the "overlaps" column:
- **C1**: Kannada FIR in, similar past FIRs retrieved.
- **C2**: weighted IPC/BNS section inference by voting over neighbour FIRs.
- **C3**: precedent (judgment) retrieval that fuses semantic similarity with section matching, plus a learned reranker.
- **C4**: cross-lingual retrieval, from a Kannada query to English Indian judgments.
- **C5**: drafting with a local 8B model in a facts-preserving mode (user-reviewed facts kept verbatim; grounds and relief left to the advocate).
- **C6**: FIR/complaint to statute suggestion in general, by any method.

Verification tags:
- **[opened]**: the page or PDF itself was read in this session.
- **[snippet only]**: seen only in a search-engine summary.
- **(marketing)**: a vendor or department claim with no published evaluation.

Tool limits:
- The Google Patents structured-query endpoint was blocked by the permission system. Patents were found by web search plus opening individual Google Patents pages, and one Indian Patent Office Journal issue was downloaded and searched in full text.
- InPASS, CNIPA and WIPO PATENTSCOPE were **not** queried directly.
- Two web searches, on Andhra Pradesh police AI and on Kerala/Punjab/Delhi police AI section tools, were denied by the permission system and were not retried.

## 1. Patents: FIR/complaint to section recommendation, statute-aware similar-case retrieval, cross-lingual legal retrieval, drafting from case facts

### Takeaway
The mechanism behind C2 has been patented since 2015, earlier than the CN107818138B cited before. Gridsum's family (CN106815263B / WO2017092622A1 / US20180246955A1, priority 1 Dec 2015) retrieves judgments similar to a case description and ranks legal provisions by summing the similarity weights of the retrieved judgments that apply them. Chinese patents also cover C3, fusing statute/charge similarity with text similarity for case recommendation. One of them, CN117149999B (granted Jan 2024), is co-owned by the Chinese courts' own IT service centre. In India there is now a published 2025 application on C6: Manipal University Jaipur's 202511038341 A recommends IPC sections from OCR'd police complaints using Sentence-BERT and keyword tiers, with English and Hindi input. Its abstract says nothing about similar-complaint voting, precedent retrieval or Kannada. For C5, US12307210B2 (Briefpoint, 2025) claims LLM drafting that inserts case-specific facts from case content, including police reports, into template fields. No patent on Indic-to-English legal case retrieval (C4) was found.

### Cited Findings

**Indian applications (2022–2026)**
- **IN 202511038341 A**, "Automated System and Method for Recommending Indian Penal Code (IPC) Sections from Digitized Police Complaints Using OCR and Contextual Text Similarity Analysis".
  - Applicant: Manipal University Jaipur. Inventors: Dr. Hemlata Parmar (Assistant Professor, Dept. of AI & ML) and Sarthak Khandekar (Dept. of AI & ML address).
  - Filed 22 Apr 2025; published 16 May 2025 in Patent Office Journal No. 20/2025, p. 45552. Classes G06F40/30, G06Q50/26, G06V30/10, G06F16/33, H04M3/22. 14 pages, 5 claims.
  - The abstract describes four parts: an "OCR module extracting text from handwritten/scanned complaint images"; an NLP pipeline; a "Text similarity engine using Sentence-BERT embeddings and cosine similarity"; and a "Levelled searching algorithm prioritizing IPC sections by keyword tiers (L1: critical terms, L2: contextual terms)".
  - The abstract also says the system "currently supports multilingual inputs, including English and Hindi, and is designed with a future prospect to extend capabilities to all major languages spoken in India".
  - It does not say what the complaint text is compared against (section descriptions or past complaints). It mentions no precedent retrieval or drafting. No evaluation is given beyond "accurately maps". It is an application only, not granted.
  - Overlaps **C6** (and the OCR-input part of C1). [opened, full journal text extracted] — [Patent Office Journal 20/2025 (NSL Legal mirror)](https://client2021.nsllegal.com/Public/JPatent/PJ_16May2025.pdf)
- **IN 202511038885 A**, "Natural Language Processing-Based Device for Smart Legal and Compliance Assistance".
  - Inventor Pankaj Sharma, CSE, Chandigarh University, Mohali. Filed 23 Apr 2025; published 16 May 2025 (same journal issue).
  - It is a generic virtual legal assistant with an "automated document generation module", a "legal knowledge database" and "access to relevant legal resources including statutes, regulations, and case law".
  - Its link to LawMate is weak: generic drafting and research (C5, loosely). No FIR, no section inference, no fact-preservation mechanism. [opened] — [same journal](https://client2021.nsllegal.com/Public/JPatent/PJ_16May2025.pdf)
- A search summary mentions an Indian application filed 6 Nov 2024 for "predicting applicable sections of the Indian Penal Code based on textual descriptions of crime incidents" with word embeddings. The application number and source page could not be identified, so treat it as an unverified lead. [snippet only]
- Previously recorded: IN 202241015306 (SNIST, 2022, "System for Digital Criminal Investigation Based on AI & ML"; claims unseen) — [SNIST PDF](https://drive.sreenidhi.edu.in/snist/snist-patents/System%20For%20Digital%20Criminal%20Investigation%20Based%20On%20Artificialintelligence%20&%20Machine%20Learning.pdf).
- An IP India listing reportedly includes works titled along the lines of a "pre-screening FIR AI framework". These are **copyright (literary work) registrations, not patents**. [snippet only] — [IP India listing PDF](https://ipindia.gov.in/storage/uploads/docs-operator/738629c3-0501-4b20-9e2f-9f0ad9543646.pdf)
- Patentability context: India examines AI inventions under the Guidelines for Examination of Computer Related Inventions, 2025 (published 29 Jul 2025). The s.3(k) exclusion for algorithms and programs "per se" still applies. [snippet only] — [Intepat](https://www.intepat.com/blog/intellectual-property-law-for-artificial-intelligence); [Lexology](https://www.lexology.com/library/detail.aspx?g=30a95237-fb9d-4969-8410-40ce8fe61a90)

**Neighbour-voting statute inference (C2): earliest family found**
- **Gridsum family: CN106815263A/B, WO2017092622A1, US20180246955A1**, "Method and device for searching legal provision".
  - Assignee: Beijing Gridsum Technology. Inventors: Xin He and Ning Du.
  - Priority CN201510869254.1, 1 Dec 2015. PCT/CN2016/107311 filed 25 Nov 2016. CN granted 12 Apr 2019. The US application, published 30 Aug 2018, is listed as **abandoned**.
  - Method:
    - The input is a free-text description of a dispute.
    - Keywords are expanded with legal synonyms.
    - Judgments are retrieved by inverted index (Lucene, Solr or Elasticsearch).
    - The legal-basis paragraph of each retrieved judgment is located and the cited provisions are extracted by pattern rules.
    - Each judgment gets a weight for its similarity to the input. **A provision's score is the sum of the weights of the retrieved judgments that apply it.**
    - Provisions are returned in descending score order.
  - The patent leaves the weighting condition open; the formula renders garbled on Google Patents.
  - Overlaps **C2** directly: weighted voting over neighbours' statutes. The neighbours are judgments, not FIRs. [opened] — [Google Patents US20180246955A1](https://patents.google.com/patent/US20180246955A1/en)
- Families citing the Gridsum family include CN109783640A (Guangzhou Hengju, similar-case recommendation), CN110851584B (Chengdu Hualv, legal-provision recommendation), CN111178072A (Beijing Mininglamp, legal-provision determination), CN113377906B (Sichuan Univ., similar legal-item search), CN110647504B (Alibaba, judicial document search) and CN116662643A (Huayuan Computing, legal recommendation). Titles only. [opened] — [Google Patents US20180246955A1](https://patents.google.com/patent/US20180246955A1/en)
- Already documented: **CN107818138B** (Enjoyor/Yinjiang; filed 28 Sep 2017; granted 19 May 2020). It sets article confidence to num(j)/s over the top 100 cosine-similar judgments, then applies a crime-type co-occurrence expansion — [Google Patents](https://patents.google.com/patent/CN107818138A/en).

**Statute- or charge-aware similar-case retrieval (C3)**
- **CN113688635A/B**, "基于语义相似度的类案推荐方法" (semantic-similarity-based similar-case recommendation).
  - Assignee: China University of Mining and Technology (Beijing). Filed 1 Sep 2021; published 23 Nov 2021; granted 30 May 2023; listed Active.
  - Judgments are split into facts, cited law articles and judgment.
  - The charge, the law-article set and penalty factors (converted to months) are extracted. Pairwise case similarity is **sim_total = sim_charge × (sim_law-articles + sim_penalty)/2**.
  - These scores label fact-description pairs for training BERT/S-BERT.
  - At query time the charge is classified, then candidates within that charge are ranked by cosine similarity, optionally after BM25 screening.
  - Overlaps **C3**: statute overlap built into case similarity. [opened] — [Google Patents CN113688635A](https://patents.google.com/patent/CN113688635A/en)
  - Cited by further similar-case patents: CN114547245A (Shandong Univ., 2022), CN116245167A (Tsinghua, 2023), CN116501839A (Southwest Univ., 2023), CN117093673A (USTC, 2023), CN119848233A (Nanjing Silicon-Based Intelligence, 2025), CN120216678A (Hangzhou Weican, "intelligent similar case recommendation", 2025). [opened, titles only]
- **CN117149999B**, "基于法律要素层次网络和文本特征的类案推荐方法及装置" (similar-case recommendation based on a legal-element hierarchical network and text features).
  - Assignees: **People's Court Information Technology Service Center** and Shandong University. Filed 1 Nov 2023; A publication 1 Dec 2023; granted 23 Jan 2024; listed Active.
  - Method:
    - Cited laws are extracted by regex into law → chapter → article → content trees, linked into a "Hierarchical Statute Citation Network".
    - The network is embedded with Metapath2Vec, and the case summary is embedded with Lawformer.
    - The two similarities are fused by average pooling (score level) or by concatenation (vector level), then candidates are ranked.
  - It was evaluated on LeCaRD (Pearson, MSE, F1); the numbers were not visible on the page.
  - Overlaps **C3**: statute structure fused with semantic similarity. A court-system owner makes this notable. [opened] — [Google Patents CN117149999B](https://patents.google.com/patent/CN117149999B/en)
- CN110928994B (Beijing Huayu Yuandian), a similar-case retrieval method. It argues that keyword-only methods ignore "evidence, facts, disputed issues, causation, applicable law articles". [snippet only] — [Google Patents](https://patents.google.com/patent/CN110928994B/zh)
- Similar documents listed alongside CN113688635A include CN110858269A (Tsinghua, criminal charge prediction, 2018) and CN113312474A (Beijing Ruikebang, deep-learning similar legal document retrieval, 2020). [opened, titles only] — [Google Patents CN113688635A](https://patents.google.com/patent/CN113688635A/en)

**Drafting from case facts (C5)**
- **US12307210B2**, "Systems and methods for generating legal document drafts".
  - Assignee: Simple Associate Inc. (dba **Briefpoint**). Inventor: Nathan Walter.
  - Priority 26 Jul 2023; filed 18 Apr 2024; pre-grant publication US20250036884A1 on 30 Jan 2025; granted 20 May 2025.
  - Parent US12045579B1; continuation US20250278579A1 pending. Cited by Briefpoint's US12430502B1 ("multiple machine agents to generate document drafts").
  - Claim 1 (paraphrase): a trained ML model, prompted with case content, generates a document template in the style of stored exemplary segments. The template has "one or more information fields", and for each field the model determines and inserts case-specific information derived from case content, producing a draft.
  - The specification:
    - names police reports, depositions and emails as case content;
    - has an interactive LLM ask follow-up questions and flag discrepancies with stored facts;
    - lets the user then request edits.
  - It does **not** describe keeping facts verbatim or reserving legal grounds for the user.
  - Overlaps **C5**: template plus case-fact insertion. [opened] — [Google Patents US12307210B2](https://patents.google.com/patent/US12307210B2/en)
  - Its cited prior art includes US20200242306A1 "Legal document generating system and method" (Liu Wei Te) and AU2001243513A1 (automated legal document generation) — [same page](https://patents.google.com/patent/US12307210B2/en)

**Cross-lingual legal retrieval (C4)**
- No patent found on Indic-language (or any non-English) query to English case-law retrieval. The nearest hits are generic:
  - US11886446B2 (cross-lingual language-model pretraining with query–document pairs in different languages);
  - US6006221 (1990s multilingual semantic-vector document retrieval).
  - Neither is legal-specific. [snippet only] — [Google Patents US11886446B2](https://patents.google.com/patent/US11886446); [USPTO US6006221](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6006221)

### Inferences
- **C2 is not patent-novel and has not been since 2015.** Gridsum's provision score sums the similarity weights of retrieved neighbours that cite each provision, which is the same functional idea as LawMate's weighted section voting. CN107818138B (2017) is a normalised-count variant. LawMate should cite Gridsum (WO2017092622A1) as the earliest patent instance found. Its distinguishing points are the neighbour type (police FIRs, not judgments), the language (Kannada), dual IPC/BNS coding, and the downstream use of the inferred sections in cross-lingual precedent ranking.
- **C3's "semantic + statute fusion" has granted Chinese patents**, including one co-owned by a court IT centre (CN117149999B). Any claim of a "novel hybrid" would fail on patent prior art alone, regardless of academic work.
- **C6 now has an Indian patent application** (202511038341 A, Manipal University Jaipur, 2025) on the same input type: OCR'd police complaints. If LawMate's authors consider filing in India, this application and the Gridsum family are the closest citable art. A LawMate filing would need to rest on the combination: neighbour-FIR voting feeding cross-lingual precedent ranking, plus verbatim-fact drafting. It would face s.3(k) objections unless a technical effect is shown.
- **C5:** template-based fact insertion is patented (Briefpoint). LawMate's verbatim-facts constraint differs from it, because Briefpoint's LLM writes the facts into the fields itself. Leaving grounds and relief to the advocate is another difference. The verbatim constraint is a design choice rather than a patentable invention unless a specific mechanism is claimed.

### Gaps
- InPASS, CNIPA and WIPO PATENTSCOPE full-text searches were not run. Only one Indian Patent Office Journal issue (16 May 2025) was searched in full. Indian engineering colleges file many low-cost AI applications, so more FIR/IPC/BNS applications from 2022–2026 very likely exist and were not surfaced. A person should run InPASS title and abstract queries for "IPC section", "BNS", "FIR", "police complaint" and "legal precedent".
- The status of 202511038341 A (examination request, FER) is unknown. The full specification and claims were not read.
- The exact Gridsum weighting formula was not verified from the PDF, because it renders garbled.
- No Thomson Reuters, LexisNexis, Harvey or Casetext patent on fact-based drafting or fact-pattern-to-case-law retrieval was found by web search. USPTO assignee searches were not run.
- No Chinese patent mentioning cross-lingual legal retrieval was searched specifically.

## 2. Indian police AI deployments: section suggestion, precedent retrieval, drafting, Kannada support, published accuracy

### Takeaway
Nothing found between Oct and Nov 2026 changes the earlier picture:
- Many police tools draft FIRs and suggest sections.
- One (Gujarat NARIT AI, NDPS only) draws on judgments for an uploaded FIR.
- None publishes accuracy.
- None is documented as voting over similar past FIRs, or as returning ranked English judgments for a Kannada FIR.

The CCTNS 2.0 "act and section prediction from FIR content" plan, flagged as unverified in October, is now confirmed by a second outlet (Nagaland Post, 1 Apr 2026) with the same wording. It remains "under development". No new primary source on KSP.AI appeared in 2026.

### Cited Findings
- **CCTNS 2.0 (MHA/NCRB)**:
  - The plan is to "integrate" "an automatic prediction tool capable of identifying offences and relevant legal sections from FIR content" using a "trained AI model". Other planned features are entity resolution and profiling, Risk Terrain Modelling, and repeat-offender risk scores.
  - The source is the MHA submission to the Standing Committee on Communications and IT (2024–25, chair Nishikant Dubey). The system is described as "under-development". No language or translation features are mentioned. [opened] — [Nagaland Post, 1 Apr 2026](https://nagalandpost.com/ai-powered-cctns-2-0-with-prediction-profiling-tools-mha/)
  - Same wording ("custom trained AI-LLM model") in ThePrint. [snippet only] — [ThePrint](https://theprint.in/india/cctns-2-0-to-be-ai-powered-crime-prediction-criminal-profiling-tools-to-be-part-of-software-mha/2893265/)
  - A YouTube video titled "CCTNS 2.0 … Is Now Live" conflicts with the official "under development" status and is not reliable — [YouTube](https://www.youtube.com/watch?v=yAaQF5rIlkI).
  - Overlaps C6 (planned).
- **Karnataka KSP.AI (2024)**:
  - The only description is still the 2024 Deccan Herald report: an in-house assistant to file FIRs in Police IT V2, "automatically identify applicable laws and sections", and "translate from Kannada and transcribe". [snippet only] — [Deccan Herald](https://www.deccanherald.com/india/karnataka/ai-to-aid-karnataka-cops-analyse-cases-2860302)
  - No 2026 KSP announcement was found. The search returned only that report and a Datathon 2026 GitHub prototype (English/Kannada FIR querying, FIR-to-section links stored in a database; not a deployment) — [GitHub](https://github.com/Indusree21/KarnatakaStatePolice_AI_Intelligence).
  - Overlaps C1 (Kannada input) and C6. No precedent retrieval is described, and no accuracy is published apart from the "99.9%" claim recorded in October (marketing).
- **Karnataka "Police Mitra"**: a ChatGPT-based citizen chatbot (cybercrime, traffic, women/child/senior queries), part of the 2024 KSP software suite alongside KSP.AI. It does no section inference — [Analytics Vidhya, Jan 2024](https://www.analyticsvidhya.com/blog/2024/01/karnataka-govt-launches-multiple-policing-ai-integrated-softwares/). No product called **"Crime Mitra"** was found; Police Mitra appears to be the nearest match.
- **Gujarat NARIT AI (10 Apr 2026)**, re-checked: an exam-prep summary says it draws on a curated library of the NDPS Act, BNS/BNSS/BSA and "thousands of Supreme Court and High Court judgments". The FIR is uploaded and a structured strengths/weaknesses report comes back. No accuracy is published. [snippet only] — [InsightsonIndia, 22 Apr 2026](https://www.insightsonindia.com/2026/04/22/narcotics-analysis-rag-based-investigation-tool-narit-ai/); [Drishti IAS](https://www.drishtiias.com/state-pcs-current-affairs/gujarat-police-launches-narit-ai-to-strengthen-ndps-investigations). Primary coverage is in the 16 Nov notes (PTI, DD News). Overlaps C3 partly: FIR in, judgment-grounded output, but generation rather than ranked retrieval.
- **Uttar Pradesh "Crime GPT"** (Staqu, Trinetra 2.0, 2024) answers written or voice queries over records of more than 900,000 criminals. It does no section suggestion or precedent retrieval, so it does not overlap — [IndiaAI](https://indiaai.gov.in/article/meet-crime-gpt-the-up-police-department-s-ai-tool-for-fighting-crime); [CXOToday press release](https://cxotoday.com/press-release/staqu-collaborates-with-up-police-to-launch-ai-powered-trinetra-2-0-featuring-new-crime-gpt-feature/)
- **Maharashtra "Crime-OS"** was reported as deployed by Maharashtra Police as early as May 2025, before the Dec 2025 MahaCrimeOS AI unveiling recorded in October. It is an investigation copilot with no documented section or precedent features — [The Hitavada, 3 May 2025](https://www.thehitavada.com/Encyc/2025/5/3/AI-joins-the-Force-For-smarter-probe-Maha-Police-deploy-Crime-OS-.html); [Microsoft feature](https://news.microsoft.com/source/asia/features/a-race-against-time-maharashtra-police-get-an-ai-copilot-to-fight-cybercrime/)
- **Prototypes and vendors (not deployments)**:
  - GitHub "AI-Based-FIR-Analysis-System": a plain-language crime description in, BNS sections out, with explanation and punishment — [GitHub](https://github.com/mryashe/AI-Based-FIR-Analysis-System).
  - JuniorLawyer blogs market dictation plus BNS suggestion for investigating officers, with no named police client (marketing) — [JuniorLawyer](https://juniorlawyer.in/blog/beyond-the-paperwork-ultimate-legal-ai-tool-indian-police-investigators/).
  - A Springer chapter "JurisAI: IPC Section Detection System" ranks IPC sections for an FIR complaint with a Random Forest at about 87.25% accuracy. This is academic, listed only to avoid confusion with the "JurisMate" paper in the 16 Nov notes. [snippet only] — [Springer](https://link.springer.com/chapter/10.1007/978-3-032-19672-9_6)
- **FIR translation tools**: no new FIR-specific translation deployment was found. Earlier notes cover Bhashini on Goa Police terminals and AI-CopWriter's 10-language FIR drafting in Hyderabad.

### Inferences
- The deployed landscape supports a narrow framing: section suggestion (C6) is common practice or planned nationally (CCTNS 2.0), and Kannada intake exists (KSP.AI). No police system documents the C1→C2→C3→C4 chain of similar FIRs, then voted sections, then ranked English judgments, and none publishes a quantitative evaluation. LawMate's distinguishing contribution in this space is therefore the measured retrieval chain, not any single feature.
- KSP.AI remains the single most important deployed comparator, being in the same state and taking Kannada input. Its internals are still undocumented, so the paper can only say "not described as …", never "does not …".

### Gaps
- Andhra Pradesh, Kerala, Punjab and Delhi police AI tools were **not re-searched** (queries denied by the permission system). The October notes found no Delhi section recommender. Kerala, Punjab and Andhra remain unchecked for 2026 tools.
- No primary KSP source exists after 2024. The Karnataka expert committees (Sept/Oct 2026) had not reported as of mid-Nov 2026 per the 16 Nov notes; nothing newer was found.
- No NCRB or BPR&D tool with FIR text analysis was found beyond the lookup apps already recorded.
- Punjagutta "AI police station" (pilot expected early Dec 2026) is not yet live; its features are unknown.

## 3. Indian legal-tech and court AI: FIR-to-precedent, section suggestion, Kannada, drafting with fact preservation

### Takeaway
Indian legal-tech products now combine fact-based case search (CaseMine CaseIQ/AMICUS) and generative drafting (AMICUS drafting, jhana, Lexlegis.AI, Manupatra AI Search). None advertises FIR input, police-side section inference, Kannada queries, or a verbatim-facts drafting mode, and none publishes retrieval or drafting accuracy apart from CaseMine's vendor-run AIBE score. On the court side, Kannada appears only in the English-to-Kannada direction: the Karnataka HC's 2024 tender for an AI translation tool, and its Kannada judgment portals. The Supreme Court's draft AI regulations (June 2026) confine AI to assistance.

### Cited Findings
**Products**
- **CaseMine (AMICUS / CaseIQ)**:
  - AMICUS now drafts legal documents "within seconds" from "detailed prompts based on one's legal scenario" — [Bar & Bench](https://www.barandbench.com/news/casemine-amicus-draft-legal-documents).
  - "AMICUS AI – Advanced" claims improved drafting and multi-document reasoning — [Bar & Bench](https://www.barandbench.com/news/casemine-launches-amicus-ai-advanced-its-most-powerful-ai-model-for-legal-work).
  - "Multi-Document Intelligence" reviews whole case files side by side — [Bar & Bench](https://www.barandbench.com/law-firms/view-point/casemine-launches-multi-document-intelligence-in-amicus-ai-turning-case-documents-into-strategy).
  - CaseIQ returns cases "directly from a brief… bypassing the need to reformulate case facts into searchable legal propositions" — [CaseMine FAQ](https://www.casemine.com/home/faq).
  - Dates for the Bar & Bench items were not shown; all are marketing.
  - Overlaps C3 (fact-document to case retrieval, English) and C5 (generic drafting). No Kannada or FIR input is documented. Its only published "evaluation" is the vendor-run 88% AIBE result recorded in October.
- **jhana.ai** (Bengaluru): a research and drafting tool for lawyers — [Inc42](https://inc42.com/buzz/jhana-ai-bags-funding-to-build-an-ai-powered-research-drafting-tool-for-lawyers). Its "jhana steno" dictation is claimed to transcribe "most Indian languages", per a **sponsored** Bar & Bench post (marketing) — [Bar & Bench](https://www.barandbench.com/news/beyond-generic-the-promise-of-a-legal-stenographer-for-indian-legal-minds). No Kannada query-to-precedent retrieval or section inference is documented. Overlap: C5 (generic).
- **Lexlegis.AI** (Mumbai) launched in Aug 2024 a legal-specific LLM trained on more than 10 million Indian legal documents, covering research, review and drafting (marketing; no evaluation) — [Artificial Lawyer, 27 Aug 2024](https://artificiallawyer.com/2024/08/27/india-joins-legal-specific-llm-movement-with-lexlegis-ai); [PR Newswire](https://www.prnewswire.com/in/news-releases/lexlegisai-transforms-legal-research-with-ai-in-india-and-is-set-to-expand-globally-302226262.html)
- **Manupatra**: "Manupatra AI Search" finds material without exact keywords (undated) — [NewsBytes](https://www.newsbytesapp.com/news/science/manupatras-new-ai-tool-makes-legal-research-way-easier/tldr). The CEO describes a move toward AI-driven research — [Artificial Lawyer, 2 Apr 2026](https://www.artificiallawyer.com/2026/04/02/why-native-legal-ai-is-required-for-india/). CB Insights says Manupatra expanded its AI toolkit under "Manuworks.ai" in 2026 (low-authority aggregator) — [CB Insights](https://www.cbinsights.com/company/manupatra).
- **LegitQuest**: "AI-powered search" and due diligence, described only in a vendor blog (marketing) — [LegitQuest](https://www.legitquest.com/legal-guide/legitquest-vs-manupatra-how-modern-legal-intelligence-beats-static-legal-databases-in-india). The founding details conflict across directories — [eCourtsIndia directory](https://blogs.ecourtsindia.com/2026/04/16/the-complete-list-of-legaltech-startups-and-companies-in-india-2026-directory/).
- **"NyayGPT"**: no product of this exact name was found. Similar names:
  - NyayaAI, a UPES Dehradun academic project — [NewsBytes](https://www.newsbytesapp.com/news/science/upes-dehradun-researchers-have-developed-nyayaai-to-simplify-indian-law/tldr).
  - Nyaay AI (Pan-Science Innovations with RailTel, founded 2022, judiciary-focused) — [Financial Express via Magzter](https://www.magzter.com/en/stories/newspaper/Financial-Express-Lucknow/NYAAY-AI-PUTS-JUDICIARY-ON-THE-GLOBAL-TECH-MAP).
  - **Nyaya Setu** (MeitY BHASHINI Division), reportedly launched 29 Mar 2026 as a hybrid-RAG chatbot over statutory texts. [snippet only] — [Pulse](https://www.pulse.bot/legaltech/news/india-launches-nyaya-setu-ai-chatbot-at-national-legal-tech-consultation-09eaf808-f01c-4784-8bf0-291521b626b5)
  - None takes FIRs or ranks precedents by section.
- **SpotDraft and Vakilsearch**: not re-searched. Both are contract and consumer-legal services with no FIR or precedent features known (see Gaps).

**Courts and government**
- **Karnataka High Court, Kannada**:
  - An Expression of Interest dated 15 Nov 2024 sought an AI tool to machine-translate SC and Karnataka HC judgments **from English to Kannada**, plus a legal glossary, with translators post-editing the output. [snippet only; summary of the official PDF, not opened] — [HCK EOI PDF](https://karnatakajudiciary.kar.nic.in/newwebsite/common_folder/notification/HCK-EOI-AI-Tool-15112024.pdf)
  - A Kannada-translated judgments webpage launched in Apr 2023 (28 SC + 169 HC judgments at launch) — [LiveLaw](https://livelaw.in/high-court/supreme-court-judgments-in-kannada-language-karnataka-high-court-judgments-in-kannada-language-website-launched-226739).
  - The bilingual e-ILR (Feb 2024) offers 2,000+ e-SCR judgments in Kannada — [LiveLaw](https://livelaw.in/high-court/karnataka-high-court/karnataka-high-court-launches-bilingual-e-ilr-series-english-and-kannada-250545).
  - A Rajya Sabha answer (Mar 2025) lists Karnataka HC among courts using AI translation for Kannada. [snippet only] — [RS PQ 267, 13 Mar 2025](https://rsdebate.nic.in/bitstream/123456789/757494/1/PQ_267_13032025_U1714_p1174_p1176.pdf)
  - The winner of the tender and its production status are unknown.
- **Kerala HC** uses the "Anuvadini" tool for English-to-Malayalam judgment translation — [The Walkers](https://thewalkers.co.in/news/kerala-high-court-and-district-courts-embrace-ai-tool-anuvadini-for-malayalam-translation-of-judgments); [Bar & Bench](https://www.barandbench.com/news/kerala-high-court-launch-unique-neutral-citation-ai-tool-english-malayalam-translation-district-court-judgments-documents).
- **Adalat AI** has MoUs with nine states including Karnataka. Its primary use is speech-to-text; Kerala's policy bars generative AI from drafting judgments. [snippet only; MoU list attributed to coverage such as] — [YourStory, Jan 2026](https://yourstory.com/socialstory/2026/01/adalat-ai-india-overburdened-justice-system-technology); [LiveLaw analysis](https://www.livelaw.in/articles/regulating-artificial-intelligence-indian-judiciary-537485). It does not overlap C1–C4.
- **Supreme Court "Regulations for Use of AI in Courts, 2026" (draft)**: released by the SC AI Committee on 3 Jun 2026, with the comment deadline extended to 15 Jul 2026. AI may assist but not decide. The draft proposes HC AI committees, annual audits of AI tools and a permanent apex body. No final version was found — [The Week, 29 Jun 2026](https://www.theweek.in/news/india/2026/06/29/supreme-court-extends-consultation-on-ai-rules-for-courts-what-the-draft-proposes.amp.html); [Vision IAS, 5 Jun 2026](https://visionias.in/current-affairs/news-today/2026-06-05/science-and-technology/supreme-court-publishes-draft-regulations-on-ai-use-in-judiciary)
- **SUPACE / LegRAA**: still described only as research and fact-extraction aids. LegRAA is attested only in exam-prep summaries; no 2026 deployment detail was found — [Vision IAS](https://visionias.in/current-affairs/news-today/2026-06-05/science-and-technology/supreme-court-publishes-draft-regulations-on-ai-use-in-judiciary).

### Inferences
- Commercial Indian tools overlap LawMate on **C3 (English fact-to-case search)** and **C5 (generic drafting)** only. None documents C1, C2 or C4. The facts-preserving mode, where user-reviewed facts are kept verbatim and grounds and relief are left to the advocate, has **no documented product counterpart**: products advertise "drafts in seconds", not fact-locking. This is a defensible differentiator if stated as "not documented in product materials".
- Kannada legal text exists institutionally only as translations of English judgments (Karnataka HC). LawMate's direction, from a Kannada police document to English judgments, is the reverse. The Karnataka HC Kannada corpora could serve as a future resource or citation, but they do not anticipate C4.
- The SC draft regulations' "assist, not decide" stance and Kerala's ban on generative drafting of judgments support LawMate's design of leaving grounds and relief to the advocate. That design aligns with emerging Indian judicial AI policy.

### Gaps
- SpotDraft, Vakilsearch, Indian Kanoon-based tools and SCC Online AI Pro (beyond the January 2026 announcement) were not re-checked for FIR, Kannada or section features.
- Launch dates for CaseMine's drafting and Advanced features are not shown on the pages found.
- Whether any vendor accepts Kannada queries is undocumented; this would need a hands-on test.
- The Karnataka HC tender outcome is unknown.

## 4. International analogues: Chinese similar-case push (类案推送) and Western drafting tools

### Takeaway
China's deployed similar-case push is the closest real-world analogue to LawMate's C2 and C3. One deployed system, 法信 2.0 智推系统, has a published (if preliminary) accuracy figure: 78.59% of pushed documents were judged correct by 25 judges over 11,068 documents. This corrects the October note that no Chinese deployment published a quality figure. The system auto-identifies case features from the electronic case file, pushes similar cases plus statutes plus viewpoints, and generates a similar-case retrieval report. Western drafting tools (CoCounsel Drafting, Lexis+ Protégé, Harvey) ground drafts in uploaded matter files and firm or Practical Law precedents. None advertises a verbatim-facts mode. The main independent evaluation of these products (Stanford, 2024) found 17–33% hallucination in their research tools.

### Cited Findings
**China**
- **法信 2.0 智推系统 (Faxin 2.0 intelligent push)**:
  - Developed by People's Court Press and the China Judicial Big Data Research Institute under the SPC Information Center.
  - It connects to a court's electronic case-file system, "automatically identifies case features", and pushes similar cases, legal provisions and legal viewpoints inside the judge's case-handling system.
  - It identifies case causes and charges across 1,414 categories using about 153,000 legal-dimension entries.
  - Results are tiered: guiding, typical and reference cases; then SPC, provincial HC, superior and local courts.
  - It auto-generates a four-part similar-case retrieval report.
  - It is deployed in the SPC cloud, onboarded in 1–2 weeks, and used in Liaoning, Suzhou and Shenzhen courts, with nationwide intranet roll-out described.
  - **Third-party preliminary test: 25 judges, 25 causes of action, 1,250 cases, 11,068 documents; 8,698 pushed documents correct = 78.59% overall; the top 8 civil and criminal causes exceeded 90%.**
  - The data pool holds over 100 million cases.
  - Article posted by Haifeng County People's Court on The Paper, 2 Nov 2020 (official claim; method of the test not detailed). [opened] — [The Paper](https://m.thepaper.cn/baijiahao_9823349)
  - Overlaps C2 and C3 (charge identification feeding similar-case and statute push) and loosely C5 (auto-generated report).
- **人民法院案例库 (People's Court Case Database)** opened on 27 Feb 2024. It reportedly held 4,789 cases and more than 1.2 million registered users by 26 Feb 2025. The SPC's Sixth Five-Year Reform Outline (2024–2028) calls for "intelligent identification, association and precise push" between the case database or 法答网 and pending cases. [snippet only; exact SPC pages not opened] — [China Law Translate](https://www.chinalawtranslate.com/en/the-supreme-peoples-courts-new-case-database/); [SPC news](https://www.court.gov.cn/zixun/xiangqing/426222.html)
- Already documented in October: the SPC 2020 Guiding Opinions list 法条关联案件检索 (law-article-associated case retrieval) as an official method; Shanghai embedded push (2024); SPP 2026 article limiting AI to "类案检索、法条匹配、文书初稿生成" — [SPP, 1 Jun 2026](https://www.spp.gov.cn/spp/llyj/202606/t20260601_728643.shtml).

**US/UK/Canada drafting products**
- **Thomson Reuters CoCounsel Drafting** launched in Jul 2024 for transactional documents, with litigation documents to follow later. It is grounded in Practical Law standard clauses and precedent (marketing) — [LawNext, Jul 2024](https://www.lawnext.com/2024/07/thomson-reuters-launches-cocounsel-drafting-for-transactional-documents-with-litigation-docs-coming-later-this-year.html); [Legal IT Insider](https://legaltechnology.com/thomson-reuters-launches-cocounsel-drafting/). TR's own page says it generates "a full first draft", suggests clause language and flags mismatched defined terms — [TR](https://legal.thomsonreuters.com/en/legal/topics/legal-drafting-document-management).
- **Lexis+ AI with Protégé**:
  - "Upload matter-specific materials into a secure Vault and use them to generate drafts that reflect the facts, history, and context of the file". Drafts are grounded in firm documents (Canadian product blog, 10 Feb 2026; marketing) — [LexisNexis blog](https://www.lexisnexis.com/blogs/amppage/128/5-drafting-challenges-solved-with-lexisnexis-protege).
  - US product page: "generate complete motions, briefs… from uploaded materials" — [LexisNexis](https://www.lexisnexis.com/en-us/products/lexis-plus-protege/legal-drafting.page).
  - May 2026 expansion added drafting agents for contracts, motions and briefs — [LawNext, May 2026](https://www.lawnext.com/2026/05/lexisnexis-expands-lexis-with-protege-adding-agentic-skills-collaboration-workrooms-and-customer-held-encryption-keys.html).
- **Harvey**: secondary and affiliate sources describe drafting grounded in case law, statutes and firm clause libraries, plus a Workflow Builder for firm-specific agents (low-authority; marketing) — [Spellbook comparison](https://www.spellbook.legal/briefs/harvey-vs-lexisnexis).
- **Independent evaluation**: the Stanford RegLab/HAI study found that Lexis+ AI and Westlaw AI-Assisted Research / Ask Practical Law AI "each hallucinate between 17% and 33% of the time". This covers research, not drafting — [Stanford PDF](https://dho.stanford.edu/wp-content/uploads/Legal_RAG_Hallucinations.pdf).
- **Briefpoint** (US) patents template-plus-fact-insertion drafting (US12307210B2; Section 1).

### Inferences
- The 法信 2.0 figure (78.59% judged-correct pushes) is the only deployed-system quality number found in this audit, in any jurisdiction. It is a precision-style, judge-assessed measure over a large sample. LawMate's paper can cite it as the deployed comparator for evaluating similar-case push, while noting it is a 2020 court-published claim with unpublished methodology.
- Western products ground drafts in the matter file and in precedent templates. None of the product material reviewed describes the advocate-controlled split LawMate uses, where reviewed facts are frozen verbatim and legal grounds and relief are left blank for the advocate. LawMate's local 8B model is also a contrast with cloud tools: on-premise use matters under Indian data-sensitivity norms, though no source in this pass addressed that directly.

### Gaps
- No technical specification of 法信 2.0's push algorithm (for example, whether charge identification gates retrieval as in CN113688635) was found. No 2025–2026 update with LLM features was confirmed.
- The case-database statistics and the reform-outline quote rest on search summaries; the SPC pages were not opened.
- CoCounsel's litigation drafting (promised for late 2024) and Harvey's drafting features were not verified from primary product documentation.
- No independent evaluation of any drafting product's factual fidelity was found.
