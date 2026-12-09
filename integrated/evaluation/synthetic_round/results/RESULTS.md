# Evaluation results: retrieved judgments for Kannada FIRs

Graders: lawyer akhilesh, lawyer chinnappa. 455 FIR–judgment pairs over 30 FIRs; 0 missing grades.

## 1. How each grader used the scale

| Grader | 0 | 1 | 2 | 3 | Mean |
|---|---|---|---|---|---|
| lawyer akhilesh | 211 | 162 | 67 | 15 | 0.75 |
| lawyer chinnappa | 114 | 24 | 264 | 53 | 1.56 |

## 2. Agreement between graders

| Pair | Weighted kappa | Spearman | Exact agreement | Relevant/not agreement |
|---|---|---|---|---|
| lawyer akhilesh / lawyer chinnappa | 0.392 | 0.587 | 0.360 | 0.462 |

Fleiss' kappa on relevant (2–3) versus not relevant (0–1), all graders: **-0.093**.

## 3. Results by variant

Each variant is scored on its own top 5. nDCG@5 uses the best five graded judgments for the FIR as the ideal, so a variant loses credit for good judgments that another variant found. Relevant means grade 2 or 3. For the consensus, the grade is the mean of the graders and a judgment is relevant when most graders gave it 2 or more.

### Consensus of all graders

|  | nDCG@5 | P@5 | MRR | Mean grade |
|---|---|---|---|---|
| A. Sections only | 0.527 | 0.173 | 0.257 | 1.329 |
| B. Facts only | 0.423 | 0.153 | 0.284 | 0.950 |
| C. FIR sections + facts | 0.643 | 0.260 | 0.417 | 1.437 |
| D. LawMate (similar-FIR weighting + facts) | 0.648 | 0.207 | 0.413 | 1.373 |
| E. LawMate, FIR's sections withheld | 0.553 | 0.153 | 0.305 | 1.163 |

### lawyer akhilesh

|  | nDCG@5 | P@5 | MRR | Mean grade |
|---|---|---|---|---|
| A. Sections only | 0.367 | 0.173 | 0.257 | 0.829 |
| B. Facts only | 0.392 | 0.173 | 0.329 | 0.720 |
| C. FIR sections + facts | 0.475 | 0.260 | 0.417 | 0.953 |
| D. LawMate (similar-FIR weighting + facts) | 0.483 | 0.207 | 0.413 | 0.860 |
| E. LawMate, FIR's sections withheld | 0.431 | 0.173 | 0.332 | 0.713 |

### lawyer chinnappa

|  | nDCG@5 | P@5 | MRR | Mean grade |
|---|---|---|---|---|
| A. Sections only | 0.645 | 0.793 | 0.833 | 1.829 |
| B. Facts only | 0.420 | 0.487 | 0.626 | 1.180 |
| C. FIR sections + facts | 0.749 | 0.867 | 0.933 | 1.920 |
| D. LawMate (similar-FIR weighting + facts) | 0.752 | 0.840 | 0.958 | 1.887 |
| E. LawMate, FIR's sections withheld | 0.626 | 0.700 | 0.848 | 1.613 |

### nDCG@5 at a glance

|  | lawyer akhilesh | lawyer chinnappa | Consensus |
|---|---|---|---|
| A | 0.367 | 0.645 | 0.527 |
| B | 0.392 | 0.420 | 0.423 |
| C | 0.475 | 0.749 | 0.643 |
| D | 0.483 | 0.752 | 0.648 |
| E | 0.431 | 0.626 | 0.553 |

## 4. Statistical tests (consensus, per-FIR nDCG@5, n = 30)

Friedman test across the 5 variants: chi² = 22.46, p = 0.0002.

| Comparison | Mean difference | FIRs where first is better | FIRs where second is better | Ties | Wilcoxon p | Holm-adjusted p |
|---|---|---|---|---|---|---|
| B vs A | -0.104 | 14 | 16 | 0 | 0.177 | 0.532 |
| C vs A | 0.117 | 19 | 8 | 3 | 0.039 | 0.272 |
| D vs A | 0.122 | 19 | 10 | 1 | 0.061 | 0.369 |
| E vs A | 0.026 | 16 | 13 | 1 | 0.689 | 1.000 |
| C vs B | 0.221 | 23 | 5 | 2 | 0.002 | 0.015 |
| D vs B | 0.225 | 25 | 5 | 0 | 0.003 | 0.023 |
| E vs B | 0.130 | 20 | 10 | 0 | 0.088 | 0.369 |
| D vs C | 0.005 | 7 | 11 | 12 | 0.647 | 1.000 |
| E vs C | -0.091 | 8 | 19 | 3 | 0.068 | 0.369 |
| E vs D | -0.096 | 5 | 17 | 8 | 0.022 | 0.177 |

