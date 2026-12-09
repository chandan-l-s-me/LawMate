# Evaluation results: retrieved judgments for Kannada FIRs

Graders: Lawyer1, Lawyer2. 455 FIR–judgment pairs over 30 FIRs; 0 missing grades.

## 1. How each grader used the scale

| Grader | 0 | 1 | 2 | 3 | Mean |
|---|---|---|---|---|---|
| Lawyer1 | 68 | 129 | 166 | 92 | 1.62 |
| Lawyer2 | 100 | 138 | 118 | 99 | 1.47 |

## 2. Agreement between graders

| Pair | Weighted kappa | Spearman | Exact agreement | Relevant/not agreement |
|---|---|---|---|---|
| Lawyer1 / Lawyer2 | 0.705 | 0.713 | 0.558 | 0.782 |

Fleiss' kappa on relevant (2–3) versus not relevant (0–1), all graders: **0.564**.

## 3. Results by variant

Each variant is scored on its own top 5; nDCG@k and P@k use its top k. nDCG@k uses the best k graded judgments for the FIR as the ideal, so a variant loses credit for good judgments that another variant found. Relevant means grade 2 or 3. For the consensus, the grade is the mean of the graders and a judgment is relevant when any grader gave it 2 or more.

### All graders combined (relevant if any grader gave 2 or 3)

|  | nDCG@5 | nDCG@3 | P@5 | P@3 | MRR | Mean grade |
|---|---|---|---|---|---|---|
| A. Sections only | 0.535 | 0.495 | 0.673 | 0.644 | 0.700 | 1.696 |
| B. Facts only | 0.490 | 0.473 | 0.520 | 0.533 | 0.748 | 1.467 |
| D. LawMate (similar-FIR weighting + facts) | 0.648 | 0.622 | 0.740 | 0.756 | 0.878 | 1.833 |
| AH. Sections only, some sections hidden | 0.322 | 0.318 | 0.433 | 0.500 | 0.550 | 1.438 |
| BH. Facts only, some sections hidden | 0.490 | 0.473 | 0.520 | 0.533 | 0.748 | 1.467 |
| DH. LawMate, some sections hidden | 0.599 | 0.585 | 0.700 | 0.711 | 0.789 | 1.730 |

### Lawyer1

|  | nDCG@5 | nDCG@3 | P@5 | P@3 | MRR | Mean grade |
|---|---|---|---|---|---|---|
| A. Sections only | 0.606 | 0.567 | 0.653 | 0.644 | 0.698 | 1.857 |
| B. Facts only | 0.476 | 0.468 | 0.420 | 0.456 | 0.692 | 1.420 |
| D. LawMate (similar-FIR weighting + facts) | 0.635 | 0.611 | 0.660 | 0.711 | 0.853 | 1.813 |
| AH. Sections only, some sections hidden | 0.356 | 0.357 | 0.400 | 0.444 | 0.500 | 1.552 |
| BH. Facts only, some sections hidden | 0.476 | 0.468 | 0.420 | 0.456 | 0.692 | 1.420 |
| DH. LawMate, some sections hidden | 0.591 | 0.572 | 0.627 | 0.644 | 0.752 | 1.740 |

### Lawyer2

|  | nDCG@5 | nDCG@3 | P@5 | P@3 | MRR | Mean grade |
|---|---|---|---|---|---|---|
| A. Sections only | 0.442 | 0.404 | 0.460 | 0.456 | 0.525 | 1.536 |
| B. Facts only | 0.495 | 0.468 | 0.473 | 0.478 | 0.723 | 1.513 |
| D. LawMate (similar-FIR weighting + facts) | 0.634 | 0.602 | 0.640 | 0.678 | 0.803 | 1.853 |
| AH. Sections only, some sections hidden | 0.277 | 0.269 | 0.313 | 0.356 | 0.390 | 1.324 |
| BH. Facts only, some sections hidden | 0.495 | 0.468 | 0.473 | 0.478 | 0.723 | 1.513 |
| DH. LawMate, some sections hidden | 0.579 | 0.570 | 0.580 | 0.633 | 0.739 | 1.720 |

