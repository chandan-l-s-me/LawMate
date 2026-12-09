# Synthetic benchmark results

SEPARATE synthetic benchmark: 298 generated Kannada FIRs, 1788 generated case summaries (Claude Haiku), relevance fixed by construction (P@5/P@3/nDCG/MRR: only the scenario's own cases count). TypeP@5 = share of the top 5 that are grade>=2 cases of the SAME OFFENCE TYPE from any scenario (a looser, type-level relevance). Not comparable to, and never mixed with, the lawyer-graded 30-FIR evaluation on real judgments.

| code | P@5 | P@3 | nDCG@5 | MRR | TypeP@5 | P@5 95% CI |
|---|---|---|---|---|---|---|
| A | 0.133 | 0.147 | 0.160 | 0.205 | 0.842 | 0.106-0.161 |
| B | 0.159 | 0.179 | 0.221 | 0.355 | 0.932 | 0.141-0.177 |
| D | 0.195 | 0.227 | 0.270 | 0.422 | 0.930 | 0.175-0.214 |
| D-act | 0.207 | 0.258 | 0.292 | 0.456 | 0.969 | 0.187-0.227 |
| AH | 0.051 | 0.055 | 0.046 | 0.091 | 0.583 | 0.037-0.066 |
| DH | 0.179 | 0.198 | 0.242 | 0.379 | 0.904 | 0.160-0.199 |
| DH-act | 0.197 | 0.232 | 0.270 | 0.420 | 0.951 | 0.177-0.217 |
| D@0.0 | 0.177 | 0.197 | 0.231 | 0.338 | 0.903 | 0.156-0.198 |
| D@0.2 | 0.192 | 0.220 | 0.262 | 0.393 | 0.907 | 0.171-0.213 |
| D@0.4 | 0.202 | 0.237 | 0.280 | 0.424 | 0.909 | 0.182-0.223 |
| D@0.5 | 0.195 | 0.230 | 0.272 | 0.418 | 0.911 | 0.175-0.216 |
| D@0.8 | 0.178 | 0.211 | 0.250 | 0.399 | 0.948 | 0.159-0.197 |
| D-act@0.0 | 0.205 | 0.242 | 0.279 | 0.410 | 0.970 | 0.184-0.229 |
| D-act@0.2 | 0.218 | 0.256 | 0.304 | 0.455 | 0.972 | 0.197-0.241 |
| D-act@0.4 | 0.233 | 0.279 | 0.323 | 0.485 | 0.973 | 0.212-0.254 |
| D-act@0.5 | 0.223 | 0.270 | 0.312 | 0.472 | 0.973 | 0.204-0.244 |
| D-act@0.8 | 0.182 | 0.219 | 0.257 | 0.407 | 0.954 | 0.164-0.200 |

## TypeP@5 by offence type

| type | A | B | D | D-act | queries |
|---|---|---|---|---|---|
| Cheating / breach of trust / forgery | 0.863 | 0.989 | 1.000 | 1.000 | 35 |
| Cruelty / dowry | 0.760 | 0.800 | 0.920 | 0.920 | 10 |
| Excise / liquor | 0.000 | 0.953 | 0.565 | 0.976 | 17 |
| Hurt / assault | 0.946 | 0.908 | 0.992 | 0.992 | 48 |
| Kidnapping | 0.940 | 0.960 | 0.980 | 0.980 | 10 |
| Murder / attempt | 0.800 | 0.455 | 0.473 | 0.473 | 11 |
| Narcotics (NDPS) | 0.000 | 0.945 | 0.655 | 0.982 | 11 |
| Rioting | 0.600 | 0.000 | 0.000 | 0.000 | 1 |
| Road accident / negligence | 1.000 | 1.000 | 1.000 | 1.000 | 96 |
| Sexual offences | 0.733 | 0.911 | 0.867 | 1.000 | 9 |
| Theft / burglary / robbery | 0.928 | 0.920 | 0.992 | 0.992 | 50 |
