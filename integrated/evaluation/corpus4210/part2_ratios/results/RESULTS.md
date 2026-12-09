# Evaluation results: retrieved judgments for Kannada FIRs

Graders: Lawyer1, Lawyer2. 343 FIR–judgment pairs over 30 FIRs; 0 missing grades.

## 1. How each grader used the scale

| Grader | 0 | 1 | 2 | 3 | Mean |
|---|---|---|---|---|---|
| Lawyer1 | 37 | 100 | 123 | 83 | 1.73 |
| Lawyer2 | 56 | 111 | 100 | 76 | 1.57 |

## 2. Agreement between graders

| Pair | Weighted kappa | Spearman | Exact agreement | Relevant/not agreement |
|---|---|---|---|---|
| Lawyer1 / Lawyer2 | 0.729 | 0.737 | 0.569 | 0.790 |

Fleiss' kappa on relevant (2–3) versus not relevant (0–1), all graders: **0.575**.

## 3. Results by variant

Each variant is scored on its own top 5; nDCG@k and P@k use its top k. nDCG@k uses the best k graded judgments for the FIR as the ideal, so a variant loses credit for good judgments that another variant found. Relevant means grade 2 or 3. For the consensus, the grade is the mean of the graders and a judgment is relevant when any grader gave it 2 or more.

### All graders combined (relevant if any grader gave 2 or 3)

|  | nDCG@5 | nDCG@3 | P@5 | P@3 | MRR | Mean grade |
|---|---|---|---|---|---|---|
| B. Facts only | 0.501 | 0.481 | 0.520 | 0.533 | 0.748 | 1.467 |
| D. LawMate (similar-FIR weighting + facts) | 0.670 | 0.635 | 0.740 | 0.756 | 0.878 | 1.833 |
| R00. LawMate, 0.0 semantic / 1.0 sections | 0.655 | 0.564 | 0.793 | 0.778 | 0.872 | 1.863 |
| R20. LawMate, 0.2 semantic / 0.8 sections | 0.660 | 0.592 | 0.793 | 0.822 | 0.861 | 1.867 |
| R40. LawMate, 0.4 semantic / 0.6 sections | 0.672 | 0.609 | 0.800 | 0.789 | 0.864 | 1.863 |
| R50. LawMate, 0.5 semantic / 0.5 sections | 0.665 | 0.623 | 0.760 | 0.778 | 0.876 | 1.833 |
| R80. LawMate, 0.8 semantic / 0.2 sections | 0.570 | 0.531 | 0.620 | 0.633 | 0.807 | 1.630 |

### Lawyer1

|  | nDCG@5 | nDCG@3 | P@5 | P@3 | MRR | Mean grade |
|---|---|---|---|---|---|---|
| B. Facts only | 0.439 | 0.431 | 0.420 | 0.456 | 0.692 | 1.420 |
| D. LawMate (similar-FIR weighting + facts) | 0.602 | 0.576 | 0.660 | 0.711 | 0.853 | 1.813 |
| R00. LawMate, 0.0 semantic / 1.0 sections | 0.710 | 0.625 | 0.773 | 0.756 | 0.850 | 2.060 |
| R20. LawMate, 0.2 semantic / 0.8 sections | 0.685 | 0.632 | 0.767 | 0.789 | 0.822 | 2.027 |
| R40. LawMate, 0.4 semantic / 0.6 sections | 0.675 | 0.601 | 0.767 | 0.756 | 0.828 | 2.007 |
| R50. LawMate, 0.5 semantic / 0.5 sections | 0.627 | 0.589 | 0.713 | 0.733 | 0.844 | 1.893 |
| R80. LawMate, 0.8 semantic / 0.2 sections | 0.497 | 0.467 | 0.520 | 0.544 | 0.751 | 1.573 |

### Lawyer2

|  | nDCG@5 | nDCG@3 | P@5 | P@3 | MRR | Mean grade |
|---|---|---|---|---|---|---|
| B. Facts only | 0.542 | 0.517 | 0.473 | 0.478 | 0.723 | 1.513 |
| D. LawMate (similar-FIR weighting + facts) | 0.699 | 0.662 | 0.640 | 0.678 | 0.803 | 1.853 |
| R00. LawMate, 0.0 semantic / 1.0 sections | 0.570 | 0.494 | 0.553 | 0.478 | 0.658 | 1.667 |
| R20. LawMate, 0.2 semantic / 0.8 sections | 0.602 | 0.536 | 0.560 | 0.544 | 0.691 | 1.707 |
| R40. LawMate, 0.4 semantic / 0.6 sections | 0.633 | 0.589 | 0.580 | 0.589 | 0.772 | 1.720 |
| R50. LawMate, 0.5 semantic / 0.5 sections | 0.664 | 0.626 | 0.600 | 0.611 | 0.818 | 1.773 |
| R80. LawMate, 0.8 semantic / 0.2 sections | 0.616 | 0.579 | 0.567 | 0.589 | 0.757 | 1.687 |

### nDCG@5 at a glance