Per grader, Wilcoxon p for LawMate (D) against each variant:

| Grader | D vs A | D vs B | D vs C | D vs E |
|---|---|---|---|---|
| lawyer akhilesh | 0.179 | 0.098 | 0.911 | 0.131 |
| lawyer chinnappa | 0.035 | 0.000 | 0.523 | 0.022 |

## 5. Consensus nDCG@5 by offence type

| Offence type | A | B | C | D | E | Best | FIRs |
|---|---|---|---|---|---|---|---|
| Cheating / breach of trust | 0.555 | 0.412 | 0.624 | 0.646 | 0.678 | E | 8 |
| Cruelty / dowry | 0.672 | 0.167 | 0.856 | 0.856 | 0.653 | C | 2 |
| Hurt / intimidation | 0.537 | 0.595 | 0.557 | 0.494 | 0.484 | B | 3 |
| Murder / attempt to murder | 0.634 | 0.380 | 0.678 | 0.681 | 0.420 | D | 11 |
| Other / none stated | 0.000 | 0.939 | 0.939 | 0.262 | 0.262 | B | 2 |
| Sexual offences against women | 0.013 | 0.360 | 0.141 | 0.659 | 0.975 | E | 1 |
| Theft / house-breaking / robbery | 0.474 | 0.284 | 0.482 | 0.802 | 0.760 | D | 3 |

## 6. What each variant found

| Variant | Judgments found | Relevant by consensus | Found only by this variant | Of those, relevant |
|---|---|---|---|---|
| A. Sections only | 140 | 26 | 126 | 20 |
| B. Facts only | 150 | 23 | 83 | 7 |
| C. FIR sections + facts | 150 | 39 | 27 | 5 |
| D. LawMate (similar-FIR weighting + facts) | 150 | 31 | 2 | 0 |
| E. LawMate, FIR's sections withheld | 150 | 23 | 44 | 5 |

## 7. The automated section-overlap measure against the graders

Section Jaccard between the FIR and the judgment against the consensus grade: Spearman 0.288. Treating Jaccard ≥ 0.3 as relevant agrees with the consensus on 62% of pairs; of the pairs it calls relevant, 22% are relevant by consensus, and it finds 48% of the consensus-relevant pairs.

## 8. Similar FIRs (Part B)

| Grader | Mean grade (of 2) | Related or better | Same kind of incident |
|---|---|---|---|
| lawyer akhilesh | 0.700 | 0.527 | 0.173 |
| lawyer chinnappa | 1.167 | 0.967 | 0.200 |
| Consensus | 0.933 | 0.520 | 0.147 |

Consensus mean grade by similarity rank: rank 1 1.13, rank 2 0.90, rank 3 0.97, rank 4 0.82, rank 5 0.85.

## 9. Sections suggested from similar FIRs (Part C)

| Grader | Judged worth considering |
|---|---|
| lawyer akhilesh | 0.319 |
| lawyer chinnappa | 0.449 |
| Majority of graders | 0.319 |

All graders agree on 87% of the 69 suggestions.

## 10. By how the FIR's sections were stated (consensus nDCG@5)

| FIR group | A | B | C | D | E |
|---|---|---|---|---|---|
| Sections stated correctly (22 FIRs) | 0.644 | 0.373 | **0.710** | 0.697 | 0.539 |
| Sections stated wrongly (6 FIRs: F04, F06, F14, F22, F25, F28) | 0.271 | 0.433 | 0.302 | 0.597 | **0.700** |
| No IPC section, cheque bounce only (2 FIRs: F19, F21) | 0.000 | **0.939** | **0.939** | 0.262 | 0.262 |

When the stated sections are wrong, the variants that trust them (A, C) collapse, while the
variants that weigh sections across similar FIRs (D) or ignore the stated ones (E) hold up.
With only 6 such FIRs this is indicative, not significant; both graders show the same direction.
For cheque-bounce FIRs the similar-FIR sections mislead (the pipeline weights only IPC/BNS
sections, not NI Act 138), and facts-only search does best.
