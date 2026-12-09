# LLM-based Legal Document Drafting and Legal Text Generation (Indian focus, with evaluation methods)

Scope note: These notes are for the "LawMate" related-work section. LawMate's drafting module runs a local 8B legal model (4-bit, Ollama) that translates a Kannada FIR and drafts a complaint or petition. Because the model invented facts in testing, a facts-preserving mode now keeps user-supplied facts verbatim and leaves legal grounds and relief to the advocate. Current to 18 Nov 2026. Hallucination is covered by another researcher, so it appears here only where drafting or summarization papers report it.

## 1. Legal drafting systems and datasets (Indian and international)

### Takeaway
Indian work on generating legal text has mostly been judgment summarization (IN-Abs/IN-Ext, MILDSum) and judgment prediction with explanation (NyayaAnumana/INLegalLlama). The only Indian benchmark built specifically for drafting that I found is VidhikDastaavej (2025; LREC 2026). It has just 20 test documents, and its fine-tuned 7–8B models collapsed: expert factual-accuracy scores of 0/10. Internationally, the closest drafting benchmark is CaseGen (Chinese, 2025), where most LLMs score below 6/10 and legal-specific models (LexiLaw, ChatLaw) score lowest.

### Cited Findings

**Indian: drafting**
- **VidhikDastaavej + Model-Agnostic Wrapper (MAW) + NyayaShilp.** Nigam et al., arXiv Apr 2025, later published at LREC 2026.
  - Data: 489 anonymized private legal documents from an Indian law firm, 469 train and 20 test. Training covers 17 categories, led by Petition 209, Legal Letter 82, Affidavit 44, Memorandum of Arguments 43, Written Statement 25 and Bail Application 24. Testing covers 7 categories: Contract 9, Petition 5, Legal Notice 2, plus one each of PoA, Will, Policy and MoU — [arXiv 2504.03486](https://arxiv.org/html/2504.03486v1); [ACL Anthology LREC 2026](https://aclanthology.org/2026.lrec-1.530/)
  - Method: MAW is a two-phase pipeline. First the model generates section titles, which the user can edit. It then generates each section's content plus a short summary. Summaries are stored in ChromaDB and retrieved as context for later sections, and the full draft is refined at the end. NyayaShilp is LLaMA-2-7B-Chat with continued pretraining on about 38,321 SC and 100,000 HC cases, then LoRA SFT on VidhikDastaavej — [arXiv 2504.03486](https://arxiv.org/html/2504.03486v1)

  - Results, expert scores on a 1–10 scale:

    | Model | Factual accuracy | Completeness | G-Eval | BERTScore | ROUGE-L |
    |---|---|---|---|---|---|
    | GPT-4o | 6.08 | 6.08 | 6.57 | 0.624 | 0.235 |
    | LLaMA-3-8B-Instruct, base | 5.93 | 5.84 | 5.93 | 0.619 | 0.159 |
    | MAW over LLaMA-3-8B | 8.07 (best) | 7.55 | 6.38 | 0.805 | 0.176 |
    | LLaMA-3-8B SFT | 0 | 0 | — | — | 0.050 |
    | NyayaShilp (CPT+SFT) | 0 | 0 | — | — | 0.025 |
    | Phi-3-mini | 0 | 0 | — | — | — |

    Source: [arXiv 2504.03486](https://arxiv.org/html/2504.03486v1)
  - Reported failures:
    - SFT degraded every model it was applied to. The authors blame small, imbalanced data and possibly 4-bit quantization.
    - Fine-tuned models produced garbled text, for example on a Power of Attorney prompt, and some hallucinated or repeated the prompt.
    - Base LLaMA models omitted key contract clauses such as jurisdiction and indemnification.
    - GPT-4o was fluent but inconsistent beyond the opening recitals.
    - MAW sometimes added clauses nobody asked for and did not eliminate hallucination.
    - Source: [arXiv 2504.03486](https://arxiv.org/html/2504.03486v1)
- **Hemrajani et al. (NLSIU Bengaluru), "Evaluating the Role of LLMs in Legal Practice in India", arXiv Aug 2025, study run April 2024.**
  - Setup: ChatGPT-3.5, Claude 3, GPT-4, Gemini and Llama 2 were compared with a lawyer who had one year of litigation experience. The drafting task was a consumer complaint under the Consumer Protection Act, 2019, about food poisoning. 50 law-student raters scored outputs on a 1–5 Likert scale for helpfulness, accuracy and comprehensiveness.
  - Scores: the human scored about 3.9 on comprehensiveness and accuracy, "closely behind Claude 3." ChatGPT-3.5, Gemini and Llama 2 scored about 3.2–3.6.
  - Failures: Llama 2 was criticised for "missing crucial headings" and "incorrectly identifying jurisdictional clauses." In the research task, all AI-generated cases were hallucinated or inapplicable.
  - Source: [arXiv 2508.09713](https://arxiv.org/html/2508.09713v1)

**Indian: summarization and judgment generation**
- **Shukla et al., "Legal Case Document Summarization: Extractive and Abstractive Methods and their Evaluation", AACL-IJCNLP 2022.**

  | Dataset | Docs | Train / test | Avg doc words | Avg summary words |
  |---|---|---|---|---|
  | IN-Ext | 50 | — | 5,389 | 1,670 |
  | IN-Abs | 7,130 | 7,030 / 100 | 4,378 | 1,051 |
  | UK-Abs | 793 | 693 / 100 | 14,296 | 1,573 |

  IN-Ext has segment-wise extractive summaries written by two law experts — [arXiv 2210.07544](https://arxiv.org/abs/2210.07544); data on [Zenodo 7152317](https://zenodo.org/records/7152317)
- **Deroy, Ghosh and Ghosh, "How Ready are Pre-trained Abstractive Models and LLMs for Legal Case Judgement Summarization?", LegalAIIA 2023.** Evaluated on IN-Abs (100 test docs).
  - ROUGE-L: the domain-fine-tuned LegLED-IN scored 0.2711, against 0.2234 for davinci-003 and 0.2191 for the best extractive model.
  - Error types: wrong dates (a 2019 event in a 1961 case), confusion of judge with lawyer, appellants' lawyers listed as appellants, and US court and statute names in Indian summaries (from LegLED).
  - Recommendation: a human-in-the-loop approach.
  - Source: [arXiv 2306.01248](https://arxiv.org/html/2306.01248v2)
- **MILDSum, Datta et al., EMNLP 2023.** 3,122 Indian judgments, each with an English and a Hindi summary written by practitioners and taken from LiveLaw. It is cross-lingual: English judgment to Hindi summary. LLMs performed well zero- and few-shot — [arXiv 2310.18600](https://arxiv.org/pdf/2310.18600); [ACL 2023.emnlp-main.321](https://aclanthology.org/2023.emnlp-main.321)

**Indian: legal LLMs**
- **Aalap (OpenNyAI), Jan 2024.** Instruction-tuned Mistral-7B with a 32K context, trained on synthetic data generated by GPT-4 and gpt-3.5-turbo.
  - With GPT-4 as judge, Aalap beat gpt-3.5-turbo on 31% and tied on 34% of its own test set.
  - On AIBE (the All India Bar Examination) and LegalBench it is "not doing any better than the Mistral 7B base model."
  - The authors say it is "not a general-purpose India legal LLM."
  - Sources: [arXiv 2402.01758](https://arxiv.org/html/2402.01758v1); [HF model card](https://huggingface.co/opennyaiorg/Aalap-Mistral-7B-v0.1-bf16)
- **InLegalLLaMA, University of Delhi, 2024 workshop paper.** It proposes pretraining LLaMA-2 on Indian legal corpora together with a knowledge graph built from judgments and legislation. It is framed as a plan rather than finished results — [CEUR Vol-3818 paper3](https://ceur-ws.org/Vol-3818/paper3.pdf)
- **NyayaAnumana / INLegalLlama, Nigam et al., COLING 2025.**
  - Data: 702,945 preprocessed Indian cases. Model: LLaMA with continued pretraining, then SFT for judgment prediction plus explanation.
  - Results: about 90% F1 on prediction. A secondary summary reports expert explanation ratings of 3.54/5 on PredEx; this figure is unverified against the paper's table.
  - Sources: [arXiv 2412.08385](https://arxiv.org/abs/2412.08385); [ACL 2025.coling-main.738](https://aclanthology.org/2025.coling-main.738)

**International: benchmarks**
- **LegalBench, Guha et al., arXiv Aug 2023.** 162 tasks hand-crafted by legal professionals, covering six types of legal reasoning, with 20 LLMs evaluated — [arXiv 2308.11462](https://arxiv.org/abs/2308.11462)
- **LegalBench-RAG, Pipitone & Houir Alami, Aug 2024.** 6,858 expert-annotated query–answer pairs mapped to exact text spans in a corpus of more than 79M characters. Some secondary sources say 6,889 — [arXiv 2408.10343](https://arxiv.org/html/2408.10343v1)
- **LawBench, Fei et al., Sep 2023.** 20 tasks at three levels (memorization, understanding, application) and 51 LLMs: 20 multilingual, 22 Chinese and 9 legal-specific. GPT-4 is best by a large margin. Legal fine-tuning brings limited gains: "still a long way from obtaining usable and reliable LLMs in legal tasks" — [arXiv 2309.16289](https://arxiv.org/pdf/2309.16289)
- **LexEval, Li et al., NeurIPS 2024 Datasets & Benchmarks.**
  - 23 tasks, 14,150 questions and 38 LLMs.
  - Its "Generation" level covers summary generation, judicial analysis generation, legal translation and open QA.
  - Legal-specific models did not necessarily beat general ones.
  - Source: [NeurIPS 2024 poster](https://neurips.cc/virtual/2024/poster/97832); [arXiv 2409.20288](https://www.arxiv.org/pdf/2409.20288)
- **CaseGen, Li et al., Feb 2025.**
  - Data: 500 real Chinese cases annotated by experts, with 7 sections. Average lengths: complaint 1,187, defense 1,100, facts 1,057, reasoning 1,241 and judgment 450 characters.
  - Tasks: drafting the defense statement, trial facts, legal reasoning and judgment.
  - Best LLM-judge scores (1–10): defense 4.97 (Qwen2.5-72B), facts 4.75 (Claude Sonnet), reasoning 6.19 (Qwen2.5-72B), judgment 4.46 (Qwen2.5-72B).
  - Legal-specific models: LexiLaw 1.17–2.36 and ChatLaw 2.09–3.41, below most general models. One cause is LexiLaw's 2,048-token input limit.
  - Conclusion: most LLMs "fail basic quality standards" for legal documents.
  - Source: [arXiv 2502.17943](https://arxiv.org/html/2502.17943v1)
- **ACORD, Wang et al., ACL 2025.** A clause-retrieval dataset for contract drafting: 114 queries and more than 126,000 query–clause pairs rated 1–5 by experts. Bi-encoder plus pointwise LLM re-ranker is the best setup but "substantial improvements" are still needed. The premise is that lawyers adapt precedent clauses rather than draft from scratch — [arXiv 2501.06582](https://arxiv.org/pdf/2501.06582); [ACL 2025.acl-long.1206](https://aclanthology.org/2025.acl-long.1206)
- **SLDS, Swiss Landmark Decisions Summarization, Rolshoven et al., arXiv 2024–25.** About 20K Swiss Federal Supreme Court rulings in German, French and Italian, with cross-lingual headnote generation (details in Q2 and Q3) — [arXiv 2410.13456](https://arxiv.org/pdf/2410.13456)

**International: legal LLMs**
- **SaulLM-7B, Equall, Mar 2024.**
  - Mistral-7B with continued pretraining on more than 30B tokens of English legal text, released under the MIT licence.
  - LegalBench-Instruct: the instruct model scores about 0.61, roughly 6 points above the best Mistral-Instruct. The base model scores 0.38, about equal to Llama2-7B-chat at 0.39.
  - It is weaker on rule-conclusion (deductive) tasks.
  - Later versions are 54B and 141B.
  - Sources: [arXiv 2403.03883](https://arxiv.org/pdf/2403.03883); [Equall blog](https://blog.equall.com/saul)
- **ChatLaw, arXiv Jun 2023, v3 Jun 2026.** Now a multi-agent "Role-Aligned Mixture-of-Experts" with experts for inquiry, analysis and drafting. It reports +7.73% accuracy over GPT-4 on LawBench and +11 points on China's Unified Qualification Exam. These numbers are self-reported — [arXiv 2306.16092](https://arxiv.org/abs/2306.16092)
- **DISC-LawLLM, Fudan, Sep 2023.** Based on Baichuan-13B. On its own DISC-Law-Eval it reports about 7% higher average accuracy than GPT-3.5-Turbo on most subjects. Subjective answers are judged by GPT-3.5, and all figures are self-reported — [arXiv 2309.11325](https://arxiv.org/pdf/2309.11325)

### Inferences
- No public Indian benchmark covers drafting a complaint or petition from an FIR. VidhikDastaavej is private, its test split has only 5 petitions, and it is English-only. LawMate's Kannada FIR → English → complaint/petition pipeline appears to be novel, and it can be positioned against VidhikDastaavej and CaseGen.
- Section-wise generation (MAW) and retrieval of precedent clauses (ACORD) are the two main structural ideas in drafting systems. LawMate's facts-preserving mode is complementary: it fixes the facts section to user input and leaves grounds and relief to a human. That is a different line of defence from MAW, which still lets the model write the facts.
- VidhikDastaavej's collapse of fine-tuned 7–8B models at 4-bit gives direct precedent for LawMate's observation that a quantized local 8B legal model invents content.

### Gaps
- I found no verified benchmark called "LegalBench-IN" or "Nyaya" for Indian drafting. IL-TUR (ACL 2024) is a known Indian legal-understanding benchmark, but I did not verify it in this session.
- I did not retrieve exact score tables for Lawyer LLaMA or MILDSum.
- Whether LegalBench contains any free-form drafting tasks was not verified; its abstract describes reasoning tasks.
- VidhikDastaavej data and weights do not appear to be publicly released.

## 2. Evaluation of generated legal drafts (human protocols, rubrics, LLM-as-judge, factual-consistency metrics, ROUGE/BERTScore limits)

### Takeaway
Across Indian and international legal generation, n-gram and embedding metrics correlate weakly with lawyers' judgments: correlations range from 0.067 for BERTScore (Shukla 2022) to about 0.26 for ROUGE-L (SLDS 2025). Rubric-based LLM judges do better when they are validated: Spearman 0.75 in CaseGen, and Pearson up to 0.70 for LeMAJ's data-point decomposition. Expert panels remain tiny, typically 2–5 lawyers or law students, on 5–63 documents.

### Cited Findings
- **Shukla et al. 2022.**
  - Protocol: 3 law experts (two recent LLB graduates and a senior law faculty member) rated 7 algorithms on 5 IN-Abs documents. The 0–5 Likert scale covered each rhetorical segment (final judgment, facts, statutes, precedents, ratio, arguments) plus important information, readability and overall.
  - Agreement: pairwise Pearson inter-annotator agreement of 0.525.
  - Metric correlations with expert "Overall": ROUGE-1 0.212, ROUGE-2 0.208, ROUGE-L 0.132, BERTScore 0.067.
  - Expert comments: abstractive summaries were "less organized, often having incomplete sentences," and quality degrades from the middle of the document.
  - Source: [arXiv 2210.07544](https://arxiv.org/abs/2210.07544)
- **Deroy et al. 2023** used SummaC plus entity and number precision (NEPrec, NumPrec) against the source as consistency metrics:

  | Model | SummaC | NEPrec | NumPrec |
  |---|---|---|---|
  | LegLED-IN | 0.855 | 0.828 | 0.977 |
  | LegPegasus-IN | 0.737 | 0.854 | 0.995 |
  | davinci-003 | 0.636 | 0.896 | 0.932 |
  | ChatGPT | 0.576 | 0.917 | 0.961 |

  Source: [arXiv 2306.01248](https://arxiv.org/html/2306.01248v2)
- **Background on the consistency metrics:**
  - FactCC: a weakly supervised classifier of whether a summary is consistent with its source — [arXiv 1910.12840](https://arxiv.org/abs/1910.12840)
  - QAGS: asks questions of the summary and answers them from the source — [arXiv 2004.04228](https://arxiv.org/abs/2004.04228)
  - SummaC: aggregates natural-language-inference scores sentence by sentence — [arXiv 2111.09525](https://arxiv.org/abs/2111.09525)
  - Of the papers I reviewed, only Deroy et al. actually applied one of these (SummaC) to Indian legal text.
- **CaseGen 2025.** The GPT-4o judge used pointwise scoring with task-specific criteria, chain-of-thought and reference answers.

  | Correlation with human experts | GPT-4o judge | ROUGE-L | BERTScore |
  |---|---|---|---|
  | Spearman | 0.750 | 0.375 | 0.250 |
  | Pearson | 0.726 | 0.264 | 0.239 |
  | Kendall | 0.667 | 0.333 | 0.166 |

  Human inter-annotator Kappa was 0.428–0.539 across tasks — [arXiv 2502.17943](https://arxiv.org/html/2502.17943v1)
- **SLDS 2025.**
  - Protocol: 2 professional lawyers rated 189 generated headnotes against 63 gold ones. The rubric had 5 criteria, each scored 1–3 and rescaled to 0–100. The judge was DeepSeek-V3.
  - Correlations with lawyers: ROUGE-L and the JUDGE score both 0.26 (Spearman); traditional metrics overall 0.14–0.26.
  - Per-criterion judge correlations: Considerations 0.30, Articles 0.27, Clarity & Coherence 0.07.
  - Lawyers scored on average 11.64 points higher than the LLM judge.
  - Metrics can mislead: Claude 3.5 Sonnet had the second-best JUDGE score (41.25) but the lowest BERTScore (5.53).
  - Source: [arXiv 2410.13456](https://arxiv.org/pdf/2410.13456)
- **LeMAJ, Legal LLM-as-a-Judge, Oct 2025.**
  - Method: splits each answer into "Legal Data Points," each tagged Correct, Incorrect, Irrelevant or Missing, and evaluates without reference answers.
  - Correctness, Pearson with human scores: LeMAJ 0.259 on proprietary data and 0.700 on LegalBench. Baselines: DeepEval G-Eval correctness 0.077 and 0.018; BERTScore 0.164 and 0.128.
  - Relevance, Pearson: LeMAJ 0.370 and 0.354, against BLEU-4 0.105 and 0.248.
  - Inter-annotator agreement on correctness: 0.77 when scored manually versus 0.88 with LeMAJ.
  - Source: [arXiv 2510.07243](https://arxiv.org/html/2510.07243v1)
- **VidhikDastaavej protocol.**
  - 3 legal professionals rated blind on a 1–10 scale for factual accuracy ("adherence to instructions, correct legal facts, no hallucination") and completeness. Agreement was measured with ICC, Krippendorff's α and pairwise Pearson.
  - G-Eval (GPT-4o-mini) weighting: factual accuracy 50%, completeness 30%, clarity 20%.
  - Caveat: perfect agreement on the zero-scored models is an artefact of unanimous zeros.
  - BERTScore of about 0.80 for MAW versus about 0.62 for GPT-4o tracked the expert ranking only loosely.
  - Source: [arXiv 2504.03486](https://arxiv.org/html/2504.03486v1)
- **Other free-text legal judging, 2025, from secondary search summaries.** A Brazilian bar-essay study reports "strong correlation" between LLM and human graders ([arXiv 2504.21202](https://arxiv.org/html/2504.21202v1)). GreekBarBench finds that simple span-based rubrics improve alignment with human experts ([arXiv 2505.17267](https://arxiv.org/html/2505.17267v3)). I did not verify exact numbers for either.

### Inferences
- For LawMate, the defensible evaluation design is:
  - fact-level checks of the draft against the source FIR, for example precision of named entities, dates, numbers and sections, as in Deroy's NEPrec/NumPrec;
  - expert rubric scores for factual accuracy and completeness, as in VidhikDastaavej, with ICC or Krippendorff's α reported;
  - optionally, an LLM judge validated against those experts.
- ROUGE and BERTScore should be reported only as secondary metrics. With correlations of 0.07–0.26 against lawyers, they cannot support claims about draft quality.
- A facts-preserving mode can be checked mechanically: verbatim spans should achieve NEPrec and NumPrec of 1.0 by construction, just as extractive methods score 1.0 in Deroy et al. That gives a clean, quantifiable contrast with free generation.

### Gaps
- I found no study that applies FactCC or QAGS specifically to Indian legal drafts, and no Indian study that validates an LLM judge for petitions or complaints against advocates.
- The Hemrajani study reports drafting means only in figures. Exact per-model numbers, including GPT-4's, are not in the text.

## 3. Small/local legal models (7–8B, quantized) versus large models on legal generation

### Takeaway
On legal generation, base or fine-tuned 3–14B models consistently trail frontier models on legal correctness, even when they match or beat them on ROUGE and BERTScore. Domain fine-tuning of 7–8B models on small data, especially at 4-bit, can collapse output entirely. Wrapping or structuring a small model (MAW over LLaMA-3-8B) gave the best factual-accuracy score in one Indian study. No peer-reviewed study measures 4-bit quantization effects on legal drafting.

### Cited Findings
- **VidhikDastaavej.**
  - Base LLaMA-3-8B scored 5.93 on expert factual accuracy versus 6.08 for GPT-4o, and 8.07 with MAW. The SFT versions of LLaMA-3-8B and NyayaShilp-7B scored 0.
  - The authors cite small, imbalanced data and "possibly" 4-bit quantization for the collapse.
  - Source: [arXiv 2504.03486](https://arxiv.org/html/2504.03486v1)
- **SLDS (Swiss headnotes), JUDGE scores (0–100):**

  | Model | Setting | JUDGE |
  |---|---|---|
  | Qwen2.5-14B | fine-tuned | 31.38 |
  | Qwen2.5-7B | fine-tuned | 28.37 |
  | Llama-3.2-3B | fine-tuned | 18.47 |
  | DeepSeek-R1 | one-shot | 42.28 |
  | Claude 3.5 Sonnet | one-shot | 41.25 |
  | GPT-4o | one-shot | 39.70 |

  - On lexical metrics the fine-tuned 14B beat the frontier models: BERTScore 32.48 versus 30.44 for GPT-4o, and ROUGE-L 28.00 versus 25.92.
  - The authors say fine-tuned models "excel in lexical similarity but still fall short in legal correctness, completeness, and structural fidelity."
  - Qualitatively, fine-tuned Qwen introduced incorrect legal references and "inferred conclusions absent from the decision text."
  - Source: [arXiv 2410.13456](https://arxiv.org/pdf/2410.13456)
- **CaseGen.** Legal-specific Chinese models built on weaker or smaller bases (LexiLaw, ChatLaw) scored 1.17–3.41/10, far below Qwen2.5-72B and Claude. The authors suggest continued legal training "may weaken reasoning inherited from the base model" — [arXiv 2502.17943](https://arxiv.org/html/2502.17943v1)
- **Aalap (Mistral-7B)** matches or beats gpt-3.5-turbo on 65% of in-distribution items (31% better, 34% tied) but shows no gain over base Mistral-7B on AIBE or LegalBench — [arXiv 2402.01758](https://arxiv.org/html/2402.01758v1); [HF card](https://huggingface.co/opennyaiorg/Aalap-Mistral-7B-v0.1-bf16)
- **SaulLM-7B.** Legal continued pretraining plus instruction tuning gains about 6 points on LegalBench-Instruct (about 0.61). The base model without instruction tuning (0.38) only equals Llama2-7B-chat — [arXiv 2403.03883](https://arxiv.org/pdf/2403.03883)
- **Deroy et al.** Small domain-fine-tuned abstractive models (LegLED-IN) were more source-consistent than ChatGPT (SummaC 0.855 vs 0.576). ChatGPT had higher named-entity precision (0.917 vs 0.828) — [arXiv 2306.01248](https://arxiv.org/html/2306.01248v2)
- **Hemrajani et al.** In Indian consumer-complaint drafting, Llama 2 was among the weakest, alongside ChatGPT-3.5 and Gemini at about 3.2–3.6/5, and it mishandled headings and jurisdiction clauses — [arXiv 2508.09713](https://arxiv.org/html/2508.09713v1)
- **LawBench.** Of 51 LLMs, legal fine-tuning gave limited gains, and GPT-4 led by a large margin — [arXiv 2309.16289](https://arxiv.org/pdf/2309.16289)
- **Quantization, Indian law.** Quecto-V1 (Feb 2026) is a roughly 124M-parameter GPT-2-style model trained from scratch on the IPC, CrPC and Constitution, quantized to 8-bit GGUF (under 150 MB). It reports a 74% size reduction with less than 3.5% loss of retrieval accuracy. It is a single-author retrieval paper, with no 4-bit or drafting evaluation — [arXiv 2602.16640](https://arxiv.org/abs/2602.16640v1)

### Inferences
- LawMate's observation that the local 8B legal model invents facts fits the literature. Small or quantized models fine-tuned on legal text are the configuration most often reported to hallucinate or collapse (VidhikDastaavej SFT, SLDS fine-tuned Qwen, CaseGen legal LLMs).
- Restricting the model's role (facts verbatim, grounds and relief left to the advocate) is a reasonable mitigation and consistent with the human-in-the-loop recommendations of Deroy et al. and Hemrajani et al.
- Structure-imposing wrappers improved small-model factual accuracy (MAW: 5.93 → 8.07). That suggests LawMate's template- or section-constrained generation is the right direction for an 8B local model.

### Gaps
- I found no peer-reviewed study that compares the same legal model at 4-bit versus 8-bit or FP16 on drafting quality. Evidence for 4-bit effects is anecdotal (blogs) or speculative.
- I found no evaluation of a GGUF/Ollama-served Indian legal model on drafting.

## 4. Translating Indian-language legal text to English for downstream legal tasks

### Takeaway
The main Indian legal MT benchmark, MILPaC, covers English and 9 Indian languages but not Kannada, and it evaluates English→Indic only. It found that law practitioners' preferences diverge from BLEU and similar scores (correlation about 0.1 on FAQ text) and that suitability for legal use lags meaning preservation. I found no published evaluation of Kannada→English legal or FIR translation.

### Cited Findings
- **MILPaC, Mahapatra et al., IIT Kharagpur, arXiv 2023, v2 Nov 2024.**
  - Data: 17,853 parallel text pairs across English and 9 Indian languages: Bengali, Hindi, Marathi, Tamil, Telugu, Malayalam, Punjabi, Oriya and Gujarati. **Kannada is not included.** Subsets are IP-law primers, CCI FAQs and 10 Acts.
  - Systems: Google, Microsoft, IndicTrans (v1), NLLB-1.3B/3.3B, mBART-50, OPUS-MT and GPT-3.5-family models. GPT-3.5 performed relatively poorly and sometimes repeated text.
  - Source: [arXiv 2310.09765](https://arxiv.org/html/2310.09765v2)
- **MILPaC human evaluation and findings.**
  - Protocol: 5 senior LLB/LLM students rated 1,050 pairs (Hindi, Bengali, Tamil, Marathi) on a 1–5 scale for Meaning Preservation, Suitability for Legal Use (SLU) and Fluency.
  - SLU was substantially below meaning preservation on Acts.
  - Practitioners preferred IndicTrans for Acts despite Google's higher automatic scores.
  - Correlation of metrics with human judgments: about 0.1 on CCI-FAQ and about 0.35–0.45 on Acts (above 0.6 for En–Hi). chrF++ correlated slightly better than GLEU.
  - Source: [arXiv 2310.09765](https://arxiv.org/html/2310.09765v2)
- **MILPaC error rates.** Untranslated portions: Google about 10.9%, Microsoft about 7.3%. Legal-terminology mistranslation was highest for IndicTrans at about 5.1%. Consistency (factual mismatch) errors were highest for Google at about 2.4% — [arXiv 2310.09765](https://arxiv.org/html/2310.09765v2)
- **InLegalTrans-En2Indic-1B,** IndicTrans2 fine-tuned on MILPaC. Model-card BLEU, IndicTrans2 → InLegalTrans: Hindi 41.0 → 56.9, Telugu 10.7 → 31.3, Bengali 25.4 → 45.8. These are self-reported and English→Indic only — [HF model card](https://huggingface.co/law-ai/InLegalTrans-En2Indic-1B)
- **IndicTrans2 on Kannada,** general domain (WAT 2021), from a secondary tool page: Kannada→English BLEU 36.3 and English→Kannada 16.7 — [CIIL Anuvadika](https://anuvadika.ciil.org/precaution)
- **JUST-NLP 2025 shared task** (English→Hindi legal MT, IJCNLP-AACL 2025, Mumbai).
  - Data: 60,000 sentence pairs, split 50k/5k/5k, scored with six automatic metrics.
  - Winner: Team SVNIT, by fine-tuning multilingual models including NLLB-200-distilled-1.3B.
  - One team's untuned OPUS-MT baseline scored only 9.39 SacreBLEU before fine-tuning.
  - Sources: [ACL 2025.justnlp-main.3](https://aclanthology.org/2025.justnlp-main.3); [arXiv 2512.18593](https://arxiv.org/pdf/2512.18593)

### Inferences
- LawMate's Kannada FIR → English step has no legal-domain benchmark to cite. The reasonable proxies are the general Kannada→English IndicTrans2 scores and MILPaC's error taxonomy. For downstream drafting, the most relevant MILPaC categories are untranslated spans, mistranslated terminology and factual mismatch.
- Because metric–human correlation is so low in legal MT, LawMate should check translated FIR facts (names, dates, places, sections, amounts) for entity and number fidelity rather than rely on BLEU.

### Gaps
- No Kannada legal parallel corpus or FIR translation evaluation was found.
- MILPaC's v2 paper does not report IndicTrans2 baselines; the IndicTrans2 legal numbers come only from a downstream model card.
- Indic→English (the direction LawMate needs) is not benchmarked in MILPaC.

## 5. Practical deployments: SUVAS/SUPACE, e-Courts translation, commercial Indian drafting tools

### Takeaway
Official Indian court AI is limited to assistive translation (SUVAS, now 18 languages), transcription, filing-defect detection and research aids. SUPACE was still "experimental" and not in regular use as of Feb 2026. No official or independent accuracy figures exist for SUVAS translations or for commercial Indian drafting tools; quality control rests on human-led AI translation committees and on vendor claims.

### Cited Findings
- **PIB backgrounder, 11 Feb 2026.**
  - SUVAS, with the NIC (National Informatics Centre), translates SC judgments into 18 Indian languages, hosted on e-SCR. "Supreme Court and High Court AI Translation Committees oversee quality," and "AI use remains assistive."
  - SUPACE "remains in an experimental stage and is not yet deployed for regular judicial use."
  - LegRAA is a research aid "with no role in recommending outcomes or drafting judgments."
  - ASR-SHRUTI (dictation) and PANINI (translation) are in Digital Courts 2.1.
  - An SC registry e-filing defect checker built with IIT Madras is in pilot with a limited group of Advocates-on-Record.
  - e-Courts Phase III has an outlay of ₹7,210 crore that includes AI.
  - Source: [PIB, "From Digitisation to Intelligence"](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/feb/doc2026211785401.pdf)
- **SUVAS history and High Court use.** SUVAS launched in 2019 for 9 vernacular languages ([Deccan Herald](https://www.deccanherald.com/india/software-to-translate-sc-judgments-in-9-languages-784940.html)). Patna HC launched a SUVAS Cell portal ([LiveLaw](https://www.livelaw.in/news-updates/patna-high-court-launches-dedicated-web-portal-suvas-cell-297073)). Allahabad HC made 1 lakh judgments available in Hindi through AI-assisted translation ([LiveLaw](https://www.livelaw.in/news-updates/allahabad-high-court-makes-1-lakh-judgments-available-hindi-through-ai-assisted-translation-554106)).
- **SUVAS volume figures conflict across secondary reports.** Counts include about 36,000 judgments into Hindi, about 42,765–47,000 into other languages, and a total of 83,783 as of Mar 2025. I could not reconcile them with a primary source. The PIB document gives no counts — [PIB](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/feb/doc2026211785401.pdf)
- **Commercial tools.**
  - jhana.ai says its agents cite at paragraph level and use "verifier models" to catch hallucinated or overruled citations. This is a vendor claim with no published accuracy ([LegalTechnologyHub](https://www.legaltechnologyhub.com/vendors/jhana/)).
  - Lexlegis.ai's founder claims "no hallucination" ([YourStory, Oct 2024](https://yourstory.com/2024/10/better-call-a-chatbot-industry-insiders-ai-legal-tech)).
  - I found no independent accuracy evaluation of any Indian commercial drafting tool, including SpotDraft.

### Inferences
- LawMate's design (assistive, with an advocate deciding grounds and relief) mirrors the official Indian judicial stance: AI assists, humans validate, and drafting authorship is preserved. This alignment is worth stating in the paper.
- The lack of public accuracy figures for SUVAS and commercial tools is itself a gap LawMate can point to when it reports measured accuracy.

### Gaps
- No primary-source accuracy, BLEU or error-rate data exists for SUVAS or for e-Courts translation, and no documented SUVAS translation error case was found.
- No reported accuracy exists for SUPACE, which is not in regular use.
- I found no Karnataka HC or Kannada-specific court translation statistics.
