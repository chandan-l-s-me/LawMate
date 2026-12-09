# Evaluation norms in legal IR / legal NLP, and gaps in the LawMate evaluation

Scope: what evaluation evidence legal-IR and legal-NLP venues expect (query counts, annotators, agreement, power, pooling, synthetic queries, baselines, venue rules), measured against the LawMate evaluation (30 team-written synthetic Kannada FIRs, 4,210-judgment corpus, pooled top-5, 2 lawyers, 558 graded pairs, quadratic-weighted kappa 0.71, Fleiss binary kappa 0.56, lenient "any lawyer >=2" relevance, Wilcoxon + Holm, Friedman for the sweep).

Tag convention: "[unverified]" means the item comes from background knowledge and was NOT confirmed against a fetched source in this session. Treat these as leads to check, not as citable facts.

---

## Q1. Query counts, annotator counts and agreement in published legal IR test collections

### Takeaway
Published legal case-retrieval collections have between 40 and 800+ evaluation queries, and the large ones (IL-PCR, COLIEE, ECtHR-PCR, CLERC) use citation links as automatic relevance labels rather than human grades. Where experts do grade (LeCaRDv2), they use 3 annotators per item and report kappa of about 0.52. LawMate's 30 queries are below every benchmark listed here, but its 2-lawyer blind grading with quadratic-weighted kappa 0.71 is at or above the agreement reported for expert-graded legal and TREC collections.

