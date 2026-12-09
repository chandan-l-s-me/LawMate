# Evaluation, not mechanism, makes LawMate novel

As of 18 November 2026, LawMate is **novel in combination, not in mechanism**. No paper, patent or deployed product found formulates and evaluates court-judgment retrieval with police FIRs as queries, in Kannada or any other language. Yet every component LawMate uses has a dated ancestor. Statute voting over similar cases has a Chinese patent priority date of **1 December 2015**. Statute-plus-text fusion appears in granted Chinese patents and in GLIER (ACL 2026). Feature-based learned rerankers have won COLIEE case retrieval for five years. Fully synthetic test collections with relevance fixed by construction appeared in May and November 2026, and template-plus-LLM legal drafting dates to IJCAI 2020. Of thirteen claims audited, **one is novel outright** (the evaluated FIR-to-judgment task) and **one becomes novel once measured** (a controlled count of fabricated facts across drafting modes). **Five are novel only in combination, three are incremental and three are not novel.** Two claims have moved since the 16 November assessment. An unrefereed July 2026 paper from Delhi already evaluates 100 queries in several Indian languages against English Indian cases with graded expert relevance, so the cross-lingual claim must narrow to Kannada FIRs. SPECTRA and a November 2026 HR benchmark rule out "first fully synthetic benchmark". Three sentences in the current draft are now untenable: that no published system retrieves judgments for an FIR, that none works on FIRs written in an Indian language, and that cross-lingual legal retrieval has been studied only for European material. The paper survives review if it leads with evaluation, limits "first" to what it measured, and cites the 2026 work by name. Every absence verdict rests on arXiv, Crossref, partial Semantic Scholar, GitHub and web searches. Manual Google Scholar, IEEE Xplore and InPASS searches therefore remain a precondition for printing "to our knowledge".

## Thirteen claims: one novel, one pending, five novel only in combination

Every rating in this audit follows one rule:

- **Not novel**: both the mechanism and its use in a comparable legal setting are published, patented or deployed.
- **Incremental**: the method is published, and LawMate changes the language, the document genre or a design detail.
- **Novel in combination**: every element has a dated precedent, but the specific combination was not found.
- **Novel**: no counterpart was found for the thing as formulated and evaluated.

All searches ran on 18 November 2026. They covered the arXiv API (18 queries), Crossref (19 queries), Semantic Scholar (partly rate-limited), GitHub repository search and a web search engine. Patents were checked on individual Google Patents pages and in one full Indian Patent Office Journal issue. Police, court and vendor announcements were also searched. The table gives the single most important prior art for each claim; the sections that follow give the rest.

