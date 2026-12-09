# Evaluation results: retrieved judgments for Kannada FIRs

Graders: Lawyer C, Lawyer Cl, Lawyer G. 422 FIR–judgment pairs over 30 FIRs; 0 missing grades.

## 1. How each grader used the scale

| Grader | 0 | 1 | 2 | 3 | Mean |
|---|---|---|---|---|---|
| Lawyer C | 107 | 91 | 151 | 73 | 1.45 |
| Lawyer Cl | 209 | 175 | 32 | 6 | 0.61 |
| Lawyer G | 284 | 79 | 41 | 18 | 0.51 |

## 2. Agreement between graders

| Pair | Weighted kappa | Spearman | Exact agreement | Relevant/not agreement |
|---|---|---|---|---|
| Lawyer C / Lawyer Cl | 0.430 | 0.715 | 0.348 | 0.545 |
| Lawyer C / Lawyer G | 0.288 | 0.445 | 0.344 | 0.581 |
| Lawyer Cl / Lawyer G | 0.536 | 0.506 | 0.583 | 0.884 |

Fleiss' kappa on relevant (2–3) versus not relevant (0–1), all graders: **0.128**.

## 3. Results by variant

Each variant is scored on its own top 5. nDCG@5 uses the best five graded judgments for the FIR as the ideal, so a variant loses credit for good judgments that another variant found. Relevant means grade 2 or 3. For the consensus, the grade is the mean of the graders and a judgment is relevant when most graders gave it 2 or more.

### Consensus of all graders

|  | nDCG@5 | P@5 | MRR | Mean grade |
|---|---|---|---|---|
| A. Sections only | 0.681 | 0.213 | 0.352 | 1.124 |
| B. Facts only | 0.141 | 0.040 | 0.084 | 0.311 |
| C. FIR sections + facts | 0.610 | 0.200 | 0.361 | 1.049 |
| D. LawMate (similar-FIR weighting + facts) | 0.603 | 0.193 | 0.342 | 1.029 |

### Lawyer C

|  | nDCG@5 | P@5 | MRR | Mean grade |
|---|---|---|---|---|
| A. Sections only | 0.754 | 0.727 | 0.833 | 1.967 |
| B. Facts only | 0.153 | 0.173 | 0.244 | 0.560 |
| C. FIR sections + facts | 0.650 | 0.647 | 0.857 | 1.713 |
| D. LawMate (similar-FIR weighting + facts) | 0.646 | 0.640 | 0.851 | 1.687 |

### Lawyer Cl

|  | nDCG@5 | P@5 | MRR | Mean grade |
|---|---|---|---|---|
| A. Sections only | 0.599 | 0.087 | 0.199 | 0.793 |
| B. Facts only | 0.111 | 0.027 | 0.067 | 0.200 |
| C. FIR sections + facts | 0.546 | 0.133 | 0.278 | 0.767 |
| D. LawMate (similar-FIR weighting + facts) | 0.551 | 0.140 | 0.276 | 0.767 |

### Lawyer G

|  | nDCG@5 | P@5 | MRR | Mean grade |
|---|---|---|---|---|
| A. Sections only | 0.280 | 0.160 | 0.246 | 0.613 |
| B. Facts only | 0.061 | 0.033 | 0.076 | 0.173 |
| C. FIR sections + facts | 0.306 | 0.193 | 0.319 | 0.667 |
| D. LawMate (similar-FIR weighting + facts) | 0.291 | 0.187 | 0.308 | 0.633 |

### nDCG@5 at a glance

|  | Lawyer C | Lawyer Cl | Lawyer G | Consensus |
|---|---|---|---|---|
| A | 0.754 | 0.599 | 0.280 | 0.681 |
| B | 0.153 | 0.111 | 0.061 | 0.141 |
| C | 0.650 | 0.546 | 0.306 | 0.610 |
| D | 0.646 | 0.551 | 0.291 | 0.603 |

