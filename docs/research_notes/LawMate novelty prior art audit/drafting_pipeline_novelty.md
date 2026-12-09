# Prior-art audit: LawMate's drafting-side and end-to-end novelty claims (as of 18 November 2026)

Scope: academic papers, preprints, theses and open-source projects only. Patents and commercial products are covered by another researcher; deployed police tools are mentioned only where earlier notes already cover them. This audit avoids repeating items already documented in `LawMate related work retrieval drafting/legal_drafting.md`, `hallucination_grounding.md`, `LawMate novelty and publication readiness/systems_patents_llm.md` and `LawMate publishability with 4210 results/novelty_update.md`. Those items are cited by name only, as "(earlier notes)".

Evidence tags:
- **[opened]**: the page or PDF text was read.
- **[abstract]**: only the abstract or landing page was read.
- **[search summary]**: the claim comes from a search-engine summary and was not verified in the source.
- **[record only]**: only bibliographic metadata (Crossref) was seen.

---

## Claim 1: Facts-preserving drafting (user-reviewed facts inserted verbatim; legal grounds and relief left as fields for the advocate). Is there constrained, extractive or slot-filling legal drafting that guarantees fact preservation?

### Takeaway
Hybrids of templates or slots with an LLM, and advocate-in-the-loop template drafting, are established ideas. The closest are:
- **CoLMQA** (IJCAI 2020): the language model writes text with slots, and a QA model fills them from a legal knowledge base.
- **InLegalLLaMA** (2024): an Indian proposal for template-based, advocate-in-the-loop RAG petition drafting, never evaluated.
- **MASER** (NAACL Findings 2025): complaint generation from dialogue plus a template.
- **Pure string-format templates** for bail applications and legal notices, which already exist in Indian hackathon code.

No published system was found that does all of the following together:
- inserts *source* facts *verbatim after user review*;
- deliberately keeps the model out of the legal grounds and relief;
- adopts this design because of a measured failure of a free-generating legal LLM.

No legal work claims a fact-preservation *guarantee*. The closest non-legal "verbatim evidence in a template" pipeline (BioNLP 2025) reports that its verbatim property broke in practice.

**Rating: Incremental.** The mechanism is classic document assembly combined with LLM drafting. LawMate's specific split of responsibilities is unreported, but it is defensible as a contribution only together with the measurement in Claim 5.