### nDCG@5 at a glance

|  | Lawyer1 | Lawyer2 | Consensus |
|---|---|---|---|
| A | 0.606 | 0.442 | 0.535 |
| B | 0.476 | 0.495 | 0.490 |
| D | 0.635 | 0.634 | 0.648 |
| AH | 0.356 | 0.277 | 0.322 |
| BH | 0.476 | 0.495 | 0.490 |
| DH | 0.591 | 0.579 | 0.599 |

### nDCG@3 at a glance

|  | Lawyer1 | Lawyer2 | Consensus |
|---|---|---|---|
| A | 0.567 | 0.404 | 0.495 |
| B | 0.468 | 0.468 | 0.473 |
| D | 0.611 | 0.602 | 0.622 |
| AH | 0.357 | 0.269 | 0.318 |
| BH | 0.468 | 0.468 | 0.473 |
| DH | 0.572 | 0.570 | 0.585 |

## 4. Statistical tests (consensus, per-FIR nDCG, n = 30)

### nDCG@5

Friedman test across the 6 variants: chi² = 35.09, p = 0.0000.

| Comparison | Mean difference | FIRs where first is better | FIRs where second is better | Ties | Wilcoxon p | Holm-adjusted p |
|---|---|---|---|---|---|---|
| B vs A | -0.045 | 13 | 17 | 0 | 0.504 | 1.000 |
| D vs A | 0.113 | 17 | 13 | 0 | 0.237 | 1.000 |
| AH vs A | -0.213 | 1 | 24 | 5 | 5.8e-05 | 8.6e-04 |
| BH vs A | -0.045 | 13 | 17 | 0 | 0.504 | 1.000 |
| DH vs A | 0.064 | 14 | 16 | 0 | 0.730 | 1.000 |
| D vs B | 0.158 | 25 | 5 | 0 | 5.1e-04 | 0.006 |
| AH vs B | -0.168 | 12 | 18 | 0 | 0.106 | 0.745 |
| BH vs B | 0.000 | 0 | 0 | 30 | 1.000 | 1.000 |
| DH vs B | 0.109 | 22 | 8 | 0 | 0.008 | 0.069 |
| AH vs D | -0.327 | 7 | 23 | 0 | 7.1e-05 | 9.9e-04 |
| BH vs D | -0.158 | 5 | 25 | 0 | 5.1e-04 | 0.006 |
| DH vs D | -0.049 | 2 | 21 | 7 | 0.002 | 0.021 |
| BH vs AH | 0.168 | 18 | 12 | 0 | 0.106 | 0.745 |
| DH vs AH | 0.278 | 23 | 7 | 0 | 4.6e-04 | 0.006 |
| DH vs BH | 0.109 | 22 | 8 | 0 | 0.008 | 0.069 |

Per grader, Wilcoxon p on nDCG@5 for D (LawMate (similar-FIR weighting + facts)) against each other variant:

| Grader | D vs A | D vs B | D vs AH | D vs BH | D vs DH |
|---|---|---|---|---|---|
| Lawyer1 | 0.968 | 6.7e-04 | 0.003 | 6.7e-04 | 0.007 |
| Lawyer2 | 0.028 | 8.0e-04 | 5.0e-05 | 8.0e-04 | 0.002 |

### nDCG@3

Friedman test across the 6 variants: chi² = 37.16, p = 0.0000.