## 4. Statistical tests (consensus, per-FIR nDCG@5, n = 30)

Friedman test across the four variants: chi² = 46.63, p = 0.0000.

| Comparison | Mean difference | FIRs where first is better | FIRs where second is better | Ties | Wilcoxon p | Holm-adjusted p |
|---|---|---|---|---|---|---|
| B vs A | -0.540 | 3 | 27 | 0 | 0.000 | 0.000 |
| C vs A | -0.071 | 12 | 18 | 0 | 0.318 | 0.813 |
| D vs A | -0.078 | 14 | 16 | 0 | 0.271 | 0.813 |
| C vs B | 0.469 | 29 | 1 | 0 | 0.000 | 0.000 |
| D vs B | 0.462 | 30 | 0 | 0 | 0.000 | 0.000 |
| D vs C | -0.007 | 10 | 10 | 10 | 0.765 | 0.813 |

Per grader, Wilcoxon p for LawMate (D) against each variant:

| Grader | D vs A | D vs B | D vs C |
|---|---|---|---|
| Lawyer C | 0.122 | 0.000 | 0.758 |
| Lawyer Cl | 0.559 | 0.000 | 0.733 |
| Lawyer G | 0.936 | 0.001 | 0.272 |

## 5. Consensus nDCG@5 by offence type

| Offence type | A | B | C | D | Best | FIRs |
|---|---|---|---|---|---|---|
| Cheating / breach of trust | 0.772 | 0.064 | 0.629 | 0.563 | A | 4 |
| Cruelty / dowry | 0.544 | 0.069 | 0.681 | 0.606 | C | 3 |
| Hurt / intimidation | 0.849 | 0.088 | 0.270 | 0.312 | A | 4 |
| Murder / attempt to murder | 0.561 | 0.207 | 0.493 | 0.559 | A | 3 |
| Rioting / unlawful assembly | 0.763 | 0.140 | 0.627 | 0.558 | A | 3 |
| Road accident | 0.897 | 0.197 | 0.625 | 0.648 | A | 5 |
| Sexual offences against women | 0.642 | 0.141 | 0.731 | 0.728 | C | 3 |
| Theft / house-breaking / robbery | 0.385 | 0.191 | 0.796 | 0.799 | D | 5 |

## 6. What each variant found

| Variant | Judgments found | Relevant by consensus | Found only by this variant | Of those, relevant |
|---|---|---|---|---|
| A. Sections only | 150 | 32 | 135 | 29 |
| B. Facts only | 150 | 6 | 107 | 4 |
| C. FIR sections + facts | 150 | 30 | 25 | 6 |
| D. LawMate (similar-FIR weighting + facts) | 150 | 29 | 19 | 4 |

## 7. The automated section-overlap measure against the graders

Section Jaccard between the FIR and the judgment against the consensus grade: Spearman 0.568. Treating Jaccard ≥ 0.3 as relevant agrees with the consensus on 62% of pairs; of the pairs it calls relevant, 22% are relevant by consensus, and it finds 56% of the consensus-relevant pairs.

## 8. Similar FIRs (Part B)

| Grader | Mean grade (of 2) | Related or better | Same kind of incident |
|---|---|---|---|
| Lawyer C | 1.493 | 0.840 | 0.653 |
| Lawyer Cl | 1.047 | 0.767 | 0.280 |
| Lawyer G | 0.407 | 0.407 | 0.000 |
| Consensus | 0.982 | 0.793 | 0.260 |

Consensus mean grade by similarity rank: rank 1 1.17, rank 2 1.03, rank 3 0.87, rank 4 0.99, rank 5 0.86.

## 9. Sections suggested from similar FIRs (Part C)

| Grader | Judged worth considering |
|---|---|
| Lawyer C | 0.395 |
| Lawyer Cl | 0.419 |
| Lawyer G | 0.209 |
| Majority of graders | 0.395 |

All graders agree on 47% of the 43 suggestions.
