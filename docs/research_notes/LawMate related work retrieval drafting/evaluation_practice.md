# Evaluation practice in legal IR and small-scale IR evaluation: relevance judgments, LLM assessors, pooling, synthetic collections, tiny-training-set learning to rank

Scope: a related-work note for a paper whose evaluation has:
- 30 synthetic Kannada FIRs;
- 455 graded FIR–judgment pairs on a 0–3 scale, pooled from the top 5 of several systems;
- P@5 and nDCG@5;
- nested cross-validation of a learned reranker;
- a separate synthetic benchmark of 298 generated FIRs and 1,788 generated case summaries (6 per FIR), with relevance fixed by construction.

Written November 2026. To avoid duplication, this file **adds to** two earlier notes:
- `research_notes/LawMate novelty and publication readiness/evaluation_norms.md` covers AILA 2019 (40 test queries, citation-based labels), LeCaRDv2 (41 experts, 3 per item, kappa 0.5190), IL-PCR, COLIEE, CLERC, the IR-book kappa bands, Voorhees 2000, Voorhees & Buckley 2002, Webber/Moffat/Zobel 2008, Sakai's topic-set-size work, Zobel 1998, bpref, condensed lists, Rahmani et al. 2024 (τ 0.8151/0.8568), Clarke & Dietz, Soboroff and the NLLP/JURIX calls.
- `research_notes/LawMate publishability with 4210 results/reporting_norms.md` covers Fuhr 2017/2020, Sakai 2014 on effect sizes and CIs, Carterette 2015, the NTCIR-14 topic-set-size table (45 topics for a 0.10 nDCG@10 gap), Faggioli et al.'s "human verification" spectrum, the qualitative findings of the TREC 2024 RAG hybrid-assessment study, the Tropes paper, AILA 2020 (10 test queries), ILDC, and publisher integrity rules.

This file supplies the **numbers** those notes lack: kappa and τ for LLM assessors, circularity effects, subsampling effects, test behaviour at small n, synthetic-collection agreement, and LTR overfitting. Items not re-verified this session are tagged [unverified].

Project context: the project's own records disagree on who produced the 0–3 grades (LLM first pass with human review, or lawyers only). How the paper positions itself against the literature below depends on which account is correct. `reporting_norms.md` Q4 covers that question; this file does not settle it.

---

## Q1. Relevance judgments in legal IR: who judges, how much they agree, what it costs

### Takeaway
Most large legal retrieval benchmarks avoid human relevance grading altogether and use citation links (AILA, COLIEE, IL-PCR, CLERC). Where legal experts do label, agreement is either moderate (LeCaRDv2 kappa 0.519 with three experts per item) or not reported at all (BSARD: six jurists, no double annotation or kappa reported). The reason is cost: BSARD's own estimate values its labels at over €105,000. Moderate expert agreement is normal in legal relevance, so a 0–3 grading study with a reported agreement statistic is above the field's median for transparency.

