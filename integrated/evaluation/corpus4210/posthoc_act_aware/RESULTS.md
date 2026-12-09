# Post-hoc: LawMate with act-aware section matching

Runs LawMate with act-aware section matching (pipeline.run(..., act_aware=True)) at several
semantic weights and scores each top 5 against the grades already returned for the
corpus4210 round (both parts, 558 pairs). Nothing is regraded. A retrieved pair that was
never graded is counted as not relevant and as grade 0, so P@5 and nDCG@5 are lower
bounds; the upper bound counts every such pair as relevant. Relevance and gain follow the
round's rule: relevant when any grader gave 2 or 3, gain = mean grade, ideal = best 5
graded judgments for the FIR over all 558 pairs.

The change and the weights were chosen after the grades were seen, on these same 30 FIRs.

| system | semantic_weight | P@5 lower | P@5 upper | nDCG@5 lower | Ungraded pairs (of 150) |
|---|---|---|---|---|---|
| LawMate as graded | 0.400 | 0.800 | 0.800 | 0.616 | 0 |
| LawMate as graded | 0.450 | 0.793 | 0.793 | 0.617 | 0 |
| LawMate as graded | 0.500 | 0.760 | 0.760 | 0.612 | 0 |
| LawMate as graded | 0.550 | 0.773 | 0.780 | 0.622 | 1 |
| LawMate as graded | 0.600 | 0.740 | 0.740 | 0.619 | 0 |
| LawMate act-aware | 0.400 | 0.793 | 0.880 | 0.657 | 13 |
| LawMate act-aware | 0.450 | 0.813 | 0.873 | 0.671 | 9 |
| LawMate act-aware | 0.500 | 0.793 | 0.840 | 0.666 | 7 |
| LawMate act-aware | 0.550 | 0.807 | 0.853 | 0.681 | 7 |
| LawMate act-aware | 0.600 | 0.780 | 0.820 | 0.676 | 6 |

## Act-aware P@5 (lower bound) by offence type

| offence_type | 0.4 | 0.45 | 0.5 | 0.55 | 0.6 |
|---|---|---|---|---|---|
| Cheating / breach of trust | 0.900 | 0.900 | 0.833 | 0.833 | 0.800 |
| Cheque dishonour (NI Act s.138) | 0.520 | 0.600 | 0.640 | 0.720 | 0.800 |
| Cruelty / dowry | 0.800 | 0.900 | 0.900 | 0.900 | 0.850 |
| Murder / attempt to murder | 0.867 | 0.833 | 0.817 | 0.800 | 0.767 |
| Theft / house-breaking / robbery | 0.733 | 0.800 | 0.733 | 0.800 | 0.667 |
