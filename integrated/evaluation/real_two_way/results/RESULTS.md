# Evaluation results: retrieved judgments for Kannada FIRs

Graders: Akhilesh, Chinnappa. 251 FIR–judgment pairs over 30 FIRs; 0 missing grades.

## 1. How each grader used the scale

| Grader | 0 | 1 | 2 | 3 | Mean |
|---|---|---|---|---|---|
| Akhilesh | 104 | 86 | 45 | 16 | 0.89 |
| Chinnappa | 49 | 51 | 78 | 73 | 1.70 |

## 2. Agreement between graders

| Pair | Weighted kappa | Spearman | Exact agreement | Relevant/not agreement |
|---|---|---|---|---|
| Akhilesh / Chinnappa | 0.552 | 0.789 | 0.343 | 0.625 |

Fleiss' kappa on relevant (2–3) versus not relevant (0–1), all graders: **0.232**.

## 3. Results by variant

Each variant is scored on its own top 3. nDCG@3 uses the best 3 graded judgments for the FIR as the ideal, so a variant loses credit for good judgments that another variant found. Relevant means grade 2 or 3. For the consensus, the grade is the mean of the graders and a judgment is relevant when any grader gave it 2 or more.

### All graders combined (relevant if any grader gave 2 or 3)

|  | nDCG@3 | P@3 | MRR | Mean grade |
|---|---|---|---|---|
| B. Facts only | 0.302 | 0.422 | 0.572 | 0.883 |
| E. LawMate, FIR's sections withheld | 0.716 | 0.811 | 0.861 | 1.772 |

### Akhilesh

|  | nDCG@3 | P@3 | MRR | Mean grade |
|---|---|---|---|---|
| B. Facts only | 0.199 | 0.111 | 0.161 | 0.533 |
| E. LawMate, FIR's sections withheld | 0.629 | 0.378 | 0.472 | 1.311 |

### Chinnappa

|  | nDCG@3 | P@3 | MRR | Mean grade |
|---|---|---|---|---|
| B. Facts only | 0.342 | 0.411 | 0.561 | 1.233 |
| E. LawMate, FIR's sections withheld | 0.769 | 0.811 | 0.861 | 2.233 |

### nDCG@3 at a glance

|  | Akhilesh | Chinnappa | Consensus |
|---|---|---|---|
| B | 0.199 | 0.342 | 0.302 |
| E | 0.629 | 0.769 | 0.716 |

## 4. Statistical tests (consensus, per-FIR nDCG@3, n = 30)

| Comparison | Mean difference | FIRs where first is better | FIRs where second is better | Ties | Wilcoxon p | Holm-adjusted p |
|---|---|---|---|---|---|---|
| E vs B | 0.413 | 27 | 3 | 0 | 8.0e-06 | 8.0e-06 |

Per grader, Wilcoxon p for E (LawMate, FIR's sections withheld) against each other variant:

| Grader | E vs B |
|---|---|
| Akhilesh | 1.1e-05 |
| Chinnappa | 7.5e-05 |

## 5. Consensus nDCG@3 by offence type

| Offence type | B | E | Best | FIRs |
|---|---|---|---|---|
| Cheating / breach of trust | 0.281 | 0.791 | E | 4 |
| Cruelty / dowry | 0.093 | 0.786 | E | 3 |
| Hurt / intimidation | 0.396 | 0.624 | E | 4 |
| Murder / attempt to murder | 0.436 | 0.600 | E | 3 |
| Rioting / unlawful assembly | 0.238 | 0.617 | E | 3 |
| Road accident | 0.254 | 0.799 | E | 5 |
| Sexual offences against women | 0.340 | 0.736 | E | 3 |
| Theft / house-breaking / robbery | 0.355 | 0.720 | E | 5 |

## 6. What each variant found

| Variant | Judgments found | Relevant by consensus | Found only by this variant | Of those, relevant |
|---|---|---|---|---|
| B. Facts only | 150 | 66 | 101 | 33 |
| E. LawMate, FIR's sections withheld | 150 | 120 | 101 | 87 |

## 7. The automated section-overlap measure against the graders

Section Jaccard between the FIR and the judgment against the consensus grade: Spearman 0.723. Treating Jaccard ≥ 0.3 as relevant agrees with the consensus on 52% of pairs; of the pairs it calls relevant, 100% are relevant by consensus, and it finds 22% of the consensus-relevant pairs.