|  | Lawyer1 | Lawyer2 | Consensus |
|---|---|---|---|
| B | 0.439 | 0.542 | 0.501 |
| D | 0.602 | 0.699 | 0.670 |
| R00 | 0.710 | 0.570 | 0.655 |
| R20 | 0.685 | 0.602 | 0.660 |
| R40 | 0.675 | 0.633 | 0.672 |
| R50 | 0.627 | 0.664 | 0.665 |
| R80 | 0.497 | 0.616 | 0.570 |

### nDCG@3 at a glance

|  | Lawyer1 | Lawyer2 | Consensus |
|---|---|---|---|
| B | 0.431 | 0.517 | 0.481 |
| D | 0.576 | 0.662 | 0.635 |
| R00 | 0.625 | 0.494 | 0.564 |
| R20 | 0.632 | 0.536 | 0.592 |
| R40 | 0.601 | 0.589 | 0.609 |
| R50 | 0.589 | 0.626 | 0.623 |
| R80 | 0.467 | 0.579 | 0.531 |

## 4. Statistical tests (consensus, per-FIR nDCG, n = 30)

### nDCG@5

Friedman test across the 7 variants: chi² = 43.59, p = 0.0000.

| Comparison | Mean difference | FIRs where first is better | FIRs where second is better | Ties | Wilcoxon p | Holm-adjusted p |
|---|---|---|---|---|---|---|
| D vs B | 0.168 | 25 | 5 | 0 | 5.5e-04 | 0.012 |
| R00 vs B | 0.154 | 23 | 7 | 0 | 0.009 | 0.131 |
| R20 vs B | 0.159 | 23 | 7 | 0 | 0.010 | 0.131 |
| R40 vs B | 0.171 | 24 | 6 | 0 | 0.005 | 0.092 |
| R50 vs B | 0.164 | 25 | 5 | 0 | 0.004 | 0.073 |
| R80 vs B | 0.068 | 22 | 5 | 3 | 0.001 | 0.022 |
| R00 vs D | -0.014 | 15 | 15 | 0 | 0.968 | 1.000 |
| R20 vs D | -0.009 | 14 | 16 | 0 | 0.984 | 1.000 |
| R40 vs D | 0.003 | 18 | 12 | 0 | 0.271 | 1.000 |
| R50 vs D | -0.004 | 17 | 12 | 1 | 0.358 | 1.000 |
| R80 vs D | -0.100 | 5 | 25 | 0 | 0.002 | 0.045 |
| R20 vs R00 | 0.005 | 8 | 11 | 11 | 0.687 | 1.000 |
| R40 vs R00 | 0.017 | 18 | 11 | 1 | 0.336 | 1.000 |
| R50 vs R00 | 0.010 | 15 | 14 | 1 | 0.627 | 1.000 |
| R80 vs R00 | -0.086 | 7 | 23 | 0 | 0.038 | 0.423 |
| R40 vs R20 | 0.012 | 17 | 9 | 4 | 0.367 | 1.000 |
| R50 vs R20 | 0.005 | 17 | 12 | 1 | 0.524 | 1.000 |
| R80 vs R20 | -0.091 | 6 | 24 | 0 | 0.016 | 0.197 |
| R50 vs R40 | -0.007 | 12 | 16 | 2 | 0.682 | 1.000 |
| R80 vs R40 | -0.103 | 6 | 24 | 0 | 0.009 | 0.131 |
| R80 vs R50 | -0.096 | 7 | 23 | 0 | 0.008 | 0.122 |

Per grader, Wilcoxon p on nDCG@5 for D (LawMate (similar-FIR weighting + facts)) against each other variant:

| Grader | D vs B | D vs R00 | D vs R20 | D vs R40 | D vs R50 | D vs R80 |
|---|---|---|---|---|---|---|
| Lawyer1 | 6.1e-04 | 0.003 | 0.010 | 0.005 | 0.033 | 0.002 |
| Lawyer2 | 5.5e-04 | 0.010 | 0.045 | 0.053 | 0.414 | 0.006 |

### nDCG@3

Friedman test across the 7 variants: chi² = 33.59, p = 0.0000.

