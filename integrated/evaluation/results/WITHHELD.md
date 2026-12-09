# Sections withheld: provisional scores

Scored against the grades already collected. A judgment nobody graded counts as not relevant, so E and E-app are lower bounds.

## Coverage

| Variant | Top-5 slots already graded | FIRs fully graded |
|---|---|---|
| E | 114/150 (76%) | 10/30 |
| E-app | 120/150 (80%) | 15/30 |

For E-app, 8 of 30 narratives name a section themselves.

## Consensus scores beside the earlier variants

| Variant | nDCG@5 | P@5 | MRR | Mean grade |
|---|---|---|---|---|
| A. Sections only (sections given) | 0.681 | 0.213 | 0.352 | 1.124 |
| B. Facts only | 0.141 | 0.040 | 0.084 | 0.311 |
| C. FIR sections + facts (sections given) | 0.610 | 0.200 | 0.361 | 1.049 |
| D. LawMate (sections given) | 0.603 | 0.193 | 0.342 | 1.029 |
| E. LawMate, sections withheld (lower bound) | 0.453 | 0.120 | 0.253 | 0.733 |
| E-app. LawMate, no Act & Section field (lower bound) | 0.466 | 0.120 | 0.258 | 0.762 |

## Tests on per-FIR consensus nDCG@5 (n = 30)

- E vs B: mean difference +0.312, E better on 24 FIRs, worse on 4, p = 0.0000
- E vs D: mean difference -0.150, E better on 0 FIRs, worse on 25, p = 0.0000
- E-app vs B: mean difference +0.325, E-app better on 24 FIRs, worse on 4, p = 0.0000
- E-app vs D: mean difference -0.137, E-app better on 1 FIRs, worse on 22, p = 0.0001

## Per grader, nDCG@5

| Variant | Lawyer C | Lawyer Cl | Lawyer G |
|---|---|---|---|
| E | 0.499 | 0.392 | 0.196 |
| E-app | 0.516 | 0.400 | 0.197 |

## Consensus nDCG@5 by offence type

| Offence type | E | E-app | B | D |
|---|---|---|---|---|
| Cheating / breach of trust | 0.369 | 0.369 | 0.064 | 0.563 |
| Cruelty / dowry | 0.546 | 0.546 | 0.069 | 0.606 |
| Hurt / intimidation | 0.177 | 0.211 | 0.088 | 0.312 |
| Murder / attempt to murder | 0.310 | 0.310 | 0.207 | 0.559 |
| Rioting / unlawful assembly | 0.419 | 0.436 | 0.140 | 0.558 |
| Road accident | 0.588 | 0.618 | 0.197 | 0.648 |
| Sexual offences against women | 0.540 | 0.557 | 0.141 | 0.728 |
| Theft / house-breaking / robbery | 0.602 | 0.602 | 0.191 | 0.799 |