| Comparison | Mean difference | FIRs where first is better | FIRs where second is better | Ties | Wilcoxon p | Holm-adjusted p |
|---|---|---|---|---|---|---|
| B vs A | -0.022 | 12 | 18 | 0 | 0.558 | 1.000 |
| D vs A | 0.127 | 20 | 9 | 1 | 0.117 | 0.819 |
| AH vs A | -0.177 | 3 | 21 | 6 | 2.3e-04 | 0.003 |
| BH vs A | -0.022 | 12 | 18 | 0 | 0.558 | 1.000 |
| DH vs A | 0.090 | 17 | 11 | 2 | 0.339 | 1.000 |
| D vs B | 0.149 | 24 | 5 | 1 | 0.003 | 0.033 |
| AH vs B | -0.155 | 14 | 16 | 0 | 0.185 | 1.000 |
| BH vs B | 0.000 | 0 | 0 | 30 | 1.000 | 1.000 |
| DH vs B | 0.112 | 23 | 5 | 2 | 0.026 | 0.256 |
| AH vs D | -0.304 | 6 | 24 | 0 | 7.9e-05 | 0.001 |
| BH vs D | -0.149 | 5 | 24 | 1 | 0.003 | 0.033 |
| DH vs D | -0.037 | 3 | 11 | 16 | 0.048 | 0.384 |
| BH vs AH | 0.155 | 16 | 14 | 0 | 0.185 | 1.000 |
| DH vs AH | 0.267 | 22 | 7 | 1 | 7.7e-04 | 0.010 |
| DH vs BH | 0.112 | 23 | 5 | 2 | 0.026 | 0.256 |

Per grader, Wilcoxon p on nDCG@3 for D (LawMate (similar-FIR weighting + facts)) against each other variant:

| Grader | D vs A | D vs B | D vs AH | D vs BH | D vs DH |
|---|---|---|---|---|---|
| Lawyer1 | 0.600 | 0.006 | 0.004 | 0.006 | 0.023 |
| Lawyer2 | 0.021 | 0.004 | 2.2e-04 | 0.004 | 0.155 |

## 5. Consensus nDCG by offence type

### nDCG@5

| Offence type | A | B | D | AH | BH | DH | Best | FIRs |
|---|---|---|---|---|---|---|---|---|
| Cheating / breach of trust | 0.547 | 0.288 | 0.680 | 0.455 | 0.288 | 0.684 | DH | 6 |
| Cheque dishonour (NI Act s.138) | 0.159 | 0.847 | 0.577 | 0.000 | 0.847 | 0.493 | B | 5 |
| Cruelty / dowry | 0.703 | 0.492 | 0.665 | 0.422 | 0.492 | 0.619 | A | 4 |
| Murder / attempt to murder | 0.680 | 0.455 | 0.634 | 0.433 | 0.455 | 0.565 | A | 12 |
| Theft / house-breaking / robbery | 0.330 | 0.434 | 0.738 | 0.012 | 0.434 | 0.715 | D | 3 |


### nDCG@3

| Offence type | A | B | D | AH | BH | DH | Best | FIRs |
|---|---|---|---|---|---|---|---|---|
| Cheating / breach of trust | 0.515 | 0.289 | 0.635 | 0.426 | 0.289 | 0.662 | DH | 6 |
| Cheque dishonour (NI Act s.138) | 0.139 | 0.836 | 0.508 | 0.000 | 0.836 | 0.440 | B | 5 |
| Cruelty / dowry | 0.709 | 0.508 | 0.729 | 0.450 | 0.508 | 0.676 | D | 4 |
| Murder / attempt to murder | 0.615 | 0.412 | 0.596 | 0.430 | 0.412 | 0.539 | A | 12 |
| Theft / house-breaking / robbery | 0.280 | 0.434 | 0.749 | 0.006 | 0.434 | 0.734 | D | 3 |

## 6. What each variant found

| Variant | Judgments found | Relevant by consensus | Found only by this variant | Of those, relevant |
|---|---|---|---|---|
| A. Sections only | 140 | 101 | 114 | 76 |
| B. Facts only | 150 | 78 | 0 | 0 |
| D. LawMate (similar-FIR weighting + facts) | 150 | 111 | 15 | 14 |
| AH. Sections only, some sections hidden | 105 | 65 | 81 | 42 |
| BH. Facts only, some sections hidden | 150 | 78 | 0 | 0 |
| DH. LawMate, some sections hidden | 150 | 105 | 14 | 10 |

## 7. The automated section-overlap measure against the graders

Section Jaccard between the FIR and the judgment against the consensus grade: Spearman 0.180. Treating Jaccard ≥ 0.3 as relevant agrees with the consensus on 62% of pairs; of the pairs it calls relevant, 73% are relevant by consensus, and it finds 62% of the consensus-relevant pairs.