### Cited Findings
**FIRE AILA 2019 (Indian, the closest prior task)**
- Task 1 (precedent retrieval): 50 queries, each a natural-English description of the facts behind an Indian court case, searched against 2,914 Supreme Court of India prior-case documents. Gold sets for 10 queries were released for training, and **evaluation used the remaining 40 queries**. — [Bhattacharya et al., Overview of the FIRE 2019 AILA Track, CEUR-WS Vol-2517](https://ceur-ws.org/Vol-2517/T1-1.pdf)
- The queries were *derived from real judgments*: 50 randomly chosen Supreme Court cases had their facts extracted by hand and anonymised (names became "P", places "L", and dates and statute mentions were removed). — [AILA 2019 overview](https://ceur-ws.org/Vol-2517/T1-1.pdf)
- Relevance was **automatic, not human-graded**. The gold standard was "prior cases ... and statutes ... that were actually cited by the lawyers arguing those cases". The organisers chose this because "actually involving legal experts ... would have required a significant amount of financial resources and time." — [AILA 2019 overview](https://ceur-ws.org/Vol-2517/T1-1.pdf)
- Task 2: 197 statutes, drawn from the 200 most-cited statutes after dropping 3 repealed ones. Task 1 received 23 runs from 9 teams, and several were BM25 runs (for example IITP_BM25_case and HLJIT BM25 variants). — [AILA 2019 overview](https://ceur-ws.org/Vol-2517/T1-1.pdf)

**LeCaRD (v1) and LeCaRDv2 (Chinese criminal cases)**
- LeCaRDv1: 107 queries and 10,700 candidates (100 per query, pooled from TF-IDF, BM25 and LMIR). Relevance was 4-level and centred on the facts. — [LeCaRDv2 paper, arXiv 2310.17609](https://arxiv.org/html/2310.17609)
- LeCaRDv2: **800 queries** covering 50 charges and 55,192 candidates. Pooling had two levels: a retrieval pool of 100 per query (BM25, a dense RoBERTa model and a law-article similarity) and a rank pool of 30 per query from three CAIL2021 runs. — [LeCaRDv2, arXiv 2310.17609](https://arxiv.org/html/2310.17609)
- LeCaRDv2 annotation used **41 criminal-law experts** who had passed the National Uniform Legal Profession Qualification Examination, with **3 annotators per task**, several hours of training, and randomised candidate order. **Kappa = 0.5190** for overall relevance, which the authors present as indicating a high-quality dataset. The final label is the **average of the 3 annotations**. Annotators were paid USD 6.60 per task. — [LeCaRDv2](https://arxiv.org/html/2310.17609); summary also in [search snippet of arXiv 2310.17609](https://arxiv.org/pdf/2310.17609)
- LeCaRDv2 reports recall@100–1000 and benchmarks BM25, QLD, BERT variants, Lawformer, Condenser, coCondenser, SEED and RetroMAE. — [LeCaRDv2](https://arxiv.org/html/2310.17609)
- A LeCaRD v1 kappa figure was not found (see Gaps).

**IL-PCR (Indian Legal Prior Case Retrieval, ACL 2023, *not* EMNLP)**
- 7,070 judgments from IndianKanoon and **1,182 query documents** split 70/10/20, with **237 test queries**. Relevance comes from **official citations** (8,008 links, 6.775 per query). The main metric is micro-F1 at top-K. — [Joshi et al., U-CREAT, ACL 2023, arXiv 2307.05260](https://arxiv.org/html/2307.05260v1); venue confirmed at [ACL Anthology 2023.acl-long.777](https://preview.aclanthology.org/setup/2023.acl-long.777)
- The authors find that BM25 "remains a strong baseline". Bigram BM25 scores F1 28.59, against at most ~16.6 for the transformer baselines. — [U-CREAT](https://arxiv.org/html/2307.05260v1)

**COLIEE (Canadian Federal Court case law)**
- COLIEE 2021 Task 1: 4,415 documents, 900 queries, 4,211 citation links (4.68 per query). Relevance is citation-based. — [U-CREAT Table 1](https://arxiv.org/html/2307.05260v1)
- COLIEE 2025 Task 1: the top F1 was 0.3353 (JNLP, BM25 plus SAILER features), and UQLegalAI scored F1 0.2962 with the CaseLink GNN. Participants commonly used multi-stage pipelines (sparse retrieval, then neural reranking, then LLM summarisation). These figures are secondary; the official overview was not retrieved. — [NOWJ@COLIEE 2026, arXiv 2607.16603](https://arxiv.org/pdf/2607.16603); [UQLegalAI@COLIEE2025, arXiv 2505.20743](https://arxiv.org/pdf/2505.20743)

**ECtHR-PCR (LREC-COLING 2024)**: a prior-case retrieval dataset for ECtHR judgments with facts separated from arguments. It benchmarks lexical and dense retrievers and finds that dense models degrade on later-dated cases. Size statistics were not retrieved. — [Santosh, Haddad, Grabmair, arXiv 2404.00596](https://arxiv.org/pdf/2404.00596)

**CLERC (Findings of NAACL 2025)**: built on the Caselaw Access Project (1.84M federal cases), with about 23.7M passages and about 105K queries. Relevance is citation-based. Zero-shot retrievers reached only 48.3% recall@1000. — [Hou et al., arXiv 2406.17186](https://arxiv.org/abs/2406.17186v1); [statistics via alphaxiv](https://alphaxiv.org/benchmarks/johns-hopkins-university/clerc)

**LegalBench-RAG**: 6,858 query–answer pairs over a corpus of more than 79M characters, annotated by legal experts. One secondary source says 7,889, which conflicts with the paper. — [Pipitone & Alami, arXiv 2408.10343](https://arxiv.org/html/2408.10343v1)

**Agreement reference points**
- Stanford IR book (Manning, Raghavan, Schütze): "a kappa value above 0.8 is taken as good agreement ... between 0.67 and 0.8 is taken as fair agreement ... below 0.67 is seen as data providing a dubious basis for an evaluation". It adds that TREC inter-judge agreement "normally falls in the range of 'fair' (0.67–0.8)". — [IR book §8.5.1](https://nlp.stanford.edu/IR-book/html/htmledition/assessing-relevance-1.html)
- Webber's talk on assessor disagreement reports Cohen's kappa of about 0.45–0.51 between assessor pairs in Voorhees's TREC-4 study, and about 0.69 for closely collaborating assessors (Sormunen). This is a secondary source. — [Webber, UNC 2012 slides](https://ediscovery.umiacs.umd.edu/talks/unc12.pdf)
- Voorhees (IP&M 2000): despite wide variation between individual assessors, system rankings produced from different judgment sets correlated very highly, which "reaffirm[s] the use of the TREC collections as laboratory tools". — [NIST record](https://www.nist.gov/node/710491); DOI 10.1016/S0306-4573(00)00010-8
- E-discovery: Grossman & Cormack, "Inconsistent Assessment of Responsiveness in E-Discovery: Difference of Opinion or Human Error?", DESI IV @ ICAIL 2011, studies reviewer disagreement on legal responsiveness. Content not read. — [DESI IV proceedings](https://users.umiacs.umd.edu/~oard/desi4/proceedings.pdf)
- Grossman, Cormack & Roegiest (SIGIR 2017) test whether differences between review methods survive assessment disagreement and selection bias. — [Grossman publications page](https://grossman.uwaterloo.ca/grossman-publications/automatic-semiautomatic-selection-2017/)
- [unverified] Landis & Koch (Biometrics 33(1), 1977, DOI 10.2307/2529310) bands: 0.41–0.60 "moderate", 0.61–0.80 "substantial", 0.81–1.00 "almost perfect".

### Inferences
- **Query count is LawMate's largest deviation from norm.** The smallest legal benchmark here, AILA 2019, evaluated on 40 queries, and even those came from real Supreme Court judgments. LeCaRD v1 has 107 queries and v2 has 800. Thirty team-written queries puts LawMate in "pilot / workshop" territory, not "test collection" territory.
- **Graded human relevance is a strength, not a weakness.** Most large legal benchmarks (AILA, IL-PCR, COLIEE, CLERC) use citation-derived labels. LawMate has blind expert grades on 558 pairs, and its earlier finding that an automatic section-overlap "silver" metric correlated poorly with lawyers (Spearman 0.18) can be framed as evidence *for* human grading. That framing fits the NLLP 2026 call's emphasis on expert evaluation (see Q5).
- **The agreement figures need careful framing.**
  - The quadratic-weighted kappa of 0.71 falls in the IR book's "fair" band and the Landis–Koch "substantial" band [unverified]. It sits above LeCaRDv2's 0.519, although the kappa variant LeCaRDv2 used was not confirmed.
  - The Fleiss binary kappa of 0.56 at the relevance threshold actually used is only "moderate", and it is below the IR book's 0.67 line.
  - Reviewers will notice that quadratic weighting inflates kappa on ordinal scales. The binary kappa at the decision threshold is the number that governs the metrics.
- **Annotator count is at the low end.** Two lawyers is fewer than LeCaRDv2's 3 per item. With only two raters, the "any lawyer" rule cannot be checked against a majority, because a majority of 2 means both. A third adjudicator on disagreements is the usual remedy.
- **The "lenient/unsure" flags need their own reporting.** One lawyer marked 124 grades (22% of 558) as lenient/unsure, which means a large share of that lawyer's labels are low-confidence.

### Gaps
- No kappa was found for LeCaRD v1 (SIGIR 2021, DOI 10.1145/3404835.3463250); its annotation details are not in the v2 paper.
- It was not confirmed whether LeCaRDv2's 0.519 is Fleiss, Cohen or weighted kappa.
- ECtHR-PCR query and candidate counts, and COLIEE 2024/2025 official test-set sizes, were not retrieved.
- TREC Legal Track kappa values (2006–2011 overviews) were not retrieved.
- Wang & Soergel (2010) and Roitblat, Kershaw & Oot (JASIST 2010) on legal reviewer agreement were not found by search. Both are [unverified] leads.

---

## Q2. Statistical power with 30 topics, multiple comparisons, and whether 30 queries is enough

### Takeaway
The IR methodology literature consistently warns that small topic sets give unstable conclusions. At 50 topics, Voorhees & Buckley's figure (reported secondhand) is that a MAP gap of about 0.05–0.06 is needed for 95% confidence. With 30 topics, a null result such as LawMate vs sections-only (p = 0.24) reads as "underpowered", not as "no difference". Sakai's topic set size design and power analysis are the expected tools for justifying n.

### Cited Findings
- Voorhees & Buckley, "The effect of topic set size on retrieval experiment error", SIGIR 2002 (DOI 10.1145/564376.564432):
  - Error rates were computed for topic sets up to 25 and extrapolated for larger sets.
  - The authors found error rates "larger than anticipated, indicating researchers need to take care when concluding one method is better than another, especially if few topics are used." — [NIST record](https://www.nist.gov/node/707561)
- Secondhand, not verified against the original: Voorhees & Buckley report that with 50 topics a MAP difference of about 0.05–0.06 is needed for 95% confidence that the ordering would hold on another 50-topic set. — quoted in [search result citing the paper](https://www.staff.city.ac.uk/~sbrp622/papers/FewerTopics.pdf) (verify before citing)
- Webber, Moffat & Zobel, "Statistical Power in Retrieval Experimentation", CIKM 2008 (DOI 10.1145/1458082.1458158):
  - Power determines how many topics are needed to detect a given superiority.
  - Variance estimates from pilot data have wide error margins.
  - Adding topics until significance is reached biases results.
  - **For a fixed assessment budget, judging many topics shallowly gives more power than judging few topics deeply.** — [Moffat abstract page](https://people.eng.unimelb.edu.au/ammoffat/abstracts/wmz08cikm.html)
- Sakai, *Laboratory Experiments in Information Retrieval: Sample Sizes, Effect Sizes, and Statistical Power* (Springer, 2018):
  - Ch. 6 covers topic set size design, with Excel tools for the paired t-test, two-sample t-test, one-way ANOVA and confidence-interval designs.
  - Ch. 7 covers power analysis from past experiments (R tools).
  - The book argues that classical tests mislead when sample size and power are ignored. — [Springer book page](https://www.springer.com/jp/book/9789811311987)
- Sakai, "Statistical Significance, Power, and Sample Sizes: A Systematic Review of SIGIR and TOIS, 2006–2015", SIGIR 2016 (DOI 10.1145/2911451.2911492): reviewed 840 SIGIR and 215 TOIS papers and found that many papers lack significance tests or fail to report p-values and test statistics, which blocks power analysis. — [ir.webis.de record](https://ir.webis.de/anthology/2016.sigirconf_conference-2016.3/)
- Sakai, "Designing Test Collections That Provide Tight Confidence Intervals" (FIT 2014), on choosing topic counts from CI width for paired tests. — [IEICE FIT2014 RD-003](https://www.ieice.org/publications/conference-FIT-DVDs/FIT2014/data/pdf/RD-003.pdf)
- Survey of significance testing practice in IR: [Statistical Significance Testing in Information Retrieval (arXiv 1905.11096)](https://ar5iv.org/html/1905.11096). Content not read.
- [unverified] Urbano, Lima & Hanjalic (SIGIR 2019), "Statistical Significance Testing in Information Retrieval: An Empirical Analysis of Type I, Type II and Type III Errors", found the t-test and permutation test generally better behaved than Wilcoxon for IR metrics.

### Inferences
- **Back-of-envelope power check (author inference, not from a source):**
  1. Assume the reported p = 0.24 is Holm-adjusted, so the raw p is about 0.12, and treat it like a paired t-test.
  2. Then t ≈ 1.6 and the per-FIR SD of the nDCG@5 difference is about 0.113·√30 / 1.6 ≈ 0.39.
  3. Detecting a 0.113 gap at 80% power and α = 0.05 would then need about ((1.96 + 0.84)·0.39 / 0.113)² ≈ **90+ queries**.
  4. If the raw p is closer to 0.24, about **170**.
  5. The paper should state its minimum detectable effect at n = 30 (probably about 0.15–0.2 nDCG@5). The team should recompute these figures from their actual per-FIR differences.
- **The positive results are on firmer ground.** LawMate beats facts-only by 0.158 (Holm p = 0.002), and the hidden-sections gap is 0.277 (p = 0.002). Both are large and survive correction. Reviewers will also ask for **effect sizes and confidence intervals** (Sakai's emphasis), for example a bootstrap 95% CI on the per-FIR differences.
- **Multiple comparisons.** Holm over the pre-declared primary comparisons is appropriate and above-average practice. For the sweep, Friedman followed by a post-hoc test (e.g. Nemenyi or Holm-corrected pairwise Wilcoxon) is standard. A "flat 0.0–0.6" result from Friedman at n = 30 is also low-power evidence, so phrase it as "no detectable sensitivity", not "insensitive".
- **Within-query clustering.** The 30 FIRs are not independent of offence type (12 of the 30 are murder). A per-offence breakdown, or a mixed-effects/stratified analysis, would help reviewers judge whether the result is driven by murder FIRs alone.
- **Webber et al.'s shallow-vs-deep finding favours LawMate's design choice** (depth 5) and argues for spending the next grading budget on *more FIRs* rather than deeper pools.
- **Is 30 enough?** No source in this review endorses 30 as sufficient for a test collection. It is defensible for a workshop or short paper that reports power limits honestly and pre-registers its analysis. For a full venue or journal, 50+ queries (AILA- or TREC-scale) is the floor reviewers will compare against.

### Gaps
- The exact Voorhees & Buckley 2002 thresholds for 25–50 topics were not verified from the paper itself.
- Sakai's numeric topic-set-size tables (e.g., n for minimum detectable nDCG differences of 0.05/0.10 at power 0.8) were not retrieved.
- Wilcoxon vs t-test guidance for small n (Urbano et al. 2019; Smucker, Allan & Carterette CIKM 2007) is [unverified] in this session.

---

## Q3. Pooling depth, unjudged documents, and the relevance aggregation rule

### Takeaway
Pooling at depth 5 with nDCG@5 is internally consistent: every document the pooled runs return in their top 5 is judged. It does make the collection non-reusable, though. Any new baseline (BM25, BGE-M3), and possibly sweep settings outside the pool, will retrieve unjudged documents, and the IR literature has standard ways to handle that (bpref, condensed lists, re-pooling). The aggregation rule ("any lawyer ≥2" vs majority vs mean) changes absolute scores, and reviewers will expect a sensitivity analysis, especially since earlier rounds used majority.

### Cited Findings
- Zobel, "How Reliable Are the Results of Large-Scale IR Experiments?", SIGIR 1998 (DOI 10.1145/290941.291014):
  - Relative system rankings were reliable, but recall was overestimated because many relevant documents were never pooled.
  - Judgment quality depends on pool depth and on how diverse the contributing runs are.
  - The TREC ad hoc pools did not appear seriously biased against non-contributing runs.
  - Later summaries say pooling may miss up to about 50% of relevant documents. — [SIGIR'98 abstract](https://people.eng.unimelb.edu.au/ammoffat/sigir98/abstracts/zobel.html); [paper PDF](https://www.cs.cornell.edu/courses/cs574/2002fa/assignments.org/zobel-sigir98.pdf)
- Buckley & Voorhees, "Retrieval Evaluation with Incomplete Information", SIGIR 2004 (DOI 10.1145/1008992.1009000):
  - Standard measures are not robust to substantially incomplete judgments.
  - bpref uses only judged documents, correlates highly with MAP under complete judgments, and is more robust when judgments are incomplete. — [ir.webis.de](https://ir.webis.de/anthology/2004.sigirconf_conference-2004.5/); [NIST](https://www.nist.gov/node/761376)
- Sakai's condensed-list measures (AP′, Q′, nDCG′) drop unjudged documents before scoring. They were reported to be at least as robust as bpref, and AP′/Q′ were generally better than bpref even under biased judgments (secondary sources). — [MPI ATIR slides](https://resources.mpi-inf.mpg.de/d5/teaching/ws14_15/atir/slides/2014-atir-ch09-evaluation.pdf); [Sakai & Kando, IRJ 2008](https://link.springer.com/doi/10.1007/s10791-008-9059-7)
- Reusability concern for modern neural systems on old pools: "Can Old TREC Collections Reliably Evaluate Modern Neural Retrieval Models?" — [arXiv 2201.11086](https://arxiv.org/pdf/2201.11086) (content not read)
- Aggregation in practice:
  - LeCaRDv2 averages 3 expert grades. — [LeCaRDv2](https://arxiv.org/html/2310.17609)
  - AILA uses a single automatic citation label. — [AILA 2019](https://ceur-ws.org/Vol-2517/T1-1.pdf)
  - Voorhees (2000) found system rankings stable across alternative judgment sets, including union and intersection variants [union/intersection detail is unverified], even though absolute scores move. — [NIST record](https://www.nist.gov/node/710491)

### Inferences
- **Ideal-DCG normalisation.** With depth-5 pools, nDCG's ideal ranking is built only from relevant documents found in the pool. Systems are therefore scored against "the best any pooled system found", not against true recall. This is standard in shallow-pool work but should be stated.
- **Sweep and future baselines.** If the 7 sweep points were not all in the pool, their scores silently treat unjudged documents as non-relevant. Report judged@5 (the fraction of each run's top 5 that was judged) for every run, plus condensed-list nDCG′@5 or bpref as a check. The same applies to any baseline added later (BM25, BGE-M3, RRF). Without new grading, those comparisons are biased against the new systems (Zobel; Buckley & Voorhees).
- **Aggregation sensitivity is a must.**
  - The switch from majority (earlier rounds) to "any lawyer ≥2" (this round) will look like a researcher degree of freedom unless the pre-declaration is documented with a timestamp (e.g., an OSF registration or a dated git commit).
  - Even then, reviewers will want the primary results recomputed under (a) both lawyers ≥2, (b) mean grade ≥2 / mean-graded nDCG, and (c) each lawyer separately, with the lenient-flagged grades downgraded.
  - If LawMate > facts-only holds under all of these, then Voorhees (2000)'s "rankings are stable across assessors" argument directly supports the conclusion.
- **The lenient rule inflates P@k and nDCG for every system** and may compress differences. Show whether the 124 lenient grades are spread evenly across systems. If they cluster on one system's results, that is a bias.
- **Graded nDCG.** Using the 0–3 grades directly (e.g., mean of the two lawyers' grades as gain) is arguably more principled than binarising for nDCG. Binarisation is then needed only for P@k and MRR.

### Gaps
- No legal-IR-specific study comparing union vs majority vs mean aggregation was found.
- Voorhees 2000's exact overlap figures and its union/intersection analysis were not retrieved.

---

## Q4. Synthetic queries: acceptance, criticism, LLM-generated collections, and author-written queries

### Takeaway
Synthetic queries have gained conditional acceptance in IR since Rahmani et al. (SIGIR 2024). That paper found system rankings on LLM-generated queries agree well with real queries (Kendall τ about 0.82–0.86), but **absolute scores are inflated**, the result covers one collection only, and the queries were *LLM-generated and expert-filtered*, not written by the system's own developers. Separately, LLM-based relevance judgment is actively contested (Clarke & Dietz; Soboroff). LawMate's human grading avoids that controversy, but its team-written queries carry a different risk (designer bias) that no cited source endorses.

### Cited Findings
- Rahmani, Craswell, Yilmaz, Mitra, Campos, "Synthetic Test Collections for Retrieval Evaluation", SIGIR 2024 (arXiv 2405.07767). — [arXiv HTML](https://arxiv.org/html/2405.07767v1); [abstract](https://arxiv.org/abs/2405.07767)
  - Setup: the base collection is TREC DL 2023, with 51 real queries and 31 synthetic queries (13 from T5, 18 from GPT-4) selected by experts from 97 candidates generated from MS MARCO v2 passages.
  - Agreement with real-query system rankings: Kendall τ = 0.8151 for synthetic queries with human judgments, 0.157 with sparse judgments, and 0.8568 for fully synthetic queries plus GPT-4 judgments.
  - Inflated scores: "all system types scored consistently higher on synthetic collections", i.e., synthetic collections overestimate effectiveness.
  - Bias: the authors did not observe "very clear evidence of systematic bias" toward LLM-based systems.
  - Caveats: results come from a single collection and "further experiments are needed".
  - LLM judges: GPT-4 judgments agreed only modestly with humans (Cohen's κ about 0.24–0.26).
  - Author-written queries: the paper does *not* address queries written by the system's developers.
- Clarke & Dietz, "LLM-based relevance assessment still can't replace human relevance assessment" (arXiv 2412.17156, v3 Jan 2026): disputes claims that LLM judges can replace TREC assessors, and shows a deliberately crafted system can inflate LLM-judged scores. — [arXiv](https://arxiv.org/pdf/2412.17156)
- Soboroff, "Don't Use LLMs to Make Relevance Judgments" (arXiv 2409.15133): the argument, per a third-party summary, is that LLM judgments cap measurable performance and create circularity when the same model judges and is judged. — [arXiv](https://arxiv.org/pdf/2409.15133)
- "LLM-Evaluation Tropes: Perspectives on the Validity of LLM-Evaluations" — [arXiv 2504.19076](https://arxiv.org/pdf/2504.19076) (content not read)
- Precedent in Indian legal IR: AILA 2019 built queries from *real* Supreme Court facts, anonymised, not invented scenarios. — [AILA 2019](https://ceur-ws.org/Vol-2517/T1-1.pdf)
- NLLP 2026 explicitly lists "LLM-as-judge limitations" and "expert evaluation" among its topics. — [NLLP 2026 CFP](https://www.aclweb.org/portal/node/14504)

### Inferences
- **Designer bias is the main reviewer objection.** The team built the system and wrote all 30 FIRs. The FIRs may unconsciously use the vocabulary, section patterns or fact structures the hybrid was tuned for. Mitigations reviewers will look for:
  - queries written by people outside the dev team (e.g., police or lawyers) or derived from real anonymised FIRs or judgment facts (the AILA approach);
  - a frozen system before the queries were written, documented;
  - a held-out set used only once.
- **Inflation risk (Rahmani).** Synthetic queries tend to be "easier", so the absolute nDCG@5 of 0.648 should not be presented as expected real-world performance. Relative comparisons are better supported.
- **The 6 deliberately wrong-section FIRs** are a good robustness probe. Report them separately, and do not let them drive the headline mean without disclosure.
- **The offence mix** (12 murder, 6 cheating, 5 cheque, 4 dowry, 3 theft) is skewed. Report it, along with per-offence results, and note how it differs from real Karnataka FIR distributions [no source retrieved for real distributions].
- **Translation and dialect realism.** Team-written Kannada may be cleaner than real police Kannada, which is often code-mixed and formulaic. Even a small real-FIR spot check (e.g., 10 anonymised public FIRs) would substantially strengthen external validity.
- **Positive framing.** LawMate's use of human lawyer grades rather than LLM judges, together with its demonstration that an automatic silver metric fails (Spearman 0.18), aligns with the current scepticism about automatic judging. That is a contribution in its own right.

### Gaps
- No 2025–2026 legal-domain paper evaluating synthetic (LLM- or author-written) legal queries against real ones was found.
- No source quantified the bias from developer-authored queries specifically.
- [unverified] Other synthetic-collection papers that may be relevant: SynDL (Rahmani et al., 2024/2025); Alaofi et al. on LLM-generated query variants (SIGIR 2023 short).

---

## Q5. Target venue expectations and common reviewer criticisms

### Takeaway
Both main fits for 2026, NLLP @ EMNLP 2026 and JURIX 2026, have **already passed their deadlines** (11 Aug and 5 Sep 2026). The realistic targets are 2027 cycles or non-archival or student tracks. NLLP requires ARR-style double-blind submission and ethics handling for sensitive data, and it welcomes expert-annotated datasets and expert evaluation. Typical criticisms of legal-IR papers are weak or missing baselines (especially BM25 and SAILER-type legal retrievers), small or non-public evaluation sets, missing ablations, and no data or code release.

### Cited Findings
**NLLP 2026 (8th edition) @ EMNLP 2026, Budapest** — all items from the [NLLP 2026 CFP](https://www.aclweb.org/portal/node/14504):
- Dates: direct submission 11 Aug 2026; ARR or EMNLP-reviewed commitment by 27 Aug 2026; notification 15 Sep 2026; workshop 28 or 29 Oct 2026.
- Format: long papers 8 pages, short papers 4 pages. Limitations and ethics sections, references and appendices are excluded from the limit.
- Non-archival option: reviewed the same way as archival papers; only the abstract appears in the proceedings.
- Review: double-blind following ARR anonymity rules, with desk rejection for violations.
- Ethics: follows EMNLP 2026 ethics standards. **"papers on sensitive data or tasks that don't address those issues will not be accepted."**
- Topics include sparse, dense and hybrid IR, benchmarks across jurisdictions and languages, expert evaluation, LLM-as-judge limitations, dataset creation, annotation protocols and reproducibility, and tools for citizens, courts and regulators.
- NLLP 2025 (7th edition): same 8/4-page limits; topics included "sparse, dense or hybrid approaches to information retrieval". — [NLLP 2025 CFP](https://www.aclweb.org/portal/node/14203)

**JURIX 2026 (39th edition), Toulouse, 8–10 Dec 2026**
- Paper deadline 5 Sep 2026 (abstracts 28 Aug).
- Long papers 10 pages, short 5, posters 2 (references excluded), per a mailing-list copy of the CfP.
- No simultaneous submission elsewhere.
- Toulouse location and deadline confirmed on [jurix.nl](https://jurix.nl/?p=705); page limits from the [Google Groups CfP](https://groups.google.com/g/jurix-foundation/c/uQ7SbNzliyc).

**ARR Responsible NLP checklist** (used by NLLP via ARR): adapted from NAACL 2022, with ACL 2023 additions on AI writing assistance. It asks about limitations, human annotators (instructions, recruitment, payment) and related items. — [example ACL 2026 checklist](https://aclanthology.org/attachments/2026.acl-long.2221.checklist.pdf)

**Baselines reviewers expect, evidenced from benchmarks**
- BM25 is a strong legal baseline on IL-PCR. — [U-CREAT](https://arxiv.org/html/2307.05260v1)
- BM25 is standard in AILA runs. — [AILA 2019](https://ceur-ws.org/Vol-2517/T1-1.pdf)
- BM25, QLD, Lawformer and dense retrievers are benchmarked in LeCaRDv2. — [LeCaRDv2](https://arxiv.org/html/2310.17609)
- COLIEE 2025 winners combined BM25 with SAILER features. — [NOWJ@COLIEE 2026](https://arxiv.org/pdf/2607.16603)
- Multi-stage sparse → neural rerank → LLM pipelines are the norm in COLIEE. — [NOWJ@COLIEE 2026](https://arxiv.org/pdf/2607.16603)

**Baseline systems [unverified links; check before citing]**
- SAILER (Li et al., SIGIR 2023, arXiv 2304.11370)
- BGE-M3 (Chen et al., 2024, arXiv 2402.03216)
- Multilingual E5 (Wang et al., 2024, arXiv 2402.05672)
- IndicTrans2 (Gala et al., TMLR 2023, arXiv 2305.16307)
- Reciprocal Rank Fusion (Cormack, Clarke & Büttcher, SIGIR 2009)
- InLegalBERT / InCaseLawBERT (Paul et al., ICAIL 2023), which appear as baselines in U-CREAT. — [U-CREAT](https://arxiv.org/html/2307.05260v1)

### Inferences
**Gap list for LawMate vs. venue expectations (most to least serious):**
1. **Query set size and provenance.** 30 author-written synthetic FIRs vs. ≥40 real-derived (AILA) and 107–800 (LeCaRD). Fix: add real anonymised FIRs or judgment-fact-derived queries written by non-team members, target ≥50, and report the minimum detectable effect.
2. **Missing standard baselines.** Reviewers will expect:
   - BM25 on machine-translated FIRs (IndicTrans2 Kannada→English) [unverified link];
   - translate-then-dense retrieval (mE5 / BGE-M3 without section weighting);
   - BGE-M3 directly on Kannada, cross-lingual;
   - a legal-domain retriever (SAILER, InLegalBERT);
   - RRF of sparse and dense as a parameter-free hybrid;
   - optionally, an LLM reranker over the top-k.

   Currently the comparisons are against the system's own components (A, B), which reviewers often call "ablations, not baselines". Each new baseline needs its top 5 graded, or at least judged@5 plus condensed-list metrics reported (Q3).
3. **No significance for the key "sections vs hybrid" claim (p = 0.24).** Report it as inconclusive at n = 30 with a CI and power statement. Do not claim superiority over sections-only.
4. **Aggregation rule change** (majority → lenient). Needs documented pre-registration plus sensitivity under majority/both, mean-graded nDCG and per-lawyer scores. Binary Fleiss kappa of 0.56 is "moderate" and below the IR book's 0.67 line; adjudication by a third lawyer would help.
5. **Pool reusability.** Report judged@5 for all runs, especially the 7 sweep points.
6. **Ablations.** The hidden-sections condition is a good robustness ablation. Reviewers may also want translation-quality and section-extraction-error ablations, plus per-offence breakdowns.
7. **Reproducibility and data release.** Release the 30 synthetic FIRs (no PII, since they are synthetic, which is an advantage), the qrels with both lawyers' raw grades, run files, the corpus document IDs (and licence status of the 4,210 judgments), code and the grading protocol. NLLP explicitly welcomes "publicly available expert-annotated datasets".
8. **Ethics.** NLLP will reject sensitive-data papers that do not address ethics. Cover police data and PII (state that no real FIRs were used, and the anonymisation plan for any future real FIRs), possible bias against accused persons, misuse risk (pre-judging guilt), lawyer annotator compensation and consent, and the limits of decision support.
9. **Absolute-score framing.** Per Rahmani et al., synthetic-query scores are likely inflated, so frame results as relative.

**Venue fit (inference):**
- Given the passed 2026 deadlines, realistic options are the NLLP 2027 non-archival track, a JURIX 2027 short paper (5 pages), FIRE 2026/2027 working notes or a related track, or ECIR 2027 short-paper or IR4Law-type workshops.
- A journal (*Artificial Intelligence and Law*) would need the larger, real-query evaluation.
- Indian venues (CODS-COMAD, FIRE) are friendlier to Indic-language resource papers [no CFPs retrieved].

### Gaps
- No CFP or guidelines were retrieved for ICAIL 2025/2027, FIRE 2025/2026, ECIR 2027 (IR4Law), the *Artificial Intelligence and Law* journal, ACM TALLIP, CODS-COMAD or COMSNETS. Their deadlines and evaluation expectations are unverified. [unverified] ICAIL is held in odd years, so the next edition after 2025 would be 2027.
- No published reviewer-criticism analysis specific to legal IR was found. The criticisms listed above are inferred from what benchmark papers include, not from published reviews.
- The exact wording of the ARR checklist items on statistical significance and on reporting annotator pay or demographics was not retrieved from the official ARR page.
