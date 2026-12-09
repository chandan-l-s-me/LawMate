# LawMate without stated sections versus facts-only search

## Round 1: 30 real held-out FIRs, 3 graders

| System | nDCG@5 | P@5 strict | MRR strict | P@5 lenient | MRR lenient | Hit@5 lenient | Mean grade |
|---|---|---|---|---|---|---|---|
| Facts only | 0.141 | 0.040 | 0.084 | 0.207 | 0.306 | 0.567 | 0.311 |
| LawMate, no sections | 0.453 | 0.120 | 0.253 | 0.453 | 0.608 | 0.733 | 0.733 |

- LawMate better on 23 of 30 FIRs, worse on 4, tied on 3
- nDCG@5 3.2× facts only; Wilcoxon signed-rank p = 3.2e-05
- LawMate's scores are lower bounds: 114 of 150 of its top-5 judgments were in the graded pool; the rest count as grade 0.

## Round 2: 30 synthetic FIRs written for the test, 2 graders

| System | nDCG@5 | P@5 strict | MRR strict | P@5 lenient | MRR lenient | Hit@5 lenient | Mean grade |
|---|---|---|---|---|---|---|---|
| Facts only | 0.423 | 0.153 | 0.284 | 0.447 | 0.586 | 0.833 | 0.950 |
| LawMate, no sections | 0.553 | 0.153 | 0.305 | 0.500 | 0.750 | 0.900 | 1.163 |

- LawMate better on 20 of 30 FIRs, worse on 10, tied on 0
- nDCG@5 1.3× facts only; Wilcoxon signed-rank p = 0.088

Strict: relevant when most graders gave grade 2 or 3 (the evaluation's definition). Lenient: grade 1 or more.
nDCG@5 uses the graders' mean grade, with the best five graded judgments for the FIR as the ideal.

## Both rounds pooled: 60 FIRs

| System | nDCG@5 | P@5 strict | MRR strict | P@5 lenient | MRR lenient | Hit@5 lenient | Mean grade |
|---|---|---|---|---|---|---|---|
| Facts only | 0.282 | 0.097 | 0.184 | 0.327 | 0.446 | 0.700 | 0.631 |
| LawMate, no sections | 0.503 | 0.137 | 0.279 | 0.477 | 0.679 | 0.817 | 0.948 |

- LawMate better on 43 of 60 FIRs, worse on 14, tied on 3
- nDCG@5 1.8× facts only; Wilcoxon signed-rank p = 4.2e-05