### Cited Findings
- **BSARD (Louis & Spanakis, ACL 2022)** — [ar5iv of arXiv 2108.11792](https://ar5iv.labs.arxiv.org/html/2108.11792)
  - Annotators: "A total of six Belgian jurists from Droits Quotidiens contributed to annotating the questions." All hold Belgian law degrees and have years of legal advisory experience.
  - Agreement: the paper reports no double annotation and no inter-annotator agreement figure.
  - Cost: the authors estimate 5–20 minutes per question at €200/hour, giving "an estimate of the pecuniary value of those labeled questions [of] over €105,000".
  - Split: 886 training and 222 test questions.
- **BSARD scale:** more than 1,100 French legal questions from Belgian citizens, against about 22,600 articles drawn from 32 Belgian codes. — [HF papers page](https://huggingface.co/papers/2108.11792); [ACL Anthology 2022.acl-long.468](https://preview.aclanthology.org/setup/2022.acl-long.468)
- **LeCaRD v1 (SIGIR 2021):**
  - Size: 107 query cases, more than 43,000 candidates, 100 candidates per query.
  - Graded 0–3 scale: 0 = no relevance; 1 = Material Facts relevant but Legal Facts not; 2 = Legal Facts relevant but Material Facts not; 3 = both relevant.
  - This description comes from Ma et al.'s restatement of the dataset. — [Ma et al., arXiv 2403.18405 v2, §4.1](https://arxiv.org/pdf/2403.18405v2.pdf)
  - LeCaRDv2 says the v1 criteria "only focus on the factual part". — [LeCaRDv2, arXiv 2310.17609](https://arxiv.org/pdf/2310.17609)
- **LeCaRDv2 annotation detail** (beyond what `evaluation_norms.md` already has):
  - Training: a criminal-law PhD who wrote the criteria corrected annotators on example cases, and "only annotators who have passed the training are allowed to perform official annotation".
  - Rationales: annotators also had to highlight the key content that drove each judgment.
  - Overall-relevance Kappa = 0.5190, with the final label being the average of three annotators. — [LeCaRDv2, arXiv 2310.17609](https://arxiv.org/pdf/2310.17609)
- **Ma et al. on subjectivity in human legal labels:** they found "a significant degree of subjective judgment in the human judgments of Material Facts". They attribute it to the fact that "human labels do not originate from a single individual", and say the bias "is more likely to manifest in Material Fact, due to the arbitrary forms of writing it". — [arXiv 2403.18405 v2](https://arxiv.org/pdf/2403.18405v2.pdf)
- **Human–human agreement benchmarks from general IR**, as compiled by Thomas et al.:
  - crowd workers 0.24–0.52 and lab workers 0.58 (Damessie et al.);
  - 0.52 between two groups of trained assessors (Cormack et al.);
  - 0.26–0.40 in Faggioli et al. — [Thomas et al., arXiv 2309.10621 v3](https://arxiv.org/html/2309.10621v3)
- **TREC 2024 RAG** had no human–human agreement baseline at all. The paper "is missing a comparison between two human assessors" because of "budget and time limitations". — [Upadhyay et al., arXiv 2411.08275](https://arxiv.org/html/2411.08275)
- **FIRE AILA 2019** justified citation-derived labels because "actually involving legal experts ... would have required a significant amount of financial resources and time". — [CEUR-WS Vol-2517](https://ceur-ws.org/Vol-2517/T1-1.pdf) (already in `evaluation_norms.md`)

### Inferences
- **Calibration for the paper's own agreement figure.** Published expert legal relevance agreement sits around kappa 0.5 (LeCaRDv2 0.519; Cormack et al.'s trained TREC assessors 0.52). Any agreement figure for the 455 pairs should be read against that band, not against the 0.8 "good agreement" line, and the paper can say so with these citations.
- **Which statistic to report.** Report the statistic at the decision threshold actually used for P@5 (binary), alongside any weighted kappa. LeCaRDv2 reports only one kappa and does not specify the variant, and reviewers notice that kind of ambiguity.
- **The 0–3 scale has legal precedent.** LeCaRD's own 0–3 scale is graded, with grades meaning "material facts vs legal facts". If the paper's 0–3 grades have different semantics (for example graded topical/legal relevance), state the mapping. A reader familiar with LeCaRD may otherwise assume the LeCaRD meaning.
- **BSARD's cost estimate supports a design choice.** It is a citable justification for small expert-graded sets and for spending a judging budget on 30 queries × depth 5.

### Gaps
- No inter-annotator kappa was found for LeCaRD v1, BSARD, COLIEE (citation-based), or AILA (citation-based). The absence for BSARD is confirmed from the paper.
- No inter-annotator agreement figures were retrieved for TREC Legal Track or e-discovery responsiveness (Grossman & Cormack 2011; Roitblat et al. 2010). [unverified] leads only.
- No Indian-law study reporting expert–expert kappa on FIR-to-judgment or fact-to-precedent relevance was found.

---

## Q2. LLMs as relevance assessors: agreement numbers, legal-domain evidence, and circularity

### Takeaway
Across studies, LLM judges agree only fairly with humans at the **label** level:
- UMBRELA (GPT-4o): kappa 0.31–0.37 on 4 grades, 0.42–0.50 binary.
- Thomas et al.: 0.20–0.64 depending on prompt.
- TREC 2025 RAG judgment task: best kappa about 0.21.

Yet they reproduce **system rankings** well over many runs (Kendall τ 0.77–0.94). That ranking agreement degrades sharply at the top of the leaderboard (τ 0.51 for the top 20), for hard queries (τ about 0.42–0.44), and when the judging LLM is also part of the systems being judged (top-5 τ −0.40).

The one legal study (Ma et al., LeCaRD) reports GPT-3.5 kappa of 0.62–0.67 against expert labels, using an expert-designed few-shot workflow. Open 7B models score 0.25–0.44.

### Cited Findings
**Thomas, Spielman, Craswell, Mitra (Bing; arXiv 2309.10621, v3 16 May 2024)** — [arXiv HTML v3](https://arxiv.org/html/2309.10621v3)
- Venue: SIGIR 2024 per `reporting_norms.md`; the arXiv page lists only a preprint, so the venue was not re-verified this session.
- Data and setup:
  - TREC-Robust 2004: 250 topics, a stratified sample of 3,000 pairs (1,000 per label).
  - The LLM outputs a 0–2 score, binarised for kappa.
  - 32 prompt variants produced 96,000 labels.
- Agreement depends heavily on the prompt:
  - κ ranges "from as low as 0.20 (prompt 'R—M') to 0.64 (prompt '-DNA-')"; the best prompt's Table 1 value is 0.64 ± 0.02. The text elsewhere gives 0.62 as the top of the range, an internal inconsistency.
  - Across 42 paraphrases of one prompt, mean κ runs from 0.50 to 0.72.
- System-ranking agreement over 110 runs: "τ from 0.77 (MAP@100) to 0.86 (P@10)".
- Ranking the **hardest queries** agrees much less: τ 0.42–0.44, RBO 0.40–0.48.
- Cost relative to a typical crowd worker: LLM ×1/20 cost and ×10 throughput, with +28% accuracy versus +19% for the best crowd and +24% for employees.
- The Bing ground truth was about 2.5M searcher-feedback pairs.

**UMBRELA (Upadhyay, Pradeep, Thakur, Craswell, Lin; arXiv 2406.06519, 2024; GPT-4o reproduction of the Bing prompt)** — [arXiv HTML](https://arxiv.org/html/2406.06519v1)
- Label-level Cohen's κ against TREC DL qrels:

  | Track | 4-grade κ | Binary κ |
  |---|---|---|
  | DL 2019 | 0.3613 | 0.4989 |
  | DL 2020 | 0.3506 | 0.4496 |
  | DL 2021 | 0.3730 | 0.4917 |
  | DL 2022 | 0.3362 | 0.4217 |
  | DL 2023 | 0.3081 | 0.4176 |

  The authors call this "fair agreement".
- System-ranking agreement on nDCG@10: Kendall τ 0.8728–0.9435 and Spearman ρ 0.9729–0.9923.
- Per-label accuracy against human labels: about 75% for grade 0, then about 50%, 30% and 45% for grades 1, 2 and 3. Middle grades are where LLM and human disagree most.

**TREC 2024 RAG hybrid-assessment study (Upadhyay et al., arXiv 2411.08275)** — [arXiv HTML](https://arxiv.org/html/2411.08275). This adds numbers to the qualitative summary in `reporting_norms.md`.
- Scale: 301 topics, 77 runs from 19 teams, pool depth 20. The human conditions covered 27, 29 and 30 topics.
- Run-level Kendall τ for UMBRELA against each human condition:

  | Human condition | nDCG@20 | nDCG@100 | Recall@100 |
  |---|---|---|---|
  | Fully manual | 0.890 | 0.944 | 0.929 |
  | Manual with filtering | 0.885 | 0.922 | 0.931 |
  | Manual post-editing | 0.867 | 0.943 | 0.919 |

- **Topic-subsampling result (relevant to 30 queries):** with about one third of the topics (about 9–10), τ for nDCG@20 against fully manual judgments fell to 0.768 ± 0.08; with two thirds it was 0.811 ± 0.06. The figures come from 100 Monte Carlo trials with 95% CIs.
- UMBRELA pre-filtering cut the assessment pool by "roughly 40%".
- Post-editors downgraded 182 passages from grade 3 to 2 and 4 passages from 3 to 0.
- Only one LLM and one prompt were tested.

**Clarke & Dietz, "LLM-based relevance assessment still can't replace human relevance assessment" (arXiv 2412.17156, v3 Jan 2026)** — [arXiv HTML v3](https://arxiv.org/html/2412.17156v3)
- Agreement collapses at the top of the leaderboard. τ between UMBRELA and manual judgments is 0.84–0.85 for the top 60 systems but "drops to 0.51 (24% swaps) among the top 20 systems", and is 0.56 for the top 15.
- **Circularity experiment.** When UMBRELA is used as both reranker and evaluator:
  - τ falls to 0.63 for the top 60, 0.44 for the top 20, 0.38 for the top 10, and **−0.40 for the top 5**;
  - "Twelve systems scored above 0.95 NDCG under Umbrela but only 0.68 to 0.72 under manual judgments."
- **Gaming.** A run (uwc1) built to exploit the LLM judge ranked "5th" under automatic assessment and "28th" under manual assessment.
- Position: "A true gold standard must originate from human assessments."

**Balog, Metzler, Qin, "Rankers, Judges, and Assistants" (SIGIR 2025; arXiv 2503.19092, v2 9 Jul 2025)** — [arXiv](https://arxiv.org/abs/2503.19092)
- Claims "the first empirical evidence of LLM judges exhibiting significant bias towards LLM-based rankers", plus limited ability to distinguish subtle performance differences.
- Finds no bias against AI-generated content.
- Described as preliminary; effect sizes are not in the abstract.

**LLMJudge challenge (LLM4Eval @ SIGIR 2024; Rahmani et al., arXiv 2408.08896)** — [arXiv HTML](https://arxiv.org/html/2408.08896v1)
- Built on TREC DL 2023 passages: 25 dev and 25 test queries, 4,414 test passages, 39 labeler submissions.
- "Labelers exhibit low variability in Kendall's τ but greater variability in Cohen's κ": "while labelers generally agree on rankings, their exact labels are less consistent."
- Numeric κ and τ ranges are given only in a figure, not in the text.
- Workshop report: [arXiv 2408.05388](https://arxiv.org/pdf/2408.05388)

**TREC 2025 RAG Track overview (arXiv 2603.09891, March 2026)** — [arXiv HTML](https://arxiv.org/html/2603.09891v1)
- The track added a Relevance Judgment (RJ) task. NIST judged on a 0–4 scale against sub-narratives, but only for "the three highest priority submissions from each group" and 22 of the 105 narratives.
- Automatic qrels came from an ensemble of GPT-4.1, Gemini 2.5 Pro, Qwen3-32B and GPT-OSS.
- Best RJ submissions against NIST labels:
  - gpt-oss-120b: agreement 0.34, κ 0.21;
  - gemini_2_5_pro: agreement 0.29, κ 0.15;
  - gpt_4-1: agreement 0.18, κ 0.15.
- Organisers: "automated relevance judgment remains a challenging task with limited agreement relative to human assessors, even among the best-performing runs."
- Run-level agreement was described as strong, but weaker at narrative level.
- Narratives and sub-narratives were themselves LLM-generated (GPT-4.1 / GPT-4.1 nano) and then post-edited by humans.

**Legal domain: Ma, Chen, Chu, Mao, "Leveraging LLMs for Relevance Judgments in Legal Case Retrieval" (arXiv 2403.18405, v2; venue header is a placeholder)** — [arXiv PDF v2](https://arxiv.org/pdf/2403.18405v2.pdf)
- Workflow: staged few-shot (adaptive demo matching, fact extraction, fact annotation) on LeCaRD. Material Facts and Legal Facts are judged separately.
- Evaluation: the top 30 candidates per query, with GPT-3.5-0613 at temperature 0.4.
- Table 1, Cohen's κ against gold labels:

  | Model | Legal Facts κ | Material Facts κ |
  |---|---|---|
  | GPT-3.5 | 0.67 | 0.62 |
  | Llama-2-7B | 0.41 | 0.25 |
  | Qwen-2-7B | 0.44 | 0.29 |
  | Llama-2-7B, fine-tuned on 2k GPT-3.5-labelled pairs | 0.63 | 0.55 |
  | Qwen-2-7B, fine-tuned on 2k GPT-3.5-labelled pairs | 0.69 | 0.60 |

- The demonstration set was built from **40 LeCaRD query cases**, each with four associated cases at different gold-standard relevance levels.
- The workflow could, in principle, generate "over 50 million pairs" of labels. Training retrievers on 20k LLM-labelled pairs raised NDCG@30, for example SAILER from 0.9223 to 0.9606.

**Position papers already summarised elsewhere** (not repeated here): Faggioli et al. (ICTIR 2023, "human verification", circularity warning), Soboroff (IRR 2025, "LLM as ceiling"), Dietz et al. "Tropes" (2025). See `reporting_norms.md` Q4.

### Inferences
- **Label-level vs system-level.** The consistent pattern (UMBRELA, LLMJudge, Thomas, TREC 2025) is mediocre label agreement (κ 0.2–0.5) alongside high run-level τ (0.8–0.94). That high τ is measured over **dozens of diverse runs and 25–300 topics**. The paper compares a handful of closely related systems on 30 queries, which is the regime where Clarke & Dietz (top-k τ 0.38–0.56) and Upadhyay et al.'s subsampling (τ 0.77 with about 10 topics) show agreement eroding. The reassuring run-level results therefore do not transfer to this setting.
- **Circularity is the specific risk** if any grading LLM, or a close relative, is also used in the pipeline: translation, section extraction, summary generation, or the learned reranker's features. The Clarke & Dietz top-5 τ of −0.40 under circular use is the strongest number to cite. The synthetic benchmark is more exposed than the graded set: if the 1,788 summaries were generated by the same LLM family that powers any ranker, "relevance fixed by construction" can reward stylistic or lexical overlap with the generator rather than legal relevance. Balog et al. show LLM judges favour LLM rankers; the analogous generator–ranker effect for constructed relevance is an inference, not a cited finding.
- **Ma et al. are the closest legal precedent but not a clean one.**
  - Their κ 0.62–0.67 uses an expert-built workflow, a top-30 window and Chinese criminal cases.
  - The demonstrations come from LeCaRD itself, so test leakage is possible: this is an inference, since the paper does not state whether demo queries were excluded from the 107 evaluated.
  - The result is one model and one dataset, with numbers read from a preprint table.
  - Cite them as evidence that LLM legal judgments can reach expert-level κ **with heavy expert scaffolding**, not as validation of zero-shot LLM grading.
- **If any LLM grading is part of the 455-pair process**, the most defensible framing, consistent with TREC 2024/2025 practice, is: report label-level κ against a blind human subset; name the model and prompt; state whether the judging model appears in any evaluated system; and avoid claiming fine-grained differences between top systems.

### Gaps
- No legal-domain study was found that tests **circularity** (an LLM judge favouring an LLM-based legal ranker) or reports system-ranking τ for LLM-judged legal qrels.
- No study of LLM relevance judgments on Indian or Kannada legal text, or on cross-lingual FIR-to-judgment pairs, was found.
- Balog et al.'s numeric bias magnitude was not extracted. Alaofi et al. (2024) on fooling LLM judges with injected query terms is cited only through Clarke & Dietz. [unverified]
- The TREC 2025 RAG run-level τ values (described as strong) were not given numerically in the extracted text.
- Thomas et al.'s SIGIR 2024 venue was not re-verified this session.

---

## Q3. Pooling depth, unjudged documents, and reporting with 30 queries

### Takeaway
`evaluation_norms.md` and `reporting_norms.md` already cover depth-5 pooling, bpref, condensed lists and bounds. The new evidence here is on **tests and stability at small n**:
- Urbano et al. (SIGIR 2019, over 500M simulated p-values) recommend the paired t-test or permutation test and say Wilcoxon and sign tests "should be discontinued for being unreliable". Bootstrap-shift tests are "overconfident" at small samples.
- Directional (Type III) errors reach about 2% for P@10-type measures with small topic sets.
- Subsampling to about 10 topics drops judge-agreement τ to about 0.77.

For 30 queries, the defensible reporting package is a per-query paired t-test or permutation test, effect sizes with CIs, Holm correction over the pre-declared comparisons, and an explicit minimum-detectable-difference statement.

### Cited Findings
- **Urbano, Lima & Hanjalic, SIGIR 2019** — [ar5iv of arXiv 1905.11096](https://ar5iv.labs.arxiv.org/html/1905.11096); record at [ir.webis.de](https://ir.webis.de/anthology/2019.sigirconf_conference-2019.53)
  - Type I error: the t-test and permutation test "maintain a Type I error rate of just 0.05" at n = 50, α = 0.05, and "the t-test is remarkably close to ideal behavior even with small sample sizes".
  - Bootstrap: 0.059 two-tailed at n = 50, and "similarly overconfident, but it approaches the expected behavior as the sample size increases".
  - "The Wilcoxon and sign tests are consistently making more errors than expected, specially at low α levels."
  - Power: "the bootstrap test is nearly consistently the most powerful, specially with small samples". The sign test is least powerful. The t, permutation and Wilcoxon tests are similar.
  - Type III errors are "not negligible, and for measures like P@10 and RR, or small topic sets, it can be as high as 2%".
  - Recommendations: they "strongly recommend the use of the t-test for typical hypotheses pertaining to mean system effectiveness". They "agree with previous work in that the Wilcoxon and sign tests should be discontinued for being unreliable", and also recommend discontinuing bootstrap-shift.
  - Separate results for n = 25 were not reported in the extracted text.
- **Topic subsampling and assessor-agreement stability** (TREC 2024 RAG): run-ranking τ for nDCG@20 is 0.890 with all topics, 0.811 ± 0.06 with 2/3, and 0.768 ± 0.08 with 1/3. — [arXiv 2411.08275](https://arxiv.org/html/2411.08275)
- **Hardest-query identification** is much less stable than run ranking: τ 0.42–0.44 versus 0.77–0.86 (Thomas et al.). This matters for per-query or per-offence breakdowns. — [arXiv 2309.10621 v3](https://arxiv.org/html/2309.10621v3)
- **Shallow pools in a current TREC track:** TREC 2024 RAG pooled to depth 20, and a pre-filtering LLM removed about 40% of the pool before human judging. — [arXiv 2411.08275](https://arxiv.org/html/2411.08275)
- **Partial judging in a current TREC track:** TREC 2025 RAG judged only the top-priority runs per group and 22 of 105 narratives. Partial, priority-based pooling is current practice at TREC, not only in small studies. — [arXiv 2603.09891](https://arxiv.org/html/2603.09891v1)
- **Already in the earlier notes, not repeated here:**
  - Zobel 1998 (unjudged = non-relevant "questionable"; 50–70% of relevant documents found);
  - Buckley & Voorhees 2004 (bpref);
  - Sakai's condensed lists (not robust when judgments are biased to top-of-pool);
  - Voorhees, Soboroff & Lin 2022 (τ > 0.99 after re-pooling TREC-8);
  - Webber/Moffat/Zobel 2008 (many shallow topics beat few deep ones for a fixed budget);
  - the NTCIR-14 table (45 topics for a 0.10 nDCG@10 gap at 80% power);
  - Fuhr's multiple-testing rule.

### Inferences
- **Test choice.** If the paper uses Wilcoxon signed-rank (the earlier LawMate rounds did), Urbano et al. is the citation a reviewer will raise. Report the paired t-test (or a randomisation/permutation test) as primary, with Wilcoxon at most as a robustness check. Apply Holm across the pre-declared comparisons.
- **Discreteness.** P@5 over 30 queries moves in steps of 1/150 ≈ 0.0067. nDCG@5 on a 0–3 scale with depth-5 pools is also coarse, and many per-query differences will be exactly zero. Ties hurt Wilcoxon specifically, which is another reason to prefer t or permutation tests (author inference).
- **Confidence intervals.** Use a paired bootstrap percentile or BCa interval on the mean per-query difference as a *descriptive* CI. Urbano's result is about the bootstrap-shift *test* being overconfident at small n, so do not base significance claims on it. Report the CI width; with 30 queries it will typically be ±0.06–0.10 nDCG@5 for these effect sizes (author estimate, to be computed from the real data).
- **Per-offence breakdowns** (for example the murder vs cheating subsets) rest on 3–12 queries each. Report them as descriptive only; Thomas et al.'s τ of about 0.43 for "hardest queries" shows how unstable query-level conclusions are even with 250 topics.
- **Depth-5 pooling and the learned reranker.** A reranker trained and evaluated in nested CV re-orders candidates. Any candidate it lifts into the top 5 from outside the union of pooled top-5s is unjudged. Report judged@5 for every reranker fold and configuration, and give lower and upper bounds. This is a direct application of the earlier notes' Q3 to the new system.

### Gaps
- Carterette, "Multiple testing in statistical analysis of systems-based IR experiments" (TOIS 2012), and Sakai's randomised Tukey HSD were not opened this session. [unverified] Both are standard citations for multiple-comparison control across many runs.
- Sakai's 2006 work on bootstrap-based evaluation of metrics' discriminative power was not opened. [unverified]
- No source gives numeric Type I or Type II rates for n = 30 specifically. Urbano's simulation results for small n were described only qualitatively in the extracted text.

---

## Q4. Synthetic queries and synthetic test collections: do rankings agree with human-judged ones?

### Takeaway
LLM-built test collections reproduce human system rankings well at scale:
- Rahmani et al. 2024: τ 0.8151 with human judgments, 0.8568 fully synthetic.
- SynDL (WWW 2025): τ 0.8571 for nDCG@10 and 0.8286 for nDCG@100 on 37 DL-19 systems, with identical top-5 order on DL-23.
- Neither found clear bias toward GPT-based systems.

Absolute scores are inflated, though, and every result is on MS MARCO/TREC DL passages, preliminary, and evaluated over dozens of runs. Simulated known-item topics, the closest analogue to "relevance fixed by construction", have a longer history: Azzopardi et al. found naive simulated queries performed noticeably worse than real ones until generation was refined. No study validating a fully generated **query + document** legal benchmark against human-judged legal retrieval was found.

### Cited Findings
- **Rahmani et al., "Synthetic Test Collections for Retrieval Evaluation" (SIGIR 2024)**: τ 0.8151 for synthetic queries with human judgments, 0.8568 for fully synthetic, and scores "consistently higher on synthetic collections". This is in `evaluation_norms.md` Q4. — [arXiv 2405.07767](https://arxiv.org/html/2405.07767v1)
- **SynDL (Rahmani, Wang, Yilmaz, Craswell, Mitra, Thomas; The Web Conference 2025; arXiv 2408.16312)** — [arXiv HTML v2](https://arxiv.org/html/2408.16312v2); venue via [search result listing](https://arxiv.org/abs/2408.16312v3)
  - Scale: 1,988 queries from TREC DL 2019–2023, mixing human-written and synthetic queries, with 637,063 GPT-4-judged pairs (320.45 per query).
  - Ranking agreement: Kendall τ against human qrels on DL-19 (37 systems) = 0.8571 for nDCG@10 and 0.8286 for nDCG@100.
  - For the top five DL-23 runs under nDCG@100, "the two ranking orders are identical".
  - Bias: "GPT-based systems do not get higher ranks."
  - Caveats: the authors call the analysis "preliminary"; only DL-19 correlations are in the main text; GPT-4 spreads labels roughly equally between "highly" and "perfectly" relevant, whereas humans are "more sensitive to giving perfectly relevant judgments".
  - The extracted Table 2 and Table 3 nDCG values are inconsistent (about 0.087 vs about 0.70), so verify before quoting absolute scores.
- **DL-23 as a mixed collection:** DL-23 includes "500 synthetic queries generated by GPT-4 and T5 models with 250 synthetic queries each". The LLMJudge challenge is built on it. — [SynDL](https://arxiv.org/html/2408.16312v2); [LLMJudge, arXiv 2408.08896](https://arxiv.org/html/2408.08896v1)
- **TREC 2025 RAG used LLM-generated topics officially.** Narratives were produced from query clusters by LLMs because manual creation was "cumbersome", and sub-narratives came from GPT-4.1 / GPT-4.1 nano, "post-edited" by humans when necessary. — [arXiv 2603.09891](https://arxiv.org/html/2603.09891v1)
- **Simulated known-item topics (relevance fixed by construction)**
  - Azzopardi & de Rijke (SIGIR 2006) asked whether simulated known-item queries evaluate systems like real queries, and reported they can give a comparable indication of system performance. — [PDF](https://www.dcs.gla.ac.uk/~leif/papers/azzopardi2006simulatedqueries.pdf)
  - Azzopardi, de Rijke & Balog (SIGIR 2007, six European languages, DOI 10.1145/1277741.1277820) found simulated topics from existing models performed noticeably worse than manual topics. A refined model with better document and term selection produced topics "comparable to real known-item topics". In Hungarian and German, simulated queries used higher-document-frequency (less discriminative) terms than manual ones. — [bibtex record](https://bibtex.github.io/SIGIR-2007-AzzopardiRB.html); [summary](https://liner.com/review/building-simulated-queries-for-knownitem-topics-analysis-using-six-european). Findings are from secondary summaries; the correlation statistics were not extracted.
- **InPars / Promptagator** generate synthetic queries to *train* retrievers, not to evaluate them. InPars used GPT-3 few-shot generation and InPars-v2 used GPT-J. — [InPars Toolkit, arXiv 2307.04601](https://arxiv.org/pdf/2307.04601)
- **Rahmani et al., as summarised in the same search:** bias from synthetic collections "could be significant for absolute system performance, but may not be as significant when comparing relative system performance". — [arXiv 2405.07767](https://arxiv.org/abs/2405.07767)
- **Ma et al. in the legal domain** used LLM-labelled synthetic pairs (2k–40k) to *train* LeCaRD retrievers, not to evaluate them. — [arXiv 2403.18405](https://arxiv.org/pdf/2403.18405v2.pdf)

### Inferences
- **The synthetic benchmark is a different object from the published collections.** It has 298 generated FIRs, 1,788 generated summaries (exactly 6 per FIR) and relevance fixed by construction. Rahmani, SynDL and LLMJudge synthesise *queries or labels* over a **real** corpus. The paper's benchmark synthesises **both queries and documents**, so it is closer to the simulated known-item tradition (Azzopardi et al.) and to controlled "needle" tests than to a test collection. Frame it as a **controlled diagnostic benchmark** that isolates specific capabilities (for example section matching or fact matching), not as a proxy for real-corpus effectiveness.
- **Validate it the way the literature validates synthetic collections.** Report Kendall τ (or Spearman) between system rankings on the synthetic benchmark and on the 30-FIR human-graded set, and show the scatter.
  - With only a handful of systems, τ is very coarse. With 5 systems there are 10 pairs, so each discordant pair moves τ by 0.2, and τ = 0.6 means 2 swaps. Report the number of discordant pairs, not just τ (author arithmetic).
  - Rahmani/SynDL τ values of about 0.83–0.86 were computed over 37+ systems and are not comparable to τ over 5 systems.
- **Expect inflated absolute scores.** By-construction relevance has no ambiguous middle grades, and generated summaries share the generator's vocabulary with generated FIRs. Report synthetic-benchmark scores separately and never pool them with the human-graded numbers.
- **The generator–ranker circularity check is essential.** If the FIR and summary generator, or a close relative, is also an encoder, reranker or translator in any evaluated system, that system can win by matching the generator's style. Mitigations:
  - name the generator;
  - report results for systems with and without generator-family components;
  - include a lexical baseline (BM25) as a canary: if BM25 scores implausibly high on the synthetic set, constructed relevance is leaking through surface overlap (the Azzopardi document-frequency finding is the analogous effect).
- **Hard negatives.** Six summaries per FIR fixed by construction implies some designed graded or near-miss items. Describe how distractors were generated (same offence and different facts, same facts and different sections, and so on), because the benchmark's difficulty depends almost entirely on that design.

### Gaps
- No published legal-domain synthetic test collection with LLM-generated queries **and** documents, validated against human-judged legal retrieval, was found.
- Azzopardi et al.'s numeric ranking correlations were not extracted, and Berendsen et al. (2012) on pseudo test collections for learning to rank was not opened. [unverified]
- No source was found quantifying the generator–ranker bias for constructed (not judged) relevance.
- SynDL's absolute-score tables appear inconsistent, as noted above.
- Promptagator details (few-shot examples per task) came from a search snippet only and are not cited as fact.

---

## Q5. Learning to rank on tiny training sets: nested cross-validation, test-collection overfitting, adaptive reuse

### Takeaway
The ML methodology literature is clear that choosing hyperparameters or models with the same cross-validation used to report performance gives optimistically biased estimates. Cawley & Talbot (JMLR 2010) show the bias can be "of comparable magnitude to differences in performance" between learning algorithms. Nested CV is the standard fix.

Theory on adaptive reuse of a holdout (Dwork et al., Science 2015) says safe reuse scales with holdout size. An empirical meta-analysis of 120 Kaggle competitions (Roelofs et al., NeurIPS 2019) found little adaptive overfitting, but those holdouts held thousands of examples, not 30 queries. In IR, the training-set evidence (Yilmaz & Robertson 2009) favours many shallowly judged queries over few deeply judged ones.

### Cited Findings
- **Cawley & Talbot, "On over-fitting in model selection and subsequent selection bias in performance evaluation", JMLR 11(70):2079–2107, 2010** — [JMLR](https://www.jmlr.org/papers/v11/cawley10a.html)
  - Variance of the model-selection criterion matters: "a low variance is at least as important" as unbiasedness, because non-negligible variance allows over-fitting in model selection.
  - Magnitude: the resulting degradation can be "surprisingly large" and is often "of comparable magnitude to differences in performance" between learning algorithms, so it "cannot be ignored in empirical evaluation".
  - Scope: applies to any model selection that optimises a criterion over a finite sample, not just CV.
- **Dwork, Feldman, Hardt, Pitassi, Reingold, Roth, "The reusable holdout: Preserving validity in adaptive data analysis", Science 349(6248):636, 2015** (arXiv 1506.02629, "Generalization in Adaptive Data Analysis and Holdout Reuse") — [arXiv](https://arxiv.org/abs/1506.02629); [Google Research blog](https://research.google/blog/the-reusable-holdout-preserving-validity-in-adaptive-data-analysis/)
  - Mechanism: a holdout can be reused across adaptive analyses only if accessed through a differentially private mechanism.
  - Per the blog, the number of safe reuses grows "roughly as the square of the number of collected data points in the holdout".
- **Roelofs, Shankar, Recht, Fridovich-Keil, Hardt, Miller, Schmidt, "A Meta-Analysis of Overfitting in Machine Learning", NeurIPS 2019**
  - Data: 120 Kaggle competitions, using the public vs private leaderboard gap as a proxy for adaptive overfitting.
  - Finding: "little to no signs of overfitting" in the classification competitions. — [NeurIPS proceedings](https://papers.nips.cc/paper/9117-a-meta-analysis-of-overfitting-in-machine-learning)
- **Yilmaz & Robertson, "Deep versus shallow judgments in learning to rank", SIGIR 2009 (2-page short, pp. 662–663)**
  - Studies the trade-off between number of queries and judgments per query for LTR training. A 2025 follow-up reports that the 2009 paper found shallow judgments "more cost effective than deep judgments". — [ir.webis.de record](https://ir.webis.de/anthology/2009.sigirconf_conference-2009.98); [follow-up, arXiv 2506.23191](https://arxiv.org/html/2506.23191v1)
  - The 2025 follow-up with BERT rerankers found "shallow-judged datasets generally enhance generalization and effectiveness of reranking models due to a broader range of available contexts". — [arXiv 2506.23191](https://arxiv.org/html/2506.23191v1)
- **IR-specific reuse warnings, already covered:**
  - Fuhr 2017: tuning set "disjoint from the test set", and new test data is needed once a collection is "exploited for tuning";
  - Fuhr 2020: sequential learning on the same collection makes significance tests "meaningless";
  - Carterette 2015: "the best published result is random". See `reporting_norms.md` Q1.
- **Ma et al. as a legal LTR training example:** they split LeCaRD 8:1:1 and tuned "all hyper-parameters ... based on the performance of the validation set", which is a simple holdout split. — [arXiv 2403.18405](https://arxiv.org/pdf/2403.18405v2.pdf)

### Inferences
- **Nested CV is necessary but not sufficient at n = 30.**
  - Outer folds must be grouped by FIR: all pooled pairs of a query in the same fold, because pairs within a query are correlated.
  - Inner folds select hyperparameters and features.
  - With 5 outer folds, each test fold has 6 queries, so per-fold scores will swing widely. Report the across-fold mean and SD, and treat the pooled out-of-fold per-query scores as the 30 observations for the paired test against fixed systems.
  - Leave-one-query-out outer CV maximises training data but gives high-variance estimates; repeated grouped k-fold (for example 5×5) is a reasonable compromise (author recommendation).
- **The design space is the hidden degree of freedom.** Cawley & Talbot's warning applies to *every* choice made after seeing results on the 30 queries: feature set, learner family, label threshold, loss. Nested CV only protects choices made **inside** the inner loop. Choices made by the authors across experiment rounds are adaptive reuse of the whole 30-query set, which is Dwork et al.'s and Fuhr 2020's concern.
  - Disclose how many reranker variants were tried.
  - Pre-declare the final configuration.
  - Ideally confirm on held-out queries: the synthetic benchmark can serve as a secondary check only if its construction is independent of the reranker's features.
- **Do not lean on Roelofs et al.** Their reassurance rests on Kaggle holdouts with thousands of examples. Dwork et al.'s bound scales with holdout size, so a 30-query collection repeatedly consulted by the same team is the regime where the theory predicts overfitting (author inference).
- **The reranker can only learn from the judged pool.** Training labels exist only for the pooled top-5 documents (455 pairs), so the reranker learns to re-order documents that some system already ranked highly. Its evaluation is then biased in its favour on judged documents and against it whenever it surfaces unjudged ones. State this, and report judged@5 per fold.
- **Training-set evidence for the next grading budget.** Yilmaz & Robertson and Webber et al. both point the same way: more FIRs at depth 5 beats deeper judging of the same 30.

### Gaps
- Varma & Simon, "Bias in error estimation when using cross-validation for model selection" (BMC Bioinformatics 7:91, 2006) could not be opened: the publisher redirected to a login. [unverified] Its known finding is that tuning with the same CV gives strongly optimistic error estimates on null data, and that nested CV gives near-unbiased estimates.
- Recht et al., "Do ImageNet classifiers generalize to ImageNet?" (ICML 2019) was not opened. [unverified]
- No IR or legal-IR paper was found that studies nested CV for learned rerankers on fewer than about 50 queries, or that quantifies test-collection overfitting in legal IR specifically.
- Yilmaz & Robertson 2009's own numbers were not extracted; its finding is cited through a 2025 follow-up.