| # | LawMate claim | Closest prior art (date) | Rating |
|---|---|---|---|
| R1 | Police FIR as the query for court-judgment retrieval | Neethi AI, IEEE ICIICE, 18 Apr 2026 ([DOI](https://doi.org/10.1109/ICIICE69672.2026.11565303)); NARIT AI, Gujarat Police, deployed 10 Apr 2026 ([PTI](https://theprint.in/india/gujarat-police-roll-out-ai-tool-to-sharpen-probe-in-ndps-cases-boost-conviction-rates/2901508)); Chen & Chi, PACIS 2010 ([AIS](https://aisel.aisnet.org/pacis2010/23)) | **Novel** as an evaluated ranked-retrieval task; not novel as an idea |
| R2 | Kannada query, English judgments (multilingual-e5-large) | Bangwal et al. (MAIT, Delhi), GitHub repository created 21 Jul 2026 ([PDF](https://raw.githubusercontent.com/your-rajat/democrartic_legal_research_paper/main/Legal%20Research%20paper.pdf)); LexCLiPR, ACL 2025 ([ACL](https://aclanthology.org/2025.acl-long.683/)) | **Incremental** in generic form; **Novel in combination** as Kannada FIRs to English judgments |
| R3 | Weighted sections voted by 5 nearest FIRs in a separate 1,725-FIR Kannada index, used to rank English judgments | Gridsum patent family, priority 1 Dec 2015 ([Google Patents](https://patents.google.com/patent/US20180246955A1/en)); CN107818138B, filed 28 Sep 2017 ([Google Patents](https://patents.google.com/patent/CN107818138A/en)); IL-PCSR, EMNLP 2025 ([arXiv](https://arxiv.org/abs/2511.00268)) | **Novel in combination** |
| R4 | Convex fusion (α 0.6), declared sections at full weight, act-aware keys (NI Act, Excise, NDPS) | CN109783640A, filed 20 Dec 2018 ([Google Patents](https://patents.google.com/patent/CN109783640A/en)); CN117149999B, granted 23 Jan 2024 ([Google Patents](https://patents.google.com/patent/CN117149999B/en)); GLIER, ACL 2026 ([arXiv](https://arxiv.org/abs/2604.23779)); Legal Lens, 11 Oct 2026 ([Zenodo](https://zenodo.org/records/23295595)) | **Not novel**; declared-versus-inferred weighting at most **Incremental** |
| R5 | Learned reranker, nested-CV model selection, P@5 0.800 vs 0.660 | TQM, COLIEE 2024 ([arXiv](https://arxiv.org/html/2404.00947v1)); Team DU, COLIEE 2026, 13 Jul 2026 ([arXiv](https://arxiv.org/abs/2607.11400)); Cawley & Talbot 2010 ([JMLR](https://www.jmlr.org/papers/v11/cawley10a.html)) | **Not novel** |
| E1 | Robustness with about half the sections hidden and six wrong-section FIRs | Charge audit, Jun 2026 ([arXiv](https://arxiv.org/abs/2606.12993)); AILA 2019 statute removal ([CEUR](https://ceur-ws.org/Vol-2517/T1-1.pdf)); VeriFIR, IEEE IC2NC, 1 Dec 2025 ([DOI](https://doi.org/10.1109/ic2nc67409.2025.11376263)) | **Novel in combination** |
| E2 | 30 synthetic Kannada FIRs graded 0–3 against real judgments | MAIT paper (Indian-language queries, three-tier expert relevance); Rahmani et al., SIGIR 2024 ([arXiv](https://arxiv.org/abs/2405.07767)); Shibli et al., 28 Oct 2026 ([arXiv](https://arxiv.org/abs/2610.38336)) | **Incremental** |
| E3 | 298 generated FIRs and 1,788 generated summaries, relevance by construction, offence-frequency weighted (P@5 0.969) | SPECTRA, 29 May 2026 ([arXiv](https://arxiv.org/abs/2605.31575)); taxonomy-driven HR set, 6 Nov 2026 ([arXiv](https://arxiv.org/abs/2611.09178)) | **Incremental** |
| D1 | Facts-preserving drafting mode (reviewed facts verbatim; grounds and relief left to the advocate) | CoLMQA, IJCAI 2020 ([IJCAI](https://www.ijcai.org/proceedings/2020/510)); InLegalLLaMA, 3 Aug 2024 ([CEUR](https://ceur-ws.org/Vol-3818/paper3.pdf)); Briefpoint US12307210B2, granted 20 May 2025 ([Google Patents](https://patents.google.com/patent/US12307210B2/en)) | **Incremental** |
| D2 | Local 8B model fabricated facts even under a stricter prompt, motivating the design | VidhikDastaavej, LREC 2026 ([arXiv](https://arxiv.org/html/2504.03486v1)); Omar et al. 2025 ([PubMed](https://pubmed.ncbi.nlm.nih.gov/40753316/)); JURIX 2025 letters ([arXiv](https://arxiv.org/abs/2511.13772)) | **Novel** (narrow) once fabrications are counted across modes; today a supporting observation |
| D3 | Local quantized 8B drafting model | Lin & Cheng, 22 Feb 2025 ([DOI](https://doi.org/10.1007/s12626-025-00179-5)); offline Indian-courts assistant, Llama-3 8B Q4 ([dev.to](https://dev.to/gangadharv444/i-built-an-offline-ai-for-indian-courts-heres-why-and-how-f9l)) | **Not novel** |
| D4 | Advocate-side drafts from Kannada FIRs translated to English | Chen & Chi, PACIS 2010; Satark-AI, about Feb 2025 ([GitHub](https://github.com/iamratinder/Satark-AI)); Neethi AI (lists bail-application and FIR drafting) | **Novel in combination** |
| S1 | Staged pipeline: Kannada FIR, similar FIRs, sections, judgments, draft | LexCopilot, IEEE ICACT, Sep 2026 ([DOI](https://doi.org/10.1109/ICACT70625.2026.11748567)); NyayaAI, 11 May 2026 ([arXiv](https://arxiv.org/abs/2605.10155)); 法信 2.0, 2020 ([The Paper](https://m.thepaper.cn/baijiahao_9823349)) | **Novel in combination**; "first end-to-end system" is untenable |

The ratings follow a pattern. LawMate is novel where it produced evidence: the evaluated task, the cross-corpus bridge, the perturbation protocol and the fabrication count. It is not novel where it made engineering choices: the fusion, the reranker, the act-aware keys and the local model. The 2026 Indian literature explains why "no system" claims fail and "no evaluation" claims survive. Between December 2025 and October 2026 at least eight Indian papers on FIRs, judgments or drafting appeared. They span FIR section recommendation, FIR-plus-past-cases pipelines, police-facing judgment chatbots, FIR drafting and notice drafting with precedent search. None of them reports a ranked-retrieval or fact-fabrication evaluation:

- VeriFIR ([DOI](https://doi.org/10.1109/ic2nc67409.2025.11376263))
- Legal Ease ([DOI](https://doi.org/10.64992/jmdet.vol.19.issue.1.10))
- Neethi AI ([DOI](https://doi.org/10.1109/ICIICE69672.2026.11565303))
- JurisMate ([IJEMR](https://ijemr.vandanapublications.com/index.php/j/article/view/1854))
- Smart FIR Drafting ([DOI](https://doi.org/10.1109/aimla67915.2026.11522503))
- NyayaAI ([arXiv](https://arxiv.org/abs/2605.10155))
- LexCopilot ([DOI](https://doi.org/10.1109/ICACT70625.2026.11748567))
- IntelliVision ([IRE](https://www.irejournals.com/paperhtml/1723768/1723768.html))

## Retrieval: the FIR-to-judgment task is new, but its ranking methods go back a decade

### Police FIRs as queries are novel only as an evaluated task

No paper, patent or product found treats court-judgment retrieval with police FIRs as queries as a ranked-retrieval task and evaluates it against relevance judgments. The idea itself, though, is old and the field is now crowded. The earliest precedent is from Taiwan. Chen and Chi (PACIS 2010) compared police investigation documents with past judgments by cosine similarity, and used the most similar judgment to help prosecutors draft indictments. Their abstract reports no evaluation ([AIS eLibrary](https://aisel.aisnet.org/pacis2010/23)). Indian student code has combined "FIR creation, Section prediction, similar cases fetching" since 2019 ([CourtCal](https://github.com/MSobiya/CourtCal)).

In 2026 the idea reached publication and deployment. JurisMate (IJEMR, April 2026) structures FIRs with Gemini and retrieves "relevant laws and past cases" through pgvector. It names no dataset and reports no metric ([IJEMR](https://ijemr.vandanapublications.com/index.php/j/article/view/1854)). Gujarat Police launched **NARIT AI on 10 April 2026**. It takes an uploaded FIR and returns narcotics (NDPS) investigation guidance grounded in High Court and Supreme Court judgments, and no accuracy figure has been published ([ThePrint/PTI](https://theprint.in/india/gujarat-police-roll-out-ai-tool-to-sharpen-probe-in-ndps-cases-boost-conviction-rates/2901508); [DD News](https://ddnews.gov.in/en/narit-ai-gujarat-police-launches-ai-tool-for-ndps-case-analysis/)).

The newest item is also the most dangerous to the claim: **Neethi AI** (IEEE ICIICE, **18 April 2026**). It runs CrewAI agents over hybrid BGE-M3 and BM25 retrieval of **37,965 Supreme Court judgment chunks**. It has a role mode for "police personnel", drafts FIRs, and takes voice input in 12 Indian languages. However, its queries are chatbot questions, not FIRs, and its abstract claims only "high retrieval precision", with no query set and no ranking metric ([DOI](https://doi.org/10.1109/ICIICE69672.2026.11565303)). A reviewer who skims Neethi AI will conclude that "FIR plus judgments" has been done, so the paper must cite it and state the difference.

The nearest Indian retrieval papers that do report metrics query with AILA fact situations, not FIRs. These are AQgR (July 2025) and Legal Lens (October 2026) ([AQgR](https://arxiv.org/abs/2508.04710); [Legal Lens](https://zenodo.org/records/23295595)). In arXiv metadata, the only paper mentioning "first information report" is a 2023 form-extraction paper ([arXiv query](https://export.arxiv.org/api/query?search_query=all:%22first+information+report%22&sortBy=submittedDate&sortOrder=descending&max_results=40)).

**Rating: Novel as a formulated, evaluated ranked-retrieval task; not novel as an idea.**

### Kannada-to-English retrieval narrows after a July 2026 Delhi paper

The generic cross-lingual claim no longer holds. The paper is **"Democratizing Legal Information in India through Multilingual Semantic Retrieval"** by Bangwal, Gusain, Rana, Sharma and Kumar of Maharaja Agrasen Institute of Technology (MAIT), New Delhi. It was posted as a PDF in a GitHub repository created on **21 July 2026**. Its method:

- It translates queries with IndicTrans2.
- It embeds them with MiniLMv2.
- It searches 42,835 English LeSICiN cases.

It evaluates **100 queries in Hindi, Bengali, Tamil, Telugu, Marathi, Gujarati "and other languages"** with **three-tier expert relevance**. It reports P@5 0.3133 and NDCG@5 0.4483 and claims gains over BM25 ([PDF](https://raw.githubusercontent.com/your-rajat/democrartic_legal_research_paper/main/Legal%20Research%20paper.pdf); [repository](https://github.com/your-rajat/democrartic_legal_research_paper)). Its limits:

- Kannada is not named anywhere in its text.
- It uses no FIRs and no statute signal.
- It states no venue.
- Its figures look internally inconsistent: a P@1 of 0.9833 cannot arise from 100 queries scored once.

The paper should therefore cite it for its setup, not its numbers.

A second 2026 paper anticipates LawMate's bridging argument, though in a different task. An English–Marathi question-pair study (IJETT, **10 November 2026**) uses "statutes/sections/articles in Latin and Devanagari scripts" as "language-independent legal anchoring signals" ([DOI](https://doi.org/10.14445/22315381/ijett-v74i10p118)). Outside India, LexCLiPR (ACL 2025) evaluates queries in seven languages over European Court of Human Rights (ECtHR) paragraphs. It finds that queries translated into English outperform native-language queries ([LexCLiPR](https://aclanthology.org/2025.acl-long.683/)).

Kannada itself is still open:

- The only Kannada legal research found is a Tulu complaint-classification paper that uses a Kannada corpus for retrieval-augmented generation ([arXiv 2608.28645](https://arxiv.org/abs/2608.28645)).
- Karnataka's KSP.AI translates Kannada complaints, but no source describes it retrieving precedents ([Deccan Herald](https://www.deccanherald.com/india/karnataka/ai-to-aid-karnataka-cops-analyse-cases-2860302)).
- The Karnataka High Court's call of 15 November 2024 for an AI tool reportedly runs the other way, translating English judgments into Kannada ([HCK EOI](https://karnatakajudiciary.kar.nic.in/newwebsite/common_folder/notification/HCK-EOI-AI-Tool-15112024.pdf)).
- No patent on retrieval from an Indian-language query to English legal documents was found.

The embedder choice is not a contribution either. BGE-M3 beats multilingual-e5 on Hindi-BEIR (47.29 vs 39.93 nDCG@10) and ties it on Kannada IndicMSMARCO at MRR 0.47 ([Hindi-BEIR](https://arxiv.org/pdf/2408.09437); [IndicRAGSuite](https://arxiv.org/pdf/2506.01615v1)).

**Rating: Incremental for "Indian-language query to English judgments"; Novel in combination for "Kannada police FIRs to English court judgments".** The MAIT pipeline, which translates the query and then embeds it, is the baseline reviewers will ask for first.

### The FIR-corpus bridge is the one distinctive mechanism

Weighted voting of statutes over similar cases is not new in any venue. The earliest patent family found is Beijing Gridsum's "Method and device for searching legal provision". Its priority date is **1 December 2015**. The Chinese patent CN106815263B was granted in April 2019, the international application is WO2017092622A1, and the US application US20180246955A1 was abandoned. The method retrieves judgments similar to a description of the dispute and extracts the provisions each judgment applies. It then scores each provision **by summing the similarity weights of the retrieved judgments that cite it** ([Google Patents](https://patents.google.com/patent/US20180246955A1/en)). CN107818138B (filed 28 September 2017) normalises the same idea: an article's score is how often it recurs among the 100 most similar judgments ([Google Patents](https://patents.google.com/patent/CN107818138A/en)). Chinese courts deploy the idea. Their 法信 2.0 push system identifies a case's cause of action or charge across 1,414 categories and pushes similar cases with the related provisions ([The Paper](https://m.thepaper.cn/baijiahao_9823349)).

The academic record is similar:

- IL-PCSR (EMNLP 2025) adds the statutes cited by top-ranked precedents to the query's candidate statutes and re-ranks. This lifts MAP from 50.21 to 54.43 ([arXiv](https://arxiv.org/abs/2511.00268)).
- GLIER generates the charge from the query text instead ([arXiv](https://arxiv.org/abs/2604.23779)).
- In biomedical indexing, distance-weighted voting of MeSH terms from nearest-neighbour articles dates to at least 2011 ([Huang et al., JAMIA](https://doi.org/10.1136/amiajnl-2010-000055)).
- Patent prior-art search systems in the CLEF-IP evaluations used patent classification (IPC) codes to filter or re-rank candidates ([CLEF-IP tasks](https://www.ifs.tuwien.ac.at/~clef-ip/tasks.shtml); [Giachanou et al.](https://doi.org/10.1007/s10791-015-9270-2)).

Suggesting sections from an FIR is also routine in Indian policing:

- KSP.AI, Beed Police's DeepEye and Hyderabad's AI-CopWriter all suggest sections.
- A pilot at Pune's Baner police station suggests sections for an officer to review.
- CCTNS 2.0, the national crime records system, plans "an automatic prediction tool capable of identifying offences and relevant legal sections from FIR content".
- Manipal University Jaipur's patent application IN 202511038341 A (filed 22 April 2025) recommends IPC sections from OCR'd police complaints using Sentence-BERT.

Sources: [DeepEye](https://www.freepressjournal.in/pune/deepeye-ai-beed-polices-ai-platform-clears-state-evaluation-all-you-need-to-know); [AI-CopWriter](https://cxotoday.com/media-coverage/blue-cloud-softech-powers-indias-first-ai-multilingual-fir-recorder-ai-copwriter-for-hyderabad-city-police/); [Baner pilot](https://www.freepressjournal.in/amp/pune/ai-to-speed-up-fir-registration-in-pune-pilot-begins-at-baner-police-station); [CCTNS 2.0](https://nagalandpost.com/ai-powered-cctns-2-0-with-prediction-profiling-tools-mha/); [Patent Office Journal 20/2025](https://client2021.nsllegal.com/Public/JPatent/PJ_16May2025.pdf).

None of these is described as voting over similar past FIRs. What was not found anywhere is LawMate's information path. The statute evidence is voted from **a separate collection of a different genre (police FIRs), in the query's own language**. It is then used to rank **a different collection in another language** (English judgments). Every prior system votes over judgments to rank or label judgments.

**Rating: Novel in combination.** Frame it in IR terms: distance-weighted kNN label propagation, as in MeSH indexing, used as pseudo-relevance feedback over section identifiers, as in IL-PCSR. The new element is that the feedback corpus is deliberately in the query's language.

### Fusion, act-aware keys and section weighting are already patented and published

The scoring function is covered by granted patents and by 2026 papers:

- CN109783640A (filed 20 December 2018) scores similar cases as 0.5 × text similarity + 0.5 × a weighted tag term. This is the same convex shape as LawMate's α = 0.6 fusion ([Google Patents](https://patents.google.com/patent/CN109783640A/en)).
- CN113688635B (granted 30 May 2023) defines case similarity as sim_charge × (sim_law-articles + sim_penalty)/2 ([Google Patents](https://patents.google.com/patent/CN113688635A/en)).
- **CN117149999B**, granted on 23 January 2024, fuses an embedding of a statute-citation network with Lawformer text similarity. It is co-owned by Shandong University and the **People's Court Information Technology Service Center**, which runs IT for China's courts ([Google Patents](https://patents.google.com/patent/CN117149999B/en)).
- GLIER (ACL 2026) shows that learning to combine charge, legal-element and BM25 features beats rule-based fusion of the same features by 15.2 MAP on LeCaRDv2 ([arXiv](https://arxiv.org/abs/2604.23779)).

Two Indian 2026 papers are closer still. **Legal Lens** (IJSRSET, **11 October 2026**) re-ranks Supreme Court judgments with a 13-feature logistic regression that includes separate "Act similarity" and "Section similarity" features. It is evaluated on AILA 2019, the source of 1,456 of LawMate's 4,210 judgments ([Zenodo](https://zenodo.org/records/23295595)). IHLawRecommender (JCHCI, 2026) combines BiLSTM similarity with an "IPC-specific keyword map" in a "weighted payoff function", and is evaluated only qualitatively ([publisher](https://www.americaspg.com/journal/25/article/4389)).

Act-qualified section keys are standard practice. ILSIC accepts a statute match only when both section and act agree, and OpenNyAI attaches an act to every provision it extracts ([ILSIC](https://arxiv.org/abs/2602.00881); [OpenNyAI](https://opennyai.readthedocs.io/en/latest/ner/legal_named_entities.html)). The only detail with no match is giving the FIR's declared sections full weight and neighbour-inferred sections lower weight.

The draft's other method claims are engineering too:

- An offline open-source assistant already OCRs Kannada FIR PDFs ([dev.to](https://dev.to/gangadharv444/i-built-an-offline-ai-for-indian-courts-heres-why-and-how-f9l)).
- The National Crime Records Bureau (NCRB) publishes a two-way table between Bharatiya Nyaya Sanhita (BNS) and IPC sections ([NCRB](https://www.ncrb.mha.gov.in/uploads/SankalanPortal/SectionTableBNS.html)).
- Statute Drift and Temporal Legal-RAG evaluate language models across the IPC-to-BNS renumbering ([Statute Drift](https://zenodo.org/records/23333395); [Temporal Legal-RAG](https://doi.org/10.1109/click68749.2026.11741776)).

One counter-result must be answered rather than ignored: on the Indian IL-PCR benchmark, "statute similarity is not discriminative" ([Sha et al.](https://arxiv.org/abs/2610.07437)).

**Rating: Not novel for the fusion and the act-aware keys; at most Incremental for the declared-versus-inferred weighting.** What is publishable here is the ablation, not the mechanism.

### The learned reranker is standard COLIEE practice, applied to 30 queries

Feature-based learned rerankers over lexical, dense and label scores have won the COLIEE case-retrieval task for five years. TQM won in 2024 with LightGBM over 14 features trained on 1,278 queries, and Team DU's 2026 system used 34 features ([TQM](https://arxiv.org/html/2404.00947v1); [Team DU](https://arxiv.org/abs/2607.11400)). GLIER is a five-feature MLP, and Legal Lens is a calibrated logistic regression trained on AILA's 50 queries. Nested cross-validation is the textbook defence against selection bias, which Cawley and Talbot show can be as large as the real differences between learners ([JMLR](https://www.jmlr.org/papers/v11/cawley10a.html)).

Two facts from LawMate's own run report limit the claim. First, the search tried **39 and then 48 configurations per outer fold**, and the second experiment was designed after the first fell short. Second, against the earlier pairwise reranker the final policy gains only **+0.033 P@5, with a 95% interval of [−0.027, +0.100]**. The report itself calls its figures "retrospective development results" ([run report](file:///Users/chandanls/Downloads/Capstone16thNov/research_runs/single_workbook_deep_retrieval/REPORT.md)). COLIEE supplies the warning a reviewer will quote: the ABAI team's LightGBM meta-learner scored F1 0.311 in cross-validation but 0.177 on the official test ([arXiv 2609.26237](https://arxiv.org/pdf/2609.26237)).

**Rating: Not novel.** The rise from 0.660 to 0.800 in P@5 is the same kind of gain from rule-based to learned fusion that GLIER reports. It belongs in Results with an exploratory label, not in the list of contributions.

| Claim | Wording the paper can use | Wording to avoid | Checks owed before submission |
|---|---|---|---|
| R1 FIR as query | "To our knowledge, the first formulation and evaluation of court-judgment retrieval with police FIRs as queries, as a ranked task with graded relevance." Cite NARIT AI, Neethi AI and JurisMate as systems that publish no retrieval evaluation. | The draft's "no published system retrieves the court judgments relevant to an FIR" ([draft](file:///Users/chandanls/Downloads/Capstone_new/paper/lawmate_ieee.tex)); "first system to link FIRs to case law"; "no prior work" | Google Scholar and IEEE Xplore queries; full texts of Neethi AI, LexCopilot, Legal Ease and PACIS 2010 |
| R2 Cross-lingual | "To our knowledge, the first legal retrieval evaluation with Kannada-language queries, and with police FIRs as queries against English judgments; Bangwal et al. evaluate other Indian languages with non-FIR queries." | "First cross-lingual Indian legal retrieval"; the draft's "studied only for European material" and "none works on FIRs written in an Indian language" | Establish the MAIT paper's venue and test languages; add a translate-then-retrieve baseline (IndicTrans2 to English) and a BGE-M3 baseline; scan the ICON 2025 proceedings |
| R3 FIR bridge | "Voting statutes over similar cases is established (Gridsum, 2015; CN107818138B; IL-PCSR). We draw the votes from a separate FIR corpus in the query's language, so section identifiers carry Kannada FIRs to English judgments." | "We propose neighbour-based section inference"; "novel section voting"; "training-free method" as a contribution | Open the MeSH and CLEF-IP sources before citing them; report the section-recovery F1 of the 5-NN vote on its own; ablate the FIR step against direct cross-lingual matching |
| R4 Fusion | "We fuse the signals by convex combination ([Bruch et al.](https://arxiv.org/abs/2210.11934)), as statute-aware rankers do (GLIER; Legal Lens; CN117149999B). Full weight for declared sections and act-qualified keys are design choices, which we ablate." | "Novel hybrid"; "section-weighted hybrid" (the title of [arXiv 2606.03138](https://arxiv.org/abs/2606.03138)); "novel act-aware matching" | Ablate declared-only, neighbour-only and both, and bare versus act-qualified keys on the NI Act cases; report nDCG within the same offence to answer Sha et al. and the charge audit |
| R5 Reranker | "A feature-based learned reranker, selected by nested cross-validation, raises P@5 from 0.660 to 0.800 on the 30 development FIRs (exploratory)." | "Novel reranker"; presenting 0.800 as a held-out or headline figure; "outperforms" without intervals | Disclose the 39 + 48 configurations per fold and the order of the two experiments; give bootstrap intervals (P@5 [0.707, 0.880]); state which grade column and relevance rule produced each figure; confirm on fresh FIRs |

## Evaluation: the robustness protocol is new; synthetic collections are not

### Partial and wrong sections fill a gap between full masking and predicted labels

Prior benchmarks handle the statutes in a query in only two ways: they remove all of them or they trust them. AILA 2019 removed "dates and statute mentions" from its fact situations. IL-TUR masked statute mentions in the facts of its statute-identification data, and ECtHR-PCR uses facts-only queries ([AILA 2019](https://ceur-ws.org/Vol-2517/T1-1.pdf); [IL-TUR](https://aclanthology.org/2024.acl-long.618.pdf); [ECtHR-PCR](https://arxiv.org/abs/2404.00596)). Statute-aware rankers use gold or predicted labels without perturbing them, and IL-PCSR reports no ablation with hidden or noisy statutes. The June 2026 charge audit is the only test of noisy labels found. There, ranking with a predicted charge closed **76.6%, 6.6% and −25.5%** of the gap between BM25 and the best system on three datasets, so wrong labels can actively hurt ([charge audit](https://arxiv.org/abs/2606.12993)). The practical problem is documented in India. VeriFIR (IEEE IC2NC, **1 December 2025**) opens with "FIRs are often drafted with incorrect or missing legal sections", but answers it with section recommendation, not with robust retrieval ([DOI](https://doi.org/10.1109/ic2nc67409.2025.11376263)). arXiv searches for statute masking or perturbation in legal retrieval returned nothing ([arXiv query](https://export.arxiv.org/api/query?search_query=all:%22case+retrieval%22+AND+(all:%22law+article%22+OR+all:statute+OR+all:charge)+AND+(all:robust+OR+all:noisy+OR+all:missing))).

LawMate tests the realistic police case in between. In the pre-declared round, hiding about half of each FIR's sections cut section matching from 0.535 to **0.322 nDCG@5**, while fusion held **0.599** ([Part 1 results](file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/corpus4210/part1_methods/results/RESULTS.md)). On the six wrong-section FIRs, fusion scored 0.730 against 0.234 for section matching ([draft](file:///Users/chandanls/Downloads/Capstone_new/paper/lawmate_ieee.tex)). The learned reranker kept a P@5 of 0.693 with sections hidden ([run report](file:///Users/chandanls/Downloads/Capstone16thNov/research_runs/single_workbook_deep_retrieval/REPORT.md)).

**Rating: Novel in combination.** The protocol is new; masking and noisy-label tests are not. Three limits must be stated alongside it. Six wrong-section FIRs support a description, not a significance test. With sections hidden, section matching filled only 105 of its 150 result slots. And graders were told to grade against the facts. Running LawMate on the official AILA queries would add the fully hidden end of the same curve, measured against a published benchmark. Those queries have all statutes removed, and their judgments are already in LawMate's corpus.

### Thirty synthetic FIRs against real judgments are a new instance of a known design

The 30-FIR collection is new as an instance, not as a design. Synthetic or curated queries graded against a real corpus are established:

- Rahmani et al. (SIGIR 2024) found that synthetic queries with human judgments rank systems at Kendall τ 0.8151 against real queries, though every system scored higher on the synthetic set ([arXiv](https://arxiv.org/abs/2405.07767)).
- The MAIT paper grades Indian-language queries against real English Indian cases on three tiers ([PDF](https://raw.githubusercontent.com/your-rajat/democrartic_legal_research_paper/main/Legal%20Research%20paper.pdf)).
- A Saudi study (arXiv, **28 October 2026**) retrieves real statutes for 200 synthetic judicial narratives, with labels fixed by construction ([arXiv](https://arxiv.org/abs/2610.38336)).

Synthetic FIRs have appeared before only as training data for classifiers, in JurisAI and in a 2025 IPC-prediction paper ([JurisAI](https://link.springer.com/chapter/10.1007/978-3-032-19672-9_6); [IJRASET](https://doi.org/10.22214/ijraset.2025.70627)). Crossref searches found no FIR retrieval dataset, and no Kannada legal dataset of any kind turned up.

**Rating: Incremental.** Two descriptive facts determine how a reviewer will compare the collection with others:

1. **The 0–3 scale needs its own definition.** LeCaRD's 0–3 scale has specific meanings, and readers may assume them.
2. **The assessor chain must be stated exactly as documented, and the records currently conflict.** The October draft describes first-pass grades by GPT-5 and Claude Opus 5.5, reviewed by a lawyer, law lecturers and law students ([draft](file:///Users/chandanls/Downloads/Capstone_new/paper/lawmate_ieee.tex)). The reranker run report instead calls its labels the scores of "the independently grading lawyer". Those labels come from a workbook column that matches the October first-pass sheet on all 455 rows ([run report](file:///Users/chandanls/Downloads/Capstone16thNov/research_runs/single_workbook_deep_retrieval/REPORT.md)). Under the first account, the right comparison is to LLM grading with human verification, not to agreement between experts such as LeCaRDv2's κ 0.519 ([LeCaRDv2](https://arxiv.org/abs/2310.17609)).

The paper should also say how the 30 FIRs were written and whether an LLM helped. IEEE requires data generated by an AI tool to be "clearly labeled as generated by AI" ([IEEE PSPB manual](https://pspb.ieee.org/images/files/files/opsmanual.pdf)).

### The 298-FIR benchmark arrives months after SPECTRA

Fully synthetic collections became a trend in 2026, so this benchmark is a transfer of that idea to the legal domain. **SPECTRA** (arXiv, **29 May 2026**) generates corpora and queries with "deterministic relevance oracles" and controlled distractor documents. It produced graded labels for 96 queries, and BM25's nDCG@10 fell from 1.00 to 0.43 as the share of distractors rose from 2% to 36%. It describes itself as "a diagnostic complement to Cranfield-style and TREC-style evaluation, not as a replacement for human assessment" ([arXiv](https://arxiv.org/abs/2605.31575)). A taxonomy-driven HR dataset (arXiv, **6 November 2026**) has an LLM generate both queries and documents, grounded in a taxonomy built from 660,000 real profiles. It assigns relevance with an LLM judge and does not sample to match real frequencies. Its synthetic documents also ran shorter than real ones (2.25 vs 3.58 paragraphs) ([arXiv](https://arxiv.org/abs/2611.09178)).

In law, STCALIR (April 2026) builds a semi-synthetic Algerian collection over a real corpus ([arXiv](https://arxiv.org/abs/2604.00731)), and the Saudi study's narratives are synthetic but its statutes are real. Simulated known-item topics go back to Azzopardi et al. (SIGIR 2007), who found them weaker than manual topics until the generation was refined ([Azzopardi et al.](https://bibtex.github.io/SIGIR-2007-AzzopardiRB.html)). No legal collection in which both queries and documents are generated was found.

**Rating: Incremental.** Sampling offence types to match the real corpus is a genuine answer to the realism gap the HR paper documents. It is a methodological strength, not a headline contribution. The 0.969 measures offence-type filtering, which the charge audit shows is the easy part of legal relevance. On LeCaRDv2, ranking by a shared primary charge alone closes 99.2% of the gap between BM25 and the best system ([charge audit](https://arxiv.org/abs/2606.12993)).

| Claim | Wording the paper can use | Wording to avoid | Checks owed before submission |
|---|---|---|---|
| E1 Robustness | "Prior benchmarks remove statutes entirely (AILA, IL-TUR) or rank with gold or predicted labels (IL-PCSR, GLIER); we test the police case between them, where some of the FIR's sections are missing and some are wrong." | "First robustness evaluation of legal retrieval"; "robust to wrong sections" as a general finding (only 6 FIRs); "recovers 31 of 47 hidden sections" without saying this means they reappear among the neighbours' sections | Report the six wrong-section FIRs descriptively; disclose the empty section-matching slots and the instruction to grade against the facts; run the official AILA 2019/2020 queries as the fully hidden endpoint; report the reranker's hidden-section figures beside fusion's |
| E2 30-FIR set | "A test collection of 30 synthetic Kannada FIRs with 0–3 graded relevance against 4,210 real English judgments, graded by [assessor chain as documented]." | "Lawyer-graded" unless records prove it; "first graded multilingual Indian legal collection"; comparing κ 0.705 with LeCaRDv2's expert agreement of 0.519 | Settle the assessor account in writing; define the 0–3 scale; disclose how the FIRs were written and any LLM help; add a subset graded blind by humans |
| E3 Synthetic benchmark | "To our knowledge, the first legal-domain diagnostic benchmark in which both queries and documents are LLM-generated, with relevance fixed by construction (cf. SPECTRA) and offence types sampled to match the real corpus; it measures offence filtering." | "First fully synthetic test collection"; presenting 0.969 as a measure of retrieval quality; setting it beside the numbers from the graded set | Name the generator model and prompts; run BM25 to check for surface word overlap with the generator; report Kendall τ between system rankings on the synthetic and graded sets, with the number of discordant pairs |

## Drafting: novelty depends on counting fabricated facts

### Verbatim facts are standard document assembly with a new division of labour

Templates that keep a language model away from some of the content are an old idea in legal NLP. What is new in LawMate is which content it keeps the model away from:

- **CoLMQA** (IJCAI 2020, Ping An) had a language model write text containing slots, which a question-answering model then filled from a legal knowledge base ([IJCAI](https://www.ijcai.org/proceedings/2020/510)). This is the inverse of LawMate's split, where the facts come verbatim from the source and the legal slots are left to a human.
- **InLegalLLaMA** (University of Delhi and IBM Research India, **3 August 2024**) proposed retrieval-augmented petition drafting with the advocate in the loop. Its petitions have the same parts LawMate uses: statement of facts, legal grounds and relief. But its LLM still writes the facts, and nothing was implemented or evaluated ([CEUR](https://ceur-ws.org/Vol-3818/paper3.pdf)).
- **MASER** (NAACL Findings 2025) generates complaints from a dialogue plus a template ([ACL Anthology](https://aclanthology.org/2025.findings-naacl.365)).
- A hackathon app from about 2025 fills Indian bail, FIR, notice and petition templates with Python string formatting and no LLM at all ([Hugging Face](https://huggingface.co/spaces/A-I-C-A/verdicto-ml/blob/main/document_generator.py)).
- A July 2026 Korean system uses its LLM only for extraction, followed by deterministic steps and human verification ([arXiv 2607.19740](https://arxiv.org/abs/2607.19740)).

On the patent side, Briefpoint's **US12307210B2** (granted **20 May 2025**) claims an ML model that builds a document template and fills it with case-specific information drawn from case materials, and it names police reports among those materials. In that patent the model writes the facts into the fields, and nothing reserves the grounds for the user ([Google Patents](https://patents.google.com/patent/US12307210B2/en)).

Commercial drafting tools advertise speed and grounding in the matter file, not locked facts. CaseMine's AMICUS drafts "within seconds", Lexis+ Protégé generates "complete motions, briefs" from uploaded materials, and Thomson Reuters' tool produces "a full first draft" ([Bar & Bench](https://www.barandbench.com/news/casemine-amicus-draft-legal-documents); [LexisNexis](https://www.lexisnexis.com/en-us/products/lexis-plus-protege/legal-drafting.page); [Thomson Reuters](https://legal.thomsonreuters.com/en/legal/topics/legal-drafting-document-management)). The one independent evaluation of such vendors found their research tools hallucinating **17–33%** of the time ([Stanford](https://dho.stanford.edu/wp-content/uploads/Legal_RAG_Hallucinations.pdf)). One non-legal pipeline that inserted verbatim evidence into a template lost the verbatim property in practice under a length limit ([BioNLP 2025](https://aclanthology.org/2025.bionlp-share.8.pdf)).

**Rating: Incremental.** LawMate's specific split was not found anywhere: reviewed source facts go in verbatim, and the model is kept out of the grounds and relief. That split is defensible as a contribution only together with the measurement that motivates it.

### A three-mode fabrication count would be the paper's cleanest novel result

This is where LawMate could hold its clearest outright novelty, but it does not hold it yet. The building blocks all exist:

- Deroy et al. measured the precision of named entities and numbers against the source in summaries of Indian judgments ([Deroy et al.](https://arxiv.org/html/2306.01248v2)).
- Dantart (2026) defines a Fabricated Fact Rate ([Dantart](https://arxiv.org/abs/2601.15476)).
- LexAgentHallu includes a "Fact Fabrication" category of hallucination ([LexAgentHallu](https://arxiv.org/html/2609.09754v1)).
- VidhikDastaavej rated the factual accuracy of drafts from 1 to 10. Its fine-tuned 8B and 7B models **collapsed to 0**, which the authors attribute to small, imbalanced training data and possibly 4-bit quantization ([VidhikDastaavej](https://arxiv.org/html/2504.03486v1)).
- A JURIX 2025 study drafted legal letters from videos and reported factual inaccuracies ([JURIX 2025](https://arxiv.org/abs/2511.13772)).
- In medicine, a mitigation prompt cut how often models repeated a planted false detail only **from 66% to 44%** ([Omar et al.](https://pubmed.ncbi.nlm.nih.gov/40753316/)).

No study was found that drafts legal documents from a source document and counts the facts invented relative to that source across three modes: free generation, a strict facts-only prompt and a facts-preserving mode.

LawMate's current evidence is qualitative: an invented known accused, an invented absence of forced entry, and invented prior sightings. These fabrications are material, because each changes the accused's identity, an element of burglary, or the corroboration.

**Rating: Novel (narrow) once the count exists; today it is a supporting observation consistent with prior work.** The count needs:

- denominators for each document and mode;
- span checks by humans or by mechanical comparison, not by an LLM judge;
- a statement that the facts-preserving mode scores zero in its facts section by construction. The empirical contribution is therefore the counts under free generation and the strict prompt.

### Running an 8B model locally is common practice in 2026

By 2026, running a quantized 8B model locally for privacy is common open-source practice in Indian legal AI. One offline assistant for Indian courts runs Llama-3 8B at 4-bit precision through Ollama on a laptop with 16 GB of RAM and no GPU. It OCRs and translates Kannada, Hindi and Marathi FIR PDFs, and argues that sending FIRs to cloud APIs would breach confidentiality ([dev.to](https://dev.to/gangadharv444/i-built-an-offline-ai-for-indian-courts-heres-why-and-how-f9l)). Indian-legal models quantized to 4 bits for local use (GGUF Q4_K_M) are on Hugging Face ([NyayaSetu-Gemma4](https://huggingface.co/tanuj437/nyayasetu-gemma4)). Quecto-V1 (February 2026) runs an 8-bit Indian statutory model offline ([arXiv](https://arxiv.org/abs/2602.16640)). Lin and Cheng (February 2025) fine-tuned a drafting LLM for Chinese legal documents "locally, ensuring information privacy" ([DOI](https://doi.org/10.1007/s12626-025-00179-5)).

**Rating: Not novel.** Any policy support should be framed as an analogy, not a requirement. The Kerala High Court's July 2025 policy governs the district judiciary, not advocates, and bars AI use "to arrive at any findings, reliefs, orders or judgments" ([Bar & Bench](https://www.barandbench.com/news/in-a-first-kerala-high-court-issues-policy-for-use-of-ai-by-judges-says-no-ai-for-judgments)). The Supreme Court's draft regulations of 3 June 2026 limit AI to an assisting role ([The Week](https://www.theweek.in/news/india/2026/06/29/supreme-court-extends-consultation-on-ai-rules-for-courts-what-the-draft-proposes.amp.html)). Comparing 4-bit against 8-bit or full-precision versions of the model on the same FIRs would be new evidence. No study of quantization on a legal task was found, and 4-bit models are more easily led into false outputs by misleading prompts ([Fu et al.](https://preview.aclanthology.org/credits/2025.emnlp-main.1548)).

### Drafting from FIRs and the staged pipeline are novel only together

No evaluated precedent was found for drafting advocate-side documents from a police FIR. The conceptual ancestor is again PACIS 2010, which is prosecution-side and uses no LLM. Indian FIR projects mostly run the other way, turning a complainant's narration into an FIR: see the two "Smart FIR Drafting" papers (SciTePress 2025; IEEE AIMLA, 16 April 2026) ([DOI](https://doi.org/10.5220/0014542900005024); [DOI](https://doi.org/10.1109/aimla67915.2026.11522503)). Satark-AI (GitHub, about February 2025) finds similar cases among previous FIRs, drafts FIRs, charge sheets and affidavits, and retrieves similar judgments. It uses cloud LLMs and reports no evaluation ([GitHub](https://github.com/iamratinder/Satark-AI)). Neethi AI's abstract lists bail applications, FIR drafts and legal notices among its outputs without saying whether a draft starts from an FIR ([DOI](https://doi.org/10.1109/ICIICE69672.2026.11565303)). Nyay Sahayata proposes generating FIRs, RTI applications and affidavits in more than 22 languages; its acceptance figure is explicitly an estimate ([ITM](https://www.itm-conferences.org/10.1051/itmconf/20268101003)).

**Rating for drafting from Kannada FIRs: Novel in combination.** It drops to Incremental if any unread paper turns out to draft from an FIR.

The full staged pipeline is a crowded field as far as claims go:

- **LexCopilot** (IEEE ICACT, **September 2026**) drafts legal notices with "real-time case precedent search integrated with the Indian Kanoon legal database". It reports drafting time, not retrieval quality ([DOI](https://doi.org/10.1109/ICACT70625.2026.11748567)).
- **NyayaAI** (arXiv, **11 May 2026**) has sub-agents for case-law retrieval and drafting, with a reported retrieval precision of 74% ([arXiv](https://arxiv.org/abs/2605.10155)).
- **JuDGE** (2025) generates Chinese judgments from facts using retrieval over both statutes and past judgments ([arXiv](https://arxiv.org/abs/2503.14258)).
- **法信 2.0**, used in Chinese courts, automatically generates a four-part similar-case retrieval report inside judges' case-management systems. It is the only deployed system in any jurisdiction found with a published quality figure: 25 judges rated **8,698 of 11,068 pushed documents (78.59%)** as correct ([The Paper](https://m.thepaper.cn/baijiahao_9823349)).

No system chains a regional-language FIR through section weighting from neighbouring FIRs to precedents and then a draft, while evaluating each stage.

**Rating: Novel in combination; "first end-to-end system" is untenable.** Report and PDF export are engineering, not a contribution.

| Claim | Wording the paper can use | Wording to avoid | Checks owed before submission |
|---|---|---|---|
| D1 Facts-preserving mode | "A facts-preserving mode, in the tradition of slot-based legal generation (CoLMQA) and advocate-in-the-loop drafting (InLegalLLaMA), inserts reviewed FIR facts verbatim and leaves grounds and relief to the advocate." | "Hallucination-free"; "guarantees factual accuracy"; "novel template–LLM hybrid" | State that OCR and translation errors pass through unchanged; check that the facts section matches the reviewed text character for character; say which connecting text the model still writes |
| D2 Fabrication | Now: "A local 8B model fabricated material facts even under a facts-only prompt, consistent with findings that prompting reduces but does not remove fabrication." After the count: "To our knowledge, the first controlled count of fabricated facts in legal drafting from police FIRs, across free generation, strict prompting and a facts-preserving mode." | Generalising from a few examples; presenting the fabricated-fact metric as new (cite Deroy et al. and Dantart) | Run the three-mode count on the same FIRs, with denominators and classes of legal materiality; use human span checks; name the model, its quantization and the prompts |
| D3 Local model | "Runs locally, consistent with judicial guidance that discourages cloud tools and AI-determined reliefs (Kerala HC, 2025)." | "First offline Indian legal LLM"; "required by the Kerala High Court policy" | Name the base model and quantization; optionally compare 4-bit with 8-bit or full precision on the same FIRs |
| D4 and S1 Pipeline | "Unlike retrieval-plus-drafting assistants for Indian law (LexCopilot, NyayaAI) and FIR-side tools (NARIT AI, Satark-AI), LawMate starts from a Kannada FIR, infers sections from similar FIRs before retrieving English precedents, drafts with verbatim facts, and evaluates each stage." | "First end-to-end FIR-to-draft system"; "first to process Kannada FIRs"; PDF export as a contribution | Open LexCopilot, both Smart FIR Drafting papers, Neethi AI, Nyay Sahayata and the [Hugging Face bail-placeholder dataset](https://huggingface.co/datasets/SHASWATSINGH3101/bail_fir_para_placeholders_V4_train) |

## Ten checks before the paper can say "to our knowledge"

Every "not found" in this audit rests on databases that index Indian student work poorly:

- Crossref lacks most IEEE conference abstracts; VeriFIR, Legal Ease, LexCopilot and Neethi AI had none there.
- OpenAlex refused every query, and Semantic Scholar keyword searches were rate-limited.
- Google Scholar, IEEE Xplore and SpringerLink were not searched, although they are where Indian undergraduate IEEE and Springer papers are easiest to find.
- India's patent search system (InPASS), WIPO PATENTSCOPE, China's patent office (CNIPA) and the Shodhganga thesis repository were not searched either.

Several of the closest items were seen only as records or abstracts. The checks below are ordered by how much damage a bad result would do.

| # | Check | Claims protected | If the check turns something up |
|---|---|---|---|
| 1 | Google Scholar and IEEE Xplore: `"first information report" retrieval judgments`; `FIR "case law" retrieval India`; `Kannada legal retrieval`; `BNS section recommendation FIR precedents`; the MAIT paper's exact title | R1, R2, D4, S1 | An evaluated FIR-to-judgment paper would cut R1 to Novel in combination (Kannada, graded) |
| 2 | Full texts of Neethi AI, LexCopilot, Legal Ease and VeriFIR | R1, S1 | If any evaluates retrieval with FIR queries, drop "first evaluation" |
| 3 | Full text of Chen & Chi, PACIS 2010 | R1, D4 | If it evaluates retrieval of judgments from police documents, R1's "first" must specify "graded" and "Indian" |
| 4 | The MAIT paper's venue, peer-review status and test languages | R2 | If Kannada is in its test set, the Kannada claim falls to Incremental |
| 5 | Both Smart FIR Drafting papers, Nyay Sahayata, the Hugging Face bail dataset, JurisAI | D4 | If any drafts from an FIR, D4 becomes Incremental |
| 6 | InPASS title and abstract searches (`IPC section`, `BNS`, `FIR`, `police complaint`, `legal precedent`), PATENTSCOPE and CNIPA; read the claims of IN 202511038341 A | R3; patent route | More prior art for any filing; no effect on the paper's novelty |
| 7 | Re-check the FIRE 2026 and JURIX 2026 proceedings when they appear in December ([FIRE 2026](https://groups.google.com/g/fire-list/c/JOPgANaf6qk); [JURIX 2026](https://jurix.nl/?p=705)), the Punjagutta "AI police station" pilot due in early December ([Telangana Today](https://telanganatoday.com/punjagutta-police-station-gets-ai-upgrade-31aa68e2)), and any Karnataka police committee report | R1, R2 | A paper or system from the same month would need citing |
| 8 | Open the items seen only in search snippets before citing them: MeSH kNN indexing, CLEF-IP filtering by IPC code, STCALIR, MASER's failure counts, BioNLP 2025 | R3, E3, D1 | Citation accuracy |
| 9 | Settle in writing who graded relevance and who wrote the synthetic FIRs (models, versions, reviewers, dates, changes) | E2, E3 | IEEE calls falsification of "any aspect of an article" unacceptable, and misrepresenting data triggers an investigation ([IEEE PSPB manual](https://pspb.ieee.org/images/files/files/opsmanual.pdf)) |
| 10 | Add the evidence that raises ratings: the three-mode fabrication count; translate-then-retrieve, BM25 and BGE-M3 baselines; nDCG within the same offence and section-recovery F1; the AILA anchor; Kendall τ and the BM25 overlap check on the synthetic set | D2, R2, R3, E1, E3 | Without these, D2 stays an observation and R3 and E1 rest on comparisons between LawMate's own variants |

## Verdict: a new task, measured, built from known parts

**Overall rating: Novel in combination.** LawMate introduces no new ranking principle, learning method, evaluation design or drafting architecture. Each has a dated precedent: the 2015 Gridsum patent, CN117149999B, GLIER, COLIEE's learned rankers, SPECTRA, CoLMQA and Briefpoint. What is new is the following:

- **The task**: Kannada police FIRs as queries, ranked English judgments as results, with graded relevance.
- **The information path**: statute evidence drawn from a separate FIR corpus in the query's language, which carries the query across the language gap.
- **The perturbation protocol**: testing with some sections missing and some wrong.
- **The fabrication count**, if it is run.

That is a respectable contribution for an applied legal-IR paper. It is stronger than the many Indian systems published in 2026 precisely because none of them publishes an evaluation.

Novelty for a patent is weaker than novelty for a paper:

- Neighbour voting has been claimed in a patent since 2015.
- Statute-plus-text fusion has granted Chinese patents, one of them co-owned by the courts' IT centre.
- Filling a drafting template with case facts is granted to Briefpoint.
- An Indian application covers IPC recommendation from OCR'd police complaints.

A filing would have to rest on the combination. It would also run into India's section 3(k) exclusion of algorithms "per se" unless it shows a technical effect ([Intepat](https://www.intepat.com/blog/intellectual-property-law-for-artificial-intelligence)).

A contributions paragraph that survives this audit, with the bracket filled from the documented assessor record:

> To our knowledge, this is the first study to formulate and evaluate the retrieval of court judgments with police First Information Reports as queries, and the first legal retrieval evaluation with Kannada-language queries. Systems that connect FIRs to judgments now exist. Gujarat Police's NARIT AI generates guidance from an uploaded FIR using narcotics judgments, and Neethi AI and JurisMate pair police-facing tools with judgment retrieval, but none reports a ranked-retrieval evaluation. Bangwal et al. evaluate queries in other Indian languages against English cases, without police documents. Our ranking components are established. Scoring statutes by how often they recur among similar cases dates to 2015 patent literature and to IL-PCSR, and combining statute and text evidence, by convex fusion or a learned reranker, follows GLIER and COLIEE practice. What we add is the source of the statute evidence: a separate corpus of 1,725 Kannada FIRs, searched in the query's own language, whose nearest neighbours' sections act as language-independent identifiers that carry the query to 4,210 English judgments. We evaluate this on 30 synthetic Kannada FIRs with relevance graded 0–3 by [assessor chain as documented]. The evaluation includes a robustness protocol not found in prior statute-aware rankers, in which about half of each FIR's sections are hidden or, for six FIRs, wrong. In exploratory development runs, a learned reranker selected by nested cross-validation raises P@5 from 0.660 to 0.800. A controlled synthetic benchmark of 298 generated FIRs and 1,788 generated case summaries, following the diagnostic approach of SPECTRA, isolates offence-type filtering (P@5 0.969). Finally, we report that a local 8B legal model fabricated material facts when drafting from FIRs, even under a facts-only prompt, and we adopt a facts-preserving mode that inserts reviewed facts verbatim and leaves grounds and relief to the advocate. [Add once run: We count fabricated facts across free generation, strict prompting and this mode on the same FIRs, which to our knowledge no prior legal drafting study has done.]

## Conclusion

This audit reverses the usual intuition about where an applied system's novelty lies. LawMate is least novel in the engineering that took most of the effort: OCR of Kannada FIRs with broken font encodings, act-aware keys, and 87 reranker configurations per fold. It could be most novel in its cheapest remaining experiment, which is counting the invented facts in drafts the team can generate from FIRs it already has. That experiment is also the only claim that does not depend on the contested relevance grades.

The timing matters in a specific way. Indian papers have been filling the space of "FIR plus judgments plus drafting" systems at roughly one every six weeks through 2026, all without evaluation. Claims about systems lose value with every conference cycle, while claims about evaluation gain it. A LawMate paper that leads with measured findings, names Neethi AI, NARIT AI, the MAIT paper, Gridsum and SPECTRA, and limits "first" to what it measured will survive a reviewer who knows the field. A paper that leads with the pipeline will not.
