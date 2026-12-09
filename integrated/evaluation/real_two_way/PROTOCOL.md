# Evaluation protocol: LawMate without stated sections versus facts-only search

Declared on 13 October 2026, before any grades for this round were returned.

- **Queries:** the 30 real held-out FIRs from round 1 (`queries_input.csv`).
- **Systems:**
  - **B, facts only:** the narrative alone.
  - **E, LawMate with the FIR's sections withheld:** sections inferred from the 5 similar FIRs, plus the narrative.
- **Pooling:** each system's top 5 judgments are pooled and shuffled, and graded blind on a 0–3 scale (251 pairs).
- **Cut-off:** 3. P@3, MRR@3 and nDCG@3 are computed on each system's top 3.
- **Relevance:** a judgment is relevant when **any** lawyer gives it 2 or 3.
- **nDCG gain:** the mean of the lawyers' grades. The ideal ranking is the best 3 graded judgments for the FIR.
- **Test:** two-sided Wilcoxon signed-rank on per-FIR nDCG@3.

Because the any-lawyer rule is more lenient than the majority rule used in rounds 1 and 2, this round's precision is
not directly comparable with theirs. Report the rule alongside the numbers.

Score with: `python analyze_graders.py --round real_two_way lawyer1.xlsx lawyer2.xlsx`