### Cited Findings
**Slot-filling and template-plus-LLM legal generation**
- **CoLMQA.** Huang, Liao, Xie, Qian, Zhuang, Wang & Xiao, "Generating Reasonable Legal Text through the Combination of Language Modeling and Question Answering", IJCAI-20, pp. 3687–3693, DOI 10.24963/ijcai.2020/510; first affiliation Ping An Technology.
  - Splits legal text generation into (1) language-model generation of text with slots and (2) slot filling by a QA component over a legal knowledge base.
  - Tested on Chinese judicial documents, with 7 slot types for values that need reasoning. Reported to beat pure language modelling.
  - Sources: [IJCAI](https://www.ijcai.org/proceedings/2020/510); [PDF](https://www.ijcai.org/proceedings/2020/0510.pdf) [search summary].
  - Difference from LawMate: the *model* fills the slots, including legal values. In LawMate the facts come verbatim from the reviewed source and the legal slots are left blank for a human, which is the inverse division of labour.
- **InLegalLLaMA.** Ghosh, Verma, Ganesan, Bindal, Kumar & Bhatnagar (University of Delhi; IBM Research India), "InLegalLLaMA: Indian Legal Knowledge Enhanced Large Language Model", First OpenKG Workshop, 3 Aug 2024, Jeju; CEUR-WS Vol-3818.
  - Section 4 proposes a "RAG-based framework for petition drafting" that "relies on the inputs of a trained advocate… and employs a human-in-the-loop approach", in four stages:
    1. Template selection: candidate templates are retrieved and the advocate picks one.
    2. Content generation: framed as parallel multi-hop QA over case details, with "rules of thumb" so that "the model only uses the relevant details".
    3. Refinement: a human accepts or rejects each refinement.
    4. Draft evaluation: LLM-judge plus human review.
  - It lists the petition parts as statement of facts, legal grounds and relevant laws, and relief sought.
  - It is a **proposal only**, with no implementation or results for drafting.
  - Source: [CEUR PDF](https://ceur-ws.org/Vol-3818/paper3.pdf) [opened].
  - Difference: the LLM still writes the facts, nothing guarantees verbatim preservation, and nothing is evaluated.
- **MASER.** Yue et al. (Fudan DISC), "Multi-Agent Simulator Drives Language Models for Legal Intensive Interaction", Findings of NAACL 2025, pp. 6552–6585; arXiv 2502.06882.
  - A lawyer agent gathers facts from a client agent through dialogue. The complaint is then generated from the dialogue history plus a complaint (indictment) template.
  - The paper reportedly notes that the generation step sometimes produced wrong complaint content and did not follow the template.
  - Sources: [ACL Anthology](https://aclanthology.org/2025.findings-naacl.365); [arXiv](https://arxiv.org/abs/2502.06882v1); [code](https://github.com/FudanDISC/MASER) [search summary].
  - Difference: the template is a prompt-side guide, not a deterministic insertion, so the facts are still generated.
- **Dallma.** "Semi-Structured Legal Reasoning and Drafting with Large Language Models", GenLaw workshop at ICML 2024. Encodes legal reasoning as linked template steps. The LLM may only choose from a list of valid legal issues, and each step's output is validated — [GenLaw PDF](https://blog.genlaw.org/pdfs/genlaw_icml2024/58.pdf) [search summary; authors not retrieved]. Difference: it constrains the *legal* reasoning, not fact preservation.
- **"Human Centered AI for Indian Legal Text Analytics"** (arXiv 2403.10944, Mar 2024). Treats petition drafting as a human-centred task in which the system *asks the petitioner questions* to obtain missing details, targeting the Supreme Court writ-petition format — [arXiv](https://arxiv.org/html/2403.10944v1) [search summary; author list not verified].
- **Verdicto / "LexAI" document generator** (Hugging Face Space `A-I-C-A/verdicto-ml`, `document_generator.py`, commit 922edf7, "about 1 year ago", i.e. around late 2025).
  - Four templates: bail application, FIR/complaint, legal notice and petition.
  - Filled with Python `str.format()` from user fields, falling back to bracketed placeholders such as `[APPLICANT NAME]`. Bail grounds are assembled from boolean flags and fixed sentences.
  - **No LLM** and no retrieval; sections are hard-coded defaults (e.g. 439 CrPC). Self-described as a "Quick MVP for hackathon demo".
  - Source: [HF Space](https://huggingface.co/spaces/A-I-C-A/verdicto-ml/blob/main/document_generator.py) [opened].
  - Difference: deterministic but with no LLM at all and no source document. It shows that pure-template Indian bail and notice drafting exists in open code.
- **Korean summary-proceedings pipeline.** Yeonseok Lee, "Neuro-Symbolic AI for Korean Criminal Law: Sentencing Prediction and Document Drafting", arXiv 2607.19740, 22 Jul 2026.
  - The LLM is used *only for semantic extraction*. Calculations go to an SMT solver, with a human-in-the-loop verification scheme, for high-volume minor offences such as drunk driving.
  - Source: [arXiv](https://arxiv.org/abs/2607.19740) [abstract].
  - A search summary adds that extracted facts go into a JSON schema linked to source text and are checked by a human. This is not visible in the abstract.
  - This is the closest 2026 analogue in spirit (LLM restricted to extraction; deterministic downstream), but for prosecution drafting and sentencing arithmetic, not facts-verbatim pleadings.
- **VidhikDastaavej / MAW** (earlier notes): section titles are editable by the user, then the LLM writes each section. Expert-rated factual accuracy rose from 5.93 to 8.07, but "MAW sometimes added clauses nobody asked for and did not eliminate hallucination" — [arXiv 2504.03486](https://arxiv.org/html/2504.03486v1).

**Non-legal "verbatim evidence plus template" designs (closest guarantee-style prior art)**
- **BioNLP 2025 shared-task system.** An LLM drafts a question-specific template and extracted evidence sentences are inserted unchanged. A 75-word limit forced summarization, so "the strictly verbatim property was not always kept", and the authors call for explicit checks on template factuality — [ACL Anthology](https://aclanthology.org/2025.bionlp-share.8.pdf) [search summary].
- **VerbatimRAG** (Hugging Face blog). The model selects exact source spans instead of generating, trading flexibility for precision. Legal citations are named as a target use — [HF blog](https://huggingface.co/blog/adaamko/verbatimrag) [search summary].
- **"Language Models as Interfaces, Not Oracles: A Hybrid LLM-ML System for Pediatric Appendicitis"** (arXiv 2606.19183). Structured data is rendered by a template, then an LLM rewrites it for fluency under a "preserve all facts and numbers" instruction — [arXiv](https://arxiv.org/pdf/2606.19183) [search summary]. Contrast with LawMate: LawMate does *not* let the model rewrite the facts.
- **"LLM Based Multi-Agent Generation of Semi-structured Documents from Semantic Templates in the Public Administration Domain"** (arXiv 2402.14871) — [arXiv](https://arxiv.org/pdf/2402.14871) [title only].
- **Practitioner guidance.** A non-academic article recommends "constraint-based templating" in which the LLM only pre-fills fields from source documents, with attorney verification flags and a diff review gate — [theneuralbase.com](https://theneuralbase.com/ai-for-legal/learn/advanced/template-construction/) [search summary]. The idea that a merge template "can't invent facts" is folk wisdom in practice.

### Inferences
- Rating **Incremental**. Each element has precedent:
  - slots plus LLM (CoLMQA);
  - an advocate selecting the template and supplying legal input (InLegalLLaMA proposal);
  - template-guided complaints (MASER);
  - pure templates for bail and notice (Verdicto);
  - LLM restricted to extraction with deterministic downstream steps (Korean neuro-symbolic 2026).
- What appears unreported is the **specific allocation**:
  - (a) the facts are the *user-reviewed source text*, inserted verbatim with no model rewrite;
  - (b) the model is barred from grounds and relief, which are left as advocate fields;
  - (c) the design is justified by a measured failure (Claim 5).
- Suggested wording: "We adopt a facts-preserving drafting mode, a template-plus-LLM design in the tradition of slot-based legal generation (Huang et al. 2020) and advocate-in-the-loop petition drafting (Ghosh et al. 2024), in which reviewed FIR facts are inserted verbatim and legal grounds and relief are left to the advocate."
- Do **not** claim "hallucination-free" or a "guarantee". The nearest verbatim pipeline (BioNLP 2025) lost its verbatim property in practice. LawMate's guarantee holds only for the facts block and only if the reviewed text is correct. OCR and translation errors pass through unchanged.

### Gaps
- Full texts of Dallma, MASER (the failure counts) and the BioNLP 2025 system were not opened, so author lists and figures are from summaries.
- I found no legal paper that formally verifies fact preservation, e.g. by string-identity checks of facts between source and draft.
- Google Scholar was not queried directly; CNKI and Chinese-language "文书生成 模板 填充" literature was not searched.

---

## Claim 2: Drafting from police FIRs (FIR → complaint, petition, bail application or legal notice), especially from Indian-language FIRs translated to English

### Takeaway
Two flows are common in 2025–2026 Indian work and open-source code, and neither is LawMate's:
- **Narration → FIR**, i.e. FIR drafting for police (IntelliVision; the "Smart FIR Drafting" IEEE and SciTePress papers).
- **FIR → section suggestion.**

The idea of drafting a legal document from a *police report* plus retrieved precedent dates back at least to **PACIS 2010** (Taiwan: police investigation document → most similar judgment → indictment draft). That is prosecution-side and has no LLM.

**Satark-AI** (GitHub, around Feb 2025) analyses previous FIRs for similar cases and drafts documents (FIRs, charge sheets, affidavits) with similar-judgment retrieval, using cloud LLMs and reporting no evaluation.

No published, evaluated work was found that drafts advocate-side documents (complaint, petition, bail application, legal notice) *from an FIR*, and none from Kannada or other Indic FIRs translated to English.

**Rating: Novel in combination**, hedged with "to our knowledge".

### Cited Findings
**Police document → legal draft (closest conceptual prior art)**
- **Chen & Chi (PACIS 2010).** Chuan-hsi Chen & Jeffery Y. P. Chi (National Chengchi University), "Use Text Mining Approach to Generate the Draft of Indictment for Prosecutor", PACIS 2010, paper 23.
  - For simple cases (drug abuse, public danger, larceny, fraud), the police investigation document is compared with past court judgments by cosine similarity. The most similar judgment is used to help draft the indictment.
  - The abstract reports no evaluation.
  - Source: [AIS eLibrary](https://aisel.aisnet.org/pacis2010/23) [abstract].
- **Korean neuro-symbolic summary proceedings** (arXiv 2607.19740, Jul 2026): prosecution-side drafting for minor traffic offences, with LLM extraction and a human in the loop — [arXiv](https://arxiv.org/abs/2607.19740) [abstract].

**Indian FIR-side projects (opposite or adjacent direction)**
- **"AI-Powered Legal Assistant for Smart FIR Drafting"** — Mathivanan P., Mohanapriya D., Aravind B., Gokul V., Krishna L., Tamizhvanan S.; Proc. 1st Int. Conf. on Computational and Cognitive Systems Science (SciTePress), 2025 — [DOI 10.5220/0014542900005024](https://doi.org/10.5220/0014542900005024) [record only].
- **"AI-Enabled Smart FIR Drafting and Legal Validation System"** — same author group; IEEE AIMLA 2026, 16 Apr 2026 — [DOI 10.1109/aimla67915.2026.11522503](https://doi.org/10.1109/aimla67915.2026.11522503) [record only].
  - Both titles indicate FIR drafting (narration → FIR), not FIR → advocate documents.
- **Earlier notes (not repeated):** IntelliVision (IRE Journals, Oct 2026), JurisMate (IJEMR, Apr 2026), the PhilArchive "AI Legal Assistant for Law Enforcement", and the Crossref record "An NLP Framework for Automated Legal Complaint & FIR Generation" (IEEE ICDSBS, May 2026).
- **Satark-AI** (GitHub `iamratinder/Satark-AI`; 96 commits; screenshots dated 2025-02-22).
  - Module "Vivad Mitra" analyses previous FIRs to find similar cases and predict outcomes.
  - Module "Kanoon Patr" drafts FIRs, charge sheets, affidavits and case summaries, retrieves similar judgments, and outputs in English, Hindi and regional languages.
  - Module "Nyay Darpan" retrieves case law and statutes.
  - The stack lists Gemini, OpenAI, Groq and LangChain, i.e. cloud models. No evaluation.
  - Source: [GitHub](https://github.com/iamratinder/Satark-AI) [opened README].
  - Difference: police-side documents; no complaint, petition or bail drafting from an FIR is described; no section weighting; cloud-based; not evaluated.
- **Bail-application drafting data (unverified).** A Hugging Face dataset `SHASWATSINGH3101/bail_fir_para_placeholders_V4_train` / `_test` has a name suggesting FIR-paragraph bail-application text with placeholders — [HF](https://huggingface.co/datasets/SHASWATSINGH3101/bail_fir_para_placeholders_V4_train) [search result only; the fetch returned HTTP 401, so contents are unknown].
- **IndianBailJudgments-1200** (arXiv 2507.02506) notes that prototypes could "auto-fill bail application templates" — [arXiv](https://arxiv.org/pdf/2507.02506) [search summary].
- **IBPS** (arXiv 2508.07592, Aug 2025) generates bail-outcome *rationales* with RAG over statutes from 150,430 HC bail judgments. It does not draft applications — [arXiv](https://arxiv.org/html/2508.07592) [search summary].

**Indian-language FIR handling**
- **Offline Indian-courts assistant.** dev.to post by "gangadharv444", dated "Apr 26" with no year; repo `gangadharv444/smart-court-assistant-`, MIT licence.
  - Ingests FIR PDFs with **OCR for Kannada, Hindi and Marathi and English translation**.
  - Extracts timelines, detects contradictions across multiple FIRs, and maps IPC→BNS through a hard-coded dictionary of about 300 entries.
  - **No document drafting and no precedent retrieval.** No accuracy figures, only 43 unit tests.
  - Source: [DEV Community](https://dev.to/gangadharv444/i-built-an-offline-ai-for-indian-courts-heres-why-and-how-f9l) [opened].
- **"Nyay Sahayata" / Nyay-Sahayak** (ITM Web of Conferences vol. 81, art. 01003, 2026).
  - A *proposed* multilingual legal-aid platform generating FIRs, RTIs and affidavits in 22+ languages with RAG, IndicBERT and IndicTrans2.
  - Its "95.2% acceptance" figure is explicitly an *estimate*.
  - Source: [ITM Conferences](https://www.itm-conferences.org/10.1051/itmconf/20268101003) [search summary; HTTP 403 on fetch].
- **Marathi handwritten legal documents.** OCR plus vision-language-model translation of FIRs, charge sheets and witness statements (arXiv preprint "Seeing Justice Clearly…", reported via a news aggregator) — [TechJack summary](https://techjacksolutions.com/news/seeing-justice-clearly-handwritten-legal-document-translation-with-ocr-and-vision-language-models-ai-updates-on-arxiv-org/) [search summary; arXiv ID not retrieved].
- **NyayaSetu-Gemma4** (HF `tanuj437/nyayasetu-gemma4`). Gemma-4-26B-A4B LoRA aimed at "FIR understanding" and "legal notice explanation" in Hinglish and English. No drafting, no evaluation — [HF](https://huggingface.co/tanuj437/nyayasetu-gemma4) [opened].
- **KSP Datathon 2024 "FIR Redactor".** An LLM finds personal identifiers in English and Kannada FIRs for redaction — [GitHub](https://github.com/raju-2003/KSP-DATATHON-24/blob/main/README.md) [search summary].

### Inferences
- Rating **Novel in combination**:
  - *Input* (police FIR) and *output* (legal drafts) each have precedent: PACIS 2010 for police document → indictment; Indian FIR tools; VidhikDastaavej and MASER for drafting.
  - What remains unreported in academic literature: an evaluated pipeline from a **(translated) Indian police FIR to advocate-side documents** (complaint, petition, bail application, legal notice).
- The Kannada angle is pre-empted at the *tool* level: an offline open-source assistant OCRs and translates Kannada FIR PDFs. It is not pre-empted at the *drafting* or *evaluation* level. LawMate should not claim "first to process Kannada FIRs". The safe scope is "first evaluated drafting from Kannada FIRs translated to English, to our knowledge".
- PACIS 2010 should be cited as the earliest "police report → similar judgment → draft" precedent. Reviewers from IR or AI-and-law may know it, and citing it pre-empts the objection "this is old".

### Gaps
- The Smart FIR Drafting papers (SciTePress 2025, IEEE AIMLA 2026), Nyay Sahayata and the HF bail dataset could not be read (no abstract, or 401/403). If any drafts *from* an FIR rather than *to* one, the rating would drop to Incremental. **A human should open these before submission.**
- Theses (Shodhganga) and IEEE Xplore full-text search were not run.

---

## Claim 3: Local/offline quantized legal LLMs (7–8B, 4-bit, Ollama/llama.cpp) for Indian legal drafting, motivated by privacy and court guidance (e.g. the Kerala HC policy)

### Takeaway
Not novel as a contribution:
- Several open-source Indian legal assistants run 4-bit Llama-3-8B or Mistral through Ollama fully offline, citing confidentiality. One ingests Kannada FIR PDFs.
- Indian-legal 8B GGUF Q4_K_M fine-tunes are on Hugging Face.
- Quecto-V1 (Feb 2026) studies 8-bit GGUF on-device Indian legal retrieval.
- A 2025 journal paper (Lin & Cheng) fine-tunes an LLM *locally for privacy* to draft Chinese legal documents.

What is thin is *evaluation* of a local quantized model on Indian *drafting*. VidhikDastaavej (earlier notes) is the only one, and its 4-bit fine-tunes collapsed.

**Rating: Not novel** for the deployment choice. An evaluated failure analysis of a local 8B drafting model is a supporting finding, not a novelty.

### Cited Findings
- **Offline Indian-courts assistant** (dev.to, gangadharv444; repo `smart-court-assistant-`).
  - Llama-3 8B **Q4 (4.7 GB) via Ollama, CPU-only** on a Ryzen 5 with 16 GB RAM, plus ChromaDB, all-MiniLM and LangChain. About 15–25 s per query.
  - Argues that sending FIR data to cloud APIs would breach judicial confidentiality.
  - Does not mention the Kerala HC policy. No drafting.
  - Source: [DEV Community](https://dev.to/gangadharv444/i-built-an-offline-ai-for-indian-courts-heres-why-and-how-f9l) [opened].
- **"Nyaya-LLM"**: "offline-first, open-source legal assistant that uses 4-bit quantized Llama-3/Mistral models via Ollama", for 8–16 GB RAM laptops — [ecosyste.ms listing](https://science.ecosyste.ms/projects/96349) [search summary; HTTP 403 on fetch].
- **LexTransition-AI** (`samarjeet818/LexTransition-AI`): "open-source, offline-first legal assistant" with an IPC→BNS mapper and keyword fact-check over PDFs — [GitHub](https://github.com/samarjeet818/LexTransition-AI) [search summary via a mirror; not opened].
- **ai-indian-law** (`daslearning-org`): Ollama llama3.2 plus mxbai-embed-large Q&A — [ecosyste.ms](https://awesome.ecosyste.ms/projects/github.com%2Fdaslearning-org%2Fai-indian-law) [search summary].
- **Indian-Legal-Rag-Assistant** (`rakshit-verma1`): InLegalBERT plus FAISS. Its default Ollama model is the *cloud-routed* `gpt-oss:120b-cloud`, so it is not offline as configured — [GitHub](https://github.com/rakshit-verma1/Indian-Legal-Rag-Assistant) [search summary].
- **Hugging Face Indian-legal GGUF models**:
  - `varma007ut/Indian_Legal_Assitant` (8.03B, GGUF, LLaMA architecture) — [HF](https://huggingface.co/varma007ut/Indian_Legal_Assitant)
  - `invincibleambuj/Ambuj-Tripathi-Llama-8B-LoRA` (QLoRA on Llama-3.1-8B-Instruct, GGUF Q4_K_M "for Ollama and llama.cpp") — [Featherless](https://featherless.ai/models/invincibleambuj/Ambuj-Tripathi-Llama-8B-LoRA)
  - `GSMS-B/Indian-Legal-Llama-3.2-3B` — [HF](https://huggingface.co/GSMS-B/Indian-Legal-Llama-3.2-3B)
  - All three: [search summary]; no drafting evaluations seen.
- **NyayaSetu-Gemma4**: "privacy-first", GGUF Q4_K_M "for llama.cpp, Ollama, and offline use"; 26B-A4B base; no evaluation; 7 downloads in the last month — [HF](https://huggingface.co/tanuj437/nyayasetu-gemma4) [opened].
- **Quecto-V1** (re-checked). Subrit Dikshit, arXiv 2602.16640, 18 Feb 2026. A 124M GPT-2-style model trained from scratch on IPC, CrPC and the Constitution; 8-bit GGUF under 150 MB; offline on consumer CPUs; about 3.5% accuracy loss from quantization. Statutory retrieval only, no drafting — [arXiv](https://arxiv.org/abs/2602.16640) [abstract].
- **Lin & Cheng 2025.** Chun-Hsien Lin & Pu-Jen Cheng, "Assisting Drafting of Chinese Legal Documents Using Fine-Tuned Pre-trained Large Language Models", *The Review of Socionetwork Strategies*, 22 Feb 2025.
  - Fine-tunes on unannotated public Chinese legal documents to generate draft content. "This was performed locally, ensuring information privacy and improving security."
  - Proposes an objective evaluation method for drafts.
  - Source: [DOI 10.1007/s12626-025-00179-5](https://doi.org/10.1007/s12626-025-00179-5) [Crossref abstract].
  - This is the closest *peer-reviewed* precedent for "local legal LLM for drafting, motivated by privacy".
- **Kerala HC policy** (earlier notes), July 2025, "Policy Regarding Use of Artificial Intelligence Tools in District Judiciary".
  - Applies to judges, staff, interns and law clerks. It says cloud tools such as ChatGPT and DeepSeek are to be avoided and bars AI "to arrive at any findings, reliefs, orders or judgments".
  - It does not regulate advocates.
  - Source: [Bar & Bench](https://www.barandbench.com/news/in-a-first-kerala-high-court-issues-policy-for-use-of-ai-by-judges-says-no-ai-for-judgments).
- **Joshi, "Mercy v. Mankind: Artificial Intelligence, Legal Drafting, and the Crisis of Judicial Integrity in India"** (SSRN, 2026).
  - Places AI-assisted drafting risk, starting from a Feb 2026 SC petition that cited a non-existent case, within "the Kerala High Court's AI Policy of July 2025 and the Supreme Court's White Paper on AI and the Judiciary".
  - Source: [DOI 10.2139/ssrn.7007081](https://doi.org/10.2139/ssrn.7007081) [Crossref abstract].
  - A citable secondary source linking the Kerala policy to *drafting* risk.

### Inferences
- Rating **Not novel**. At hobbyist and open-source level, "local Q4 Llama-3-8B via Ollama for Indian legal work, because FIR or case data is confidential" was already published in 2026, including Kannada OCR. Peer-reviewed local, privacy-motivated legal drafting exists (Lin & Cheng 2025, Chinese).
- LawMate can still *report*, as evidence rather than novelty, that a local 4-bit 8B legal model fabricated facts. This fits VidhikDastaavej's collapse of 4-bit fine-tunes.
- Motivating the design with the Kerala HC policy is an **analogy**: that policy governs the district judiciary, not advocates. The paper should say "consistent with judicial guidance discouraging cloud tools and AI-determined reliefs (Kerala HC, 2025)" rather than "required by".

### Gaps
- No peer-reviewed comparison of the same legal model at Q4 versus FP16 on *drafting* was found (unchanged from earlier notes).
- The year of the dev.to post is not shown. dev.to omits the year for current-year posts, so it is probably 26 Apr 2026, but this is an inference.
- The Nyaya-LLM and LexTransition-AI repos were not opened.

---

## Claim 4: Integrated end-to-end pipeline (Indian-language FIR → similar FIRs → weighted sections → precedent judgments → draft document, with report/PDF export). Has any system combined precedent retrieval with drafting from an FIR? Which RAG systems retrieve precedents or statutes and then draft?

### Takeaway
"Retrieve statutes and precedents, then draft" is well established:
- **JuDGE** (Tsinghua, 2025): multi-source RAG over statutes and past judgments to generate full judgments from facts.
- **LegalCheck** (2026): RAG drafting of municipal advice letters.
- **MAW / VidhikDastaavej**: a retrieval ablation shows retrieval matters.
- **InLegalLLaMA's RAG petition framework** (2024).
- **PACIS 2010**: police document → similar judgment → indictment draft.

Several 2025–2026 Indian systems combine **precedent retrieval with drafting**:
- **LexCopilot**, IEEE ICACT, Sep 2026: "Automated Legal Notice Drafting and Case Precedent Retrieval in the Indian Legal Domain".
- **NyayaAI**, arXiv May 2026: case-law retrieval and drafting sub-agents.
- **Satark-AI**, GitHub: similar-FIR analysis, drafting and similar-judgment retrieval.
- On the FIR side, the earlier notes add NARIT AI (deployed) and JurisMate.

No system was found that chains **Indic-language FIR → FIR-to-FIR neighbour section weighting → precedent retrieval → advocate draft**, and none evaluates each stage.

**Rating: Novel in combination.** An unqualified "first end-to-end system" claim is **untenable**.

### Cited Findings
**Indian systems combining retrieval and drafting (2025–2026)**
- **LexCopilot.** Kirti Wanjale, Ameya Badge, Aditi Badkas, Mohit Badgujar, Ayush Singh & Avinash Raut, "LexCopilot: An AI-Powered Platform for Automated Legal Notice Drafting and Case Precedent Retrieval in the Indian Legal Domain", 2026 Int. Conf. on Advanced Computing Technologies (ICACT), Sep 2026 — [DOI 10.1109/icact70625.2026.11748567](https://doi.org/10.1109/icact70625.2026.11748567) [record only; no abstract in Crossref; a web search found no other description].
  - This is the **closest IEEE paper** to LawMate's retrieval-plus-drafting combination.
  - Unknown: whether its input is an FIR, whether it predicts sections, its languages, its model, and its evaluation.
- **NyayaAI.** Deepanshu, Divi Saxena, Deepali Rana, Ayesha Varshney & Sahinur Rahman Laskar, "NyayaAI: An AI-Powered Legal Assistant Using Multi-Agent Architecture and Retrieval-Augmented Generation", arXiv 2605.10155, 11 May 2026.
  - A Mastra-orchestrated main agent with sub-agents for legal research, summarization, **case-law retrieval and drafting**, plus a compliance module.
  - Reported figures: domain classification precision 70%, RAG retrieval precision 74%, overall response accuracy 72%. Code on GitHub.
  - No FIR input, Indic input or section prediction is mentioned.
  - Source: [arXiv](https://arxiv.org/abs/2605.10155) [abstract].
- **Satark-AI** (GitHub, around Feb 2025): FIR similar-case analysis, drafting and similar-judgment retrieval, with cloud LLMs and no evaluation — [GitHub](https://github.com/iamratinder/Satark-AI) [opened README].
- **Domain-Partitioned Hybrid RAG for Legal Reasoning: Toward Modular and Explainable Legal AI for India.** Goel, Kumar, Agrawal, Poddar, Narang & Kumar; arXiv 2602.23371, submitted 23 Dec 2025.
  - Separate RAG pipelines for SC case law, statutes and constitution, and IPC, plus a Neo4j knowledge graph.
  - 70% versus 37.5% pass rate (hybrid vs RAG-only) on 40 synthetic questions, judged by an LLM.
  - Q&A, no drafting, no FIR.
  - Source: [arXiv](https://arxiv.org/abs/2602.23371) [abstract].
- **LexScanCite** (IEEE PuneCon 2025, 12–14 Dec 2025). Incident → IPC sections via Gemini, InLegal-SBERT and FAISS, plus summarization, Q&A and document comparison. No drafting — [IEEE Xplore](https://ieeexplore.ieee.org/abstract/document/11378938/) [search summary; a second search could not confirm the name or venue].
- **Falkor-IRAC: Graph-Constrained Generation for Verified Legal Reasoning in Indian Judicial AI** (arXiv 2605.14665) — [arXiv](https://arxiv.org/pdf/2605.14665) [title only].
- **InLegalLLaMA's RAG petition-drafting framework** (2024, proposal only; see Claim 1) — [CEUR](https://ceur-ws.org/Vol-3818/paper3.pdf) [opened].
- **Earlier notes, FIR plus retrieval (not repeated):**
  - NARIT AI: Gujarat Police, Apr 2026. An FIR is uploaded and the tool generates a RAG-grounded investigation plan and draft rebuttals from HC/SC NDPS judgments. Deployed; no metrics.
  - JurisMate: FIR + "relevant laws and past cases".
  - IntelliVision: FIR drafting + "similar-case retrieval".
  - LawTech AI.

**International RAG-then-draft systems**
- **JuDGE.** "JuDGE: Benchmarking Judgment Document Generation for Chinese Legal System" (Tsinghua; arXiv 2503.14258, 18 Mar 2025; v3 30 Apr 2025).
  - Generates the full judgment from the factual description.
  - Augmented with a statutes corpus and a past-judgments corpus. The proposed baseline is **multi-source RAG**, compared with ICL and fine-tuning. Code and data are released.
  - Source: [arXiv](https://arxiv.org/abs/2503.14258) [abstract/search summary].
- **"Enhancing Judgment Document Generation via Agentic Legal Information Collection and Rubric-Guided Optimization"** (arXiv 2605.02011, May 2026) — [alphaXiv](https://www.alphaxiv.org/abs/2605.02011) [title only].
- **LegalCheck: Retrieval- and Context-Augmented Generation for Drafting Municipal Legal Advice Letters** (arXiv 2605.12012, May 2026). An applied multi-stage RAG and context-augmented pipeline for objection-response letters. Staff treated it as an assistant — [arXiv](https://arxiv.org/html/2605.12012v2) [search summary].
- **LegalWorld.** Zuo, Yue, Chiang, Li, Song, Huang & Wei, arXiv 2606.18728, 17 Jun 2026.
  - A life-cycle environment over 75,309 Chinese civil judgments linking consultation → complaint drafting → courtroom, with memory and a tool library.
  - Finds no single model leads across stages.
  - Source: [arXiv](https://arxiv.org/abs/2606.18728) [abstract].
- **LegalAgentBench** (arXiv 2412.17259). Includes a defence-document task that requires template use and retrieval of legal articles — [arXiv](https://arxiv.org/html/2412.17259) [search summary].
- **PACIS 2010 indictment drafting.** Police document → most similar judgment → draft — [AIS eLibrary](https://aisel.aisnet.org/pacis2010/23) [abstract].
- **Earlier notes:** CaseGen (Chinese multi-stage drafting), ACORD (clause retrieval for contract drafting), and MAW's retrieval ablation.

### Inferences
- Rating **Novel in combination**:
  - RAG-then-draft is standard internationally (JuDGE, LegalCheck) and in Indian proposals (InLegalLLaMA).
  - Indian retrieval-plus-drafting systems exist in 2026 (LexCopilot, NyayaAI, Satark-AI).
  - "Police report → retrieve similar judgment → draft" dates to 2010.
- LawMate's distinguishing, still-unreported elements:
  - (i) vernacular (Kannada) FIR as the query;
  - (ii) section inference by FIR-to-FIR neighbour voting *before* precedent retrieval;
  - (iii) a cross-lingual hop from Kannada FIRs to English judgments;
  - (iv) facts-preserving drafting downstream;
  - (v) stage-wise evaluation (retrieval nDCG plus drafting fabrication counts).
- Report and PDF export is engineering, not novelty, and should not appear in the novelty statement.
- LexCopilot is the item most likely to be raised by an Indian reviewer. The authors should obtain its full text. If it takes FIR-like facts and retrieves precedents to draft notices, LawMate's integration claim must be narrowed further to (i)–(v).
- Suggested wording: "Unlike recent retrieval-plus-drafting assistants for Indian law (e.g., LexCopilot, NyayaAI) and FIR-side tools, LawMate starts from a Kannada-language FIR, infers statutes from similar FIRs before retrieving English precedents, and drafts with verbatim facts; we evaluate each stage."

### Gaps
- Full texts or abstracts of LexCopilot, JurisAI (Springer, paywalled) and LexScanCite were not available.
- GitHub code search could not be run (no authenticated GitHub search). Projects such as `Aditi-179/LegalAI` ("IPC-to-BNS mapping… legal document drafter"; [GitHub](https://github.com/Aditi-179/LegalAI), search summary) were not inspected.

---

## Claim 5: Empirical measurement of fabricated facts (not citations) in drafting from a source document, comparing free generation, strict prompting and facts-preserving modes

### Takeaway
The building blocks exist:
- Fact-level faithfulness metrics in Indian legal summarization (Deroy et al.: NEPrec, NumPrec, SummaC).
- A defined Fabricated Fact Rate (Dantart 2026).
- A "Fact Fabrication" subclass in LexAgentHallu.
- Expert factual-accuracy ratings for drafts (VidhikDastaavej).
- Qualitative reports of factual errors in LLM-drafted letters (JURIX 2025) and complaints (MASER).
- Clinical evidence that prompting reduces but does not remove repetition of planted false details (Omar et al. 2025).

No study was found that drafts legal documents from a source document and **counts invented facts against that source** across **free generation vs strict facts-only prompting vs a facts-preserving or template mode**.

**Rating: Novel** (narrow and empirical; hedge with "to our knowledge", and acknowledge the small sample).

### Cited Findings
- **Hoeben-Kuil, van Dijck, Savelka, Gunawan, Kollnig, Kolacz, Duffourc, Chakravarthy & Westermann**, "Can LLMs Create Legally Relevant Summaries and Analyses of Videos?", JURIX 2025; arXiv 2511.13772, 15 Nov 2025.
  - An LLM summarised 120 YouTube videos of legal incidents and **drafted legal letters from them**; 71.7% of summaries were rated high or medium quality.
  - Per search summary, the letters showed "factual inaccuracies" and omitted claims. No fabricated-fact count was visible in the abstract.
  - Sources: [arXiv](https://arxiv.org/abs/2511.13772) [abstract]; [search summary](https://arxiv.org/pdf/2511.13772).
  - Closest "draft from a source, check facts" study, but with no mode comparison and no fabricated-fact metric.
- **"Beyond Accuracy and Surface Fluency: Risk-Sensitive Evaluation of LLMs for Legal Clause Generation"** (arXiv 2609.22127, Sep 2026). 34 failure modes in 8 families, including hallucination and unsupported legal claims. Clause generation, not drafting from a source — [arXiv](https://arxiv.org/html/2609.22127v1) [search summary].
- **VERITYGATE** (arXiv 2610.00833, Oct 2026). Schema-level faithfulness for narrations over structured evidence (non-legal). The LLM judge chose "slot A in 83% of calls" and "prefer[red] fluent ungrounded narrations". The paper recommends mechanical claim-level checks — [arXiv](https://arxiv.org/pdf/2610.00833) [search summary]. Methodologically relevant: LawMate should count fabricated facts by human or mechanical span checks, not by LLM judge.
- **MASER** (NAACL Findings 2025): wrong complaint content and template non-compliance were observed in generation — [ACL Anthology](https://aclanthology.org/2025.findings-naacl.365) [search summary].
- **Earlier notes (not repeated):**
  - Deroy et al. 2023/2024 (NEPrec, NumPrec, SummaC on Indian judgment summaries).
  - Dantart 2026 (FFR vs FCR).
  - LexAgentHallu (Fact Fabrication subclass; Sep 2026).
  - VidhikDastaavej (expert factual accuracy 1–10).
  - Omar et al. 2025 (66% → 44% with a mitigation prompt, clinical).
  - Dahl et al. ("counterfactual bias").
  - All of these measure summaries, QA, citations or *ratings*, not invented-fact counts in drafts across generation modes.

### Inferences
- Rating **Novel**, narrowly. The contribution is the controlled three-way comparison on the same FIRs, with a fabricated-fact count against the source, in legal *drafting*.
- The metric itself (unsupported facts relative to a source) is borrowed from summarization faithfulness. Cite Deroy et al. and Dantart's FFR rather than presenting the metric as new.
- LawMate's examples (invented known accused, invented absence of forced entry, invented prior sightings) are *material* fabrications that change legal posture: identity of the accused, the burglary element, and corroboration. Classifying fabrications by legal materiality would add value beyond a raw count; no prior work does this for drafts.
- Report counts per document and per mode with denominators. Note that the facts-preserving mode is fabrication-free in the facts block *by construction*, so its zero is a design property, not an empirical finding. The empirical contribution is the free-mode and strict-prompt counts.

### Gaps
- The arXiv API boolean query (legal drafting/document generation/pleading/complaint generation AND hallucinat*/fabricat*/faithful*/factual consistency) returned **zero entries**. This may be a syntax artifact (quoted phrases combined with wildcards), so it is not evidence of absence.
- The full text of arXiv 2511.13772 (to find whether fabricated facts were counted) and Dantart 2026's FFR numbers were not retrieved.

---

## Indian 2025–2026 student, IEEE, Springer and GitHub projects doing "FIR analysis + IPC/BNS section prediction + case-law retrieval + document drafting"

### Takeaway
Many projects cover two or three of the four components. None found covers all four with Indic-language FIR input and a published evaluation:

| Project | Components covered |
|---|---|
| Satark-AI (GitHub) | similar FIRs + drafting + judgment retrieval; no explicit section prediction |
| LexCopilot (IEEE 2026) | notice drafting + precedent retrieval; FIR and sections unknown |
| NyayaAI (arXiv 2026) | case law + drafting; no FIR |
| JurisMate | FIR + sections + "past cases"; no drafting |
| IntelliVision | FIR drafting + similar-case retrieval |
| LexScanCite | sections + retrieval; no drafting |
| JurisAI | FIR → IPC |
| Smart FIR Drafting papers | FIR drafting + "legal validation" |
| Offline court assistant | Kannada FIR OCR/translation + IPC→BNS lookup, local 8B; no drafting or precedents |

This is a crowded, low-tier space. Name collisions with "Nyaya*", "Juris*" and "Lex*" are a discoverability risk.

### Cited Findings
- Satark-AI — [GitHub](https://github.com/iamratinder/Satark-AI) [opened].
- LexCopilot, IEEE ICACT, Sep 2026 — [DOI](https://doi.org/10.1109/icact70625.2026.11748567) [record only].
- NyayaAI, arXiv 2605.10155 — [arXiv](https://arxiv.org/abs/2605.10155) [abstract].
- "AI-Enabled Smart FIR Drafting and Legal Validation System", IEEE AIMLA, Apr 2026 — [DOI](https://doi.org/10.1109/aimla67915.2026.11522503) [record only].
- "AI-Powered Legal Assistant for Smart FIR Drafting", SciTePress 2025 — [DOI](https://doi.org/10.5220/0014542900005024) [record only].
- **JurisAI: IPC Section Detection System** (Springer chapter, DOI 10.1007/978-3-032-19672-9_6, 2026). FIR → IPC sections with confidence; Random Forest 87.25% accuracy; synthetic FIRs for augmentation; keywords mention automated FIR drafting — [Springer](https://link.springer.com/chapter/10.1007/978-3-032-19672-9_6) [search summary; paywalled; also in earlier notes].
- LexScanCite, IEEE PuneCon 2025 — [IEEE Xplore](https://ieeexplore.ieee.org/abstract/document/11378938/) [search summary, unconfirmed].
- **"Smart IPC Section Prediction Using Machine Learning"** (IJRASET, 31 May 2025). DistilBERT/TinyBERT over 22,495 case descriptions → 409 IPC sections; 86% accuracy, F1 0.87 — [IJRASET](https://www.ijraset.com/research-paper/smart-ipc-section-prediction-using-ml) [search summary].
- **IPC Navigator** (GitHub `sumukhsmurthy3340`). Plain-language case → IPC sections via BM25 plus Sentence-BERT, with BNS mapping and bail tags; "reference aid only" — [GitHub](https://github.com/sumukhsmurthy3340/-IPC-Navigator-AI-legal-assistant-for-the-Indian-Penal-Code) [search result description].
- **LegalAI** (GitHub `Aditi-179/LegalAI`). "Full-stack Indian legal assistant" with IPC-to-BNS mapping and a document drafter — [GitHub](https://github.com/Aditi-179/LegalAI) [search summary].
- **nyaya-gpt** (`debapriya-source`). RAG plus ReAct agent over the Constitution and BNS (Q&A) — [ecosyste.ms](https://awesome.ecosyste.ms/projects/github.com%2Fdebapriya-source%2Fnyaya-gpt) [search summary].
- **LegalSaathi: An AI-Powered Multilingual Legal Document Platform for Inclusive Legal Access in India** (SSRN 2026) — [DOI 10.2139/ssrn.6748939](https://doi.org/10.2139/ssrn.6748939) [record only].
- Offline court assistant (Kannada/Hindi/Marathi FIR OCR, local Llama-3-8B Q4) — [DEV Community](https://dev.to/gangadharv444/i-built-an-offline-ai-for-indian-courts-heres-why-and-how-f9l) [opened].
- Earlier notes: JurisMate (IJEMR Apr 2026), IntelliVision (Oct 2026), LawTech AI (IJCA Apr 2026), Legal Lens (IJSRSET Oct 2026), NARIT AI (deployed).

### Inferences
- The combination "FIR + sections + case law + drafting" is **not** unoccupied at the prototype and claim level. Satark-AI and LexCopilot each claim most of it. What separates LawMate is *evidence*: graded retrieval evaluation, measured fabrication, Kannada input, and the neighbour-FIR section step. The paper should lead with evaluation, not with system breadth.
- The many low-tier, unevaluated systems (IJRASET, IRE, IJEMR, IEEE regional conferences) make "to our knowledge, no prior work *evaluates*…" the defensible framing. "No prior system…" is not defensible.

### Gaps
- IEEE Xplore and Google Scholar full-text search and GitHub code search were not run. Several items are record-only.
- 2026 Indian conference proceedings still to appear (FIRE 2026 in December, JURIX 2026) were not available.

---

## Summary: which closest works pre-empt each claim, and what remains novel

### Takeaway
The drafting-side claims survive only in narrowed form:
- **Claim 5** (measured fabricated facts across three drafting modes) is the strongest novelty.
- **Claims 2 and 4** are "novel in combination": evaluated drafting from (Kannada) FIRs, and an FIR → neighbour-sections → precedents → draft chain.
- **Claim 1** is an incremental design, valuable mainly as the fix that Claim 5 motivates.
- **Claim 3** (local quantized 8B) is not novel.

### Cited Findings
| # | Claim | Rating | One-line justification | Closest prior works |
|---|---|---|---|---|
| 1 | Facts-preserving drafting (verbatim reviewed facts; grounds and relief left to advocate) | **Incremental** | Slot/template-plus-LLM and advocate-in-the-loop template drafting already exist; the exact verbatim-facts / no-model-law split, adopted from a measured failure, was not found. | CoLMQA, IJCAI 2020 ([link](https://www.ijcai.org/proceedings/2020/510)); InLegalLLaMA RAG petition framework, 2024 ([link](https://ceur-ws.org/Vol-3818/paper3.pdf)); MASER, NAACL-F 2025 ([link](https://aclanthology.org/2025.findings-naacl.365)); Verdicto templates ([link](https://huggingface.co/spaces/A-I-C-A/verdicto-ml/blob/main/document_generator.py)); Korean neuro-symbolic, 2026 ([link](https://arxiv.org/abs/2607.19740)) |
| 2 | Drafting from FIRs (Kannada FIR → English → complaint/petition/bail/notice) | **Novel in combination** | Police-report → indictment drafting (2010) and FIR drafting and analysis tools exist; no evaluated FIR → advocate-document drafting, and none from translated Indic FIRs, was found. | Chen & Chi, PACIS 2010 ([link](https://aisel.aisnet.org/pacis2010/23)); Satark-AI ([link](https://github.com/iamratinder/Satark-AI)); Smart FIR Drafting, IEEE 2026 ([link](https://doi.org/10.1109/aimla67915.2026.11522503)); offline Kannada-FIR assistant ([link](https://dev.to/gangadharv444/i-built-an-offline-ai-for-indian-courts-heres-why-and-how-f9l)) |
| 3 | Local/offline 4-bit 7–8B legal LLM for Indian drafting (privacy, Kerala HC) | **Not novel** | Open-source Ollama Q4 Llama-3-8B Indian legal assistants (one handling Kannada FIRs, privacy-motivated), GGUF Indian-legal 8B models and peer-reviewed local privacy-motivated drafting (Lin & Cheng 2025) already exist. | dev.to/smart-court-assistant; Nyaya-LLM; HF GGUF models; Quecto-V1 ([link](https://arxiv.org/abs/2602.16640)); Lin & Cheng 2025 ([link](https://doi.org/10.1007/s12626-025-00179-5)) |
| 4 | End-to-end FIR → similar FIRs → weighted sections → precedents → draft (+ PDF) | **Novel in combination** | RAG-then-draft and Indian retrieval-plus-drafting assistants exist (LexCopilot, NyayaAI, Satark-AI); none chains a vernacular FIR through neighbour-based section weighting to precedents and a draft with stage-wise evaluation. | LexCopilot, IEEE ICACT 2026 ([link](https://doi.org/10.1109/icact70625.2026.11748567)); NyayaAI ([link](https://arxiv.org/abs/2605.10155)); JuDGE ([link](https://arxiv.org/abs/2503.14258)); LegalCheck ([link](https://arxiv.org/html/2605.12012v2)); PACIS 2010; NARIT AI and JurisMate (earlier notes) |
| 5 | Measured fabricated facts in drafting: free vs strict prompt vs facts-preserving | **Novel** (narrow) | Fact-faithfulness metrics and FFR exist for summaries, QA and agents, and drafting studies give ratings or qualitative errors; no controlled three-mode count of invented facts against a source document in legal drafting was found. | JURIX 2025 letters-from-videos ([link](https://arxiv.org/abs/2511.13772)); VidhikDastaavej ([link](https://arxiv.org/html/2504.03486v1)); Dantart 2026, Deroy et al. and LexAgentHallu (earlier notes) |

### Inferences
- A combined novelty sentence that survives this audit: "To our knowledge, this is the first study to measure fact fabrication by a local legal LLM when drafting from police FIRs, comparing free generation, strict prompting and a facts-preserving mode, within a pipeline that starts from Kannada FIRs and retrieves English precedents via statutes inferred from similar FIRs."
- Wording to avoid:
  - "first end-to-end FIR-to-draft system" (Satark-AI, LexCopilot, NARIT);
  - "first offline/local Indian legal LLM";
  - "hallucination-free drafting";
  - "novel template-LLM hybrid".
- Related-work additions a reviewer would expect, beyond the earlier notes: CoLMQA (2020), InLegalLLaMA's petition framework (2024), MASER (2025), JuDGE (2025), PACIS 2010, LexCopilot (2026), NyayaAI (2026), Lin & Cheng (2025), JURIX 2025 letters (2025), and the Korean neuro-symbolic drafting paper (2026).

### Gaps
- Items to open by hand before submission (none could be read here): LexCopilot (IEEE), both Smart FIR Drafting papers, Nyay Sahayata (ITM 403), the HF bail-placeholder dataset (401), JurisAI (Springer paywall), and the Nyaya-LLM and LexTransition-AI repos.
- Not searched: Google Scholar directly, IEEE Xplore full text, Shodhganga theses, CNKI (Chinese template-filling document generation), and GitHub code search.

#### Exact search queries run (18 Nov 2026)
Web search:
1. `FIR analysis IPC section prediction case law retrieval bail application drafting LLM`
2. `template-based legal document generation LLM slot filling fact preservation`
3. `retrieval-augmented legal document drafting precedents statutes arXiv 2025`
4. `github FIR legal draft generator IPC BNS sections case law RAG`
5. `JuDGE judgment document generation benchmark Chinese retrieval statutes cases`
6. `indictment generation from police case facts LLM procuratorate`
7. `civil complaint generation LLM legal drafting benchmark hallucination facts`
8. `offline local LLM Ollama Indian legal assistant privacy drafting quantized`
9. `"bail application" generation large language model India paper 2025 FIR`
10. `IEEE 2025 AI legal assistant FIR IPC section prediction similar case retrieval legal document generation India`
11. `Hugging Face Indian legal drafting LLM GGUF 8B petition legal notice fine-tuned`
12. `LLM drafting from source documents invented facts unsupported facts evaluation legal letters faithfulness 2026`
13. `IBM Research India petition drafting retrieval-augmented legal LLM`
14. `Generating Reasonable Legal Text through the Combination of Language Modeling and Question Answering IJCAI 2020 authors`
15. `LLM pleading complaint drafting agent lawsuit generation facts extraction then template arXiv`
16. `LexScanCite IEEE PuneCon 2025 legal document assistant IPC`
17. `Kannada FIR translation LLM legal analysis system paper`
18. `github bail application legal notice generator from FIR ollama llama India`
19. `hybrid template LLM document generation verbatim user facts hallucination-free by construction clinical or legal`
20. `"LexCopilot" legal notice drafting case precedent retrieval Indian`
21. `"MASER" multi-agent simulator legal complaint template lawyer agent NAACL 2025 Yue`

API queries:
22. arXiv API: `(abs:"legal drafting" OR abs:"legal document generation" OR abs:"pleading" OR abs:"complaint generation") AND (abs:hallucinat* OR abs:fabricat* OR abs:faithful* OR abs:"factual consistency")`, sorted by date. Returned 0 entries, possibly a syntax artifact.
23. arXiv API: `abs:"bail application" OR abs:"legal notice" OR (abs:FIR AND abs:draft*)`. 3 results, none relevant.
24. Crossref: `query.bibliographic=FIR bail application legal notice petition drafting large language model India`, from 2025-01-01, 20 rows.
25. Crossref: `query.bibliographic=legal document drafting precedent retrieval FIR IPC section prediction India`, from 2025-01-01, 20 rows.
26. Crossref DOI lookups: 10.1109/icact70625.2026.11748567; 10.1109/aimla67915.2026.11522503; 10.5220/0014542900005024; 10.1007/s12626-025-00179-5; 10.2139/ssrn.7007081.

Pages fetched:
- Opened or abstract read: the dev.to offline assistant; the Satark-AI README; PACIS 2010; arXiv 2602.16640, 2605.10155, 2607.19740, 2606.18728, 2511.13772 and 2602.23371; the HF nyayasetu-gemma4 card; the CEUR Vol-3818 paper3 (PDF text extracted); the Verdicto `document_generator.py`.
- Failed: KLS VDIT ViewJournal-396 (empty); the Springer JurisAI chapter (auth redirect); the HF bail dataset (401); ITM Conferences Nyay Sahayata (403); ecosyste.ms Nyaya-LLM (403).