| Comparison | Mean difference | FIRs where first is better | FIRs where second is better | Ties | Wilcoxon p | Holm-adjusted p |
|---|---|---|---|---|---|---|
| D vs B | 0.154 | 24 | 5 | 1 | 0.002 | 0.050 |
| R00 vs B | 0.083 | 21 | 9 | 0 | 0.052 | 0.705 |
| R20 vs B | 0.111 | 23 | 7 | 0 | 0.023 | 0.398 |
| R40 vs B | 0.128 | 24 | 6 | 0 | 0.023 | 0.398 |
| R50 vs B | 0.142 | 24 | 5 | 1 | 0.015 | 0.270 |
| R80 vs B | 0.050 | 16 | 4 | 10 | 0.014 | 0.261 |
| R00 vs D | -0.071 | 12 | 17 | 1 | 0.117 | 1.000 |
| R20 vs D | -0.043 | 11 | 18 | 1 | 0.336 | 1.000 |
| R40 vs D | -0.026 | 14 | 15 | 1 | 0.705 | 1.000 |
| R50 vs D | -0.012 | 12 | 12 | 6 | 0.568 | 1.000 |
| R80 vs D | -0.104 | 7 | 21 | 2 | 0.012 | 0.245 |
| R20 vs R00 | 0.028 | 10 | 7 | 13 | 0.177 | 1.000 |
| R40 vs R00 | 0.045 | 17 | 9 | 4 | 0.118 | 1.000 |
| R50 vs R00 | 0.059 | 17 | 11 | 2 | 0.101 | 1.000 |
| R80 vs R00 | -0.033 | 11 | 19 | 0 | 0.191 | 1.000 |
| R40 vs R20 | 0.017 | 13 | 10 | 7 | 0.412 | 1.000 |
| R50 vs R20 | 0.031 | 16 | 13 | 1 | 0.304 | 1.000 |
| R80 vs R20 | -0.061 | 8 | 21 | 1 | 0.056 | 0.705 |
| R50 vs R40 | 0.014 | 12 | 12 | 6 | 0.475 | 1.000 |
| R80 vs R40 | -0.078 | 7 | 22 | 1 | 0.050 | 0.705 |
| R80 vs R50 | -0.092 | 8 | 22 | 0 | 0.023 | 0.398 |

Per grader, Wilcoxon p on nDCG@3 for D (LawMate (similar-FIR weighting + facts)) against each other variant:

| Grader | D vs B | D vs R00 | D vs R20 | D vs R40 | D vs R50 | D vs R80 |
|---|---|---|---|---|---|---|
| Lawyer1 | 0.006 | 0.161 | 0.083 | 0.259 | 0.198 | 0.013 |
| Lawyer2 | 0.005 | 0.003 | 0.008 | 0.037 | 0.404 | 0.055 |

## 5. Consensus nDCG by offence type

### nDCG@5

| Offence type | B | D | R00 | R20 | R40 | R50 | R80 | Best | FIRs |
|---|---|---|---|---|---|---|---|---|---|
| Cheating / breach of trust | 0.293 | 0.694 | 0.686 | 0.709 | 0.756 | 0.715 | 0.408 | R40 | 6 |
| Cheque dishonour (NI Act s.138) | 0.850 | 0.580 | 0.288 | 0.260 | 0.301 | 0.374 | 0.798 | B | 5 |
| Cruelty / dowry | 0.512 | 0.691 | 0.744 | 0.809 | 0.737 | 0.740 | 0.557 | R20 | 4 |
| Murder / attempt to murder | 0.478 | 0.675 | 0.715 | 0.695 | 0.724 | 0.705 | 0.566 | R40 | 12 |
| Theft / house-breaking / robbery | 0.415 | 0.719 | 0.850 | 0.895 | 0.829 | 0.793 | 0.543 | R20 | 3 |


### nDCG@3

| Offence type | B | D | R00 | R20 | R40 | R50 | R80 | Best | FIRs |
|---|---|---|---|---|---|---|---|---|---|
| Cheating / breach of trust | 0.283 | 0.623 | 0.505 | 0.533 | 0.652 | 0.623 | 0.369 | R40 | 6 |
| Cheque dishonour (NI Act s.138) | 0.836 | 0.508 | 0.268 | 0.217 | 0.233 | 0.286 | 0.788 | B | 5 |
| Cruelty / dowry | 0.520 | 0.743 | 0.683 | 0.734 | 0.700 | 0.724 | 0.578 | D | 4 |
| Murder / attempt to murder | 0.430 | 0.626 | 0.623 | 0.650 | 0.658 | 0.677 | 0.501 | R50 | 12 |
| Theft / house-breaking / robbery | 0.437 | 0.760 | 0.784 | 0.913 | 0.831 | 0.838 | 0.482 | R20 | 3 |

## 6. What each variant found

| Variant | Judgments found | Relevant by consensus | Found only by this variant | Of those, relevant |
|---|---|---|---|---|
| B. Facts only | 150 | 78 | 28 | 7 |
| D. LawMate (similar-FIR weighting + facts) | 150 | 111 | 5 | 3 |
| R00. LawMate, 0.0 semantic / 1.0 sections | 150 | 119 | 19 | 16 |
| R20. LawMate, 0.2 semantic / 0.8 sections | 150 | 119 | 2 | 2 |
| R40. LawMate, 0.4 semantic / 0.6 sections | 150 | 120 | 2 | 2 |
| R50. LawMate, 0.5 semantic / 0.5 sections | 150 | 114 | 3 | 2 |
| R80. LawMate, 0.8 semantic / 0.2 sections | 150 | 93 | 3 | 0 |

## 7. The automated section-overlap measure against the graders

Section Jaccard between the FIR and the judgment against the consensus grade: Spearman 0.365. Treating Jaccard ≥ 0.3 as relevant agrees with the consensus on 56% of pairs; of the pairs it calls relevant, 90% are relevant by consensus, and it finds 38% of the consensus-relevant pairs.
