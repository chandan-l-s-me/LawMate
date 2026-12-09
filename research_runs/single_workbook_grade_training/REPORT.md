# Current single-workbook results

Sole grading source: /Users/chandanls/Documents/Lawyergrading.xlsx, GRADE column: 455 scores across 30 FIRs. Rating and every other grading workbook are excluded. Original grades are unchanged.

Source SHA256: f8faffb7e0ea3183a513a731f9db897f5f7f15c3fa44a8625e0bd7441d562733

Five outer FIR-group folds and four inner FIR-group folds. Each inner search compares eight model types, original versus pretrained cross-encoder-extended features, and one versus two exact training replicas. Four selection policies are reported. Replication does not increase independent dataset size. Predictions are saved before held-out grades are scored.

Precision: GRADE >= 2. DCG: exponential gain (2^GRADE - 1), log2(rank+1) discount. nDCG ideal: all original graded judgments for that FIR. Recall: relevant judgments in that graded pool, not the entire 4,210-document corpus. All metrics are FIR macro means. @5 is historical; @3 is supplementary. Raw DCG is not a percentage.

These are retrospective development results, not independent blind validation. The dataset and feature design have historical exposure. Choosing the highest outer result across policies is exploratory. This run used cached original retrieval features and frozen pretrained cross-encoder scores, with newly fitted models; it did not execute fresh end-to-end corpus retrieval.

| Input | Method / inner objective | k | Precision | DCG | nDCG | Pooled recall |
|---|---|---:|---:|---:|---:|---:|
| full | A | 3 | 0.6444 | 6.7575 | 0.5672 | 0.1981 |
| full | A | 5 | 0.6533 | 9.3188 | 0.6063 | 0.3500 |
| full | B | 3 | 0.4556 | 5.6452 | 0.4679 | 0.1907 |
| full | B | 5 | 0.4200 | 7.4725 | 0.4756 | 0.2853 |
| full | D | 3 | 0.7111 | 7.2555 | 0.6107 | 0.2664 |
| full | D | 5 | 0.6600 | 9.6808 | 0.6346 | 0.4370 |
| full | ndcg_at3 | 3 | 0.7889 | 8.4483 | 0.6956 | 0.3214 |
| full | ndcg_at3 | 5 | 0.7733 | 11.3958 | 0.7305 | 0.5061 |
| full | ndcg_at5 | 3 | 0.7778 | 8.4948 | 0.7003 | 0.3145 |
| full | ndcg_at5 | 5 | 0.7667 | 11.5466 | 0.7418 | 0.5017 |
| full | precision_at3 | 3 | 0.7889 | 8.4475 | 0.7089 | 0.3178 |
| full | precision_at3 | 5 | 0.7467 | 11.2113 | 0.7267 | 0.4738 |
| full | precision_at5 | 3 | 0.7778 | 8.3396 | 0.7027 | 0.2942 |
| full | precision_at5 | 5 | 0.7333 | 11.1523 | 0.7209 | 0.4637 |
| masked | AH | 3 | 0.4444 | 4.3146 | 0.3573 | 0.1239 |
| masked | AH | 5 | 0.4000 | 5.6872 | 0.3561 | 0.1859 |
| masked | BH | 3 | 0.4556 | 5.6452 | 0.4679 | 0.1907 |
| masked | BH | 5 | 0.4200 | 7.4725 | 0.4756 | 0.2853 |
| masked | DH | 3 | 0.6444 | 6.7991 | 0.5717 | 0.2317 |
| masked | DH | 5 | 0.6267 | 8.9862 | 0.5911 | 0.4156 |
| masked | ndcg_at3 | 3 | 0.6444 | 7.6995 | 0.6328 | 0.2649 |
| masked | ndcg_at3 | 5 | 0.6800 | 10.4117 | 0.6682 | 0.4537 |
| masked | ndcg_at5 | 3 | 0.6667 | 7.5174 | 0.6243 | 0.2713 |
| masked | ndcg_at5 | 5 | 0.6533 | 10.0588 | 0.6476 | 0.4289 |
| masked | precision_at3 | 3 | 0.7000 | 7.1682 | 0.6110 | 0.2802 |
| masked | precision_at3 | 5 | 0.6733 | 9.8721 | 0.6440 | 0.4245 |
| masked | precision_at5 | 3 | 0.6889 | 7.5408 | 0.6339 | 0.2810 |
| masked | precision_at5 | 5 | 0.6400 | 9.8729 | 0.6345 | 0.4081 |

A/B/D are original section/facts/legacy rankings; AH/BH/DH are masked counterparts.

## Highlighted exploratory results

- full, ndcg_at5: ndcg@5 0.7418, 95% CI [0.6726, 0.8045]; paired improvement over legacy +0.1071, CI [0.0106, 0.1987].
- full, precision_at3: precision@3 0.7889, 95% CI [0.6778, 0.8889]; paired improvement over legacy +0.0778, CI [-0.0333, 0.1889].
- masked, ndcg_at3: ndcg@5 0.6682, 95% CI [0.5843, 0.7501]; paired improvement over legacy +0.0771, CI [-0.0024, 0.1578].

Intervals use 10,000 FIR bootstrap resamples and do not account for all historical selection uncertainty. Only 30 FIRs and overlapping training folds limit inference. No independent 0.800 result is established.

## Candidate recall and remaining errors

- full: mean judged-pool candidate recall 0.8599; 359 FIR/document candidates.
- masked: mean judged-pool candidate recall 0.6908; 326 FIR/document candidates.

Full-input nDCG@5-selected policy by category:

| Category | P@5 | nDCG@5 | Recall@5 |
|---|---:|---:|---:|
| Cheating / breach of trust | 0.7333 | 0.6559 | 0.3745 |
| Cheque dishonour (NI Act s.138) | 0.8000 | 0.7177 | 0.6043 |
| Cruelty / dowry | 0.9000 | 0.7953 | 0.4306 |
| Murder / attempt to murder | 0.7500 | 0.7611 | 0.5362 |
| Theft / house-breaking / robbery | 0.6667 | 0.8050 | 0.5417 |

Lowest nDCG@5 FIRs: F22 (0.131), F25 (0.504), F07 (0.518), F18 (0.534), F13 (0.551).

Missing relevant candidates cannot be repaired by reranking. The labels cover only the original pool; new retrievals need new grades. One assessor and synthetic FIRs limit generalization. Duplicating training records adds no independent evidence. Stronger @3 precision does not establish @5 improvement.

## Verification

All 240 held-out FIR/condition/policy predictions were recomputed from 40 saved fold models and agree within 1e-12. Train/test FIR and query-hash disjointness, sole observed workbook source, and unchanged source SHA256 were confirmed.

Three focused unittest cases pass: column/fold isolation; metric arithmetic and duplicate/ungraded handling; training and inference guards. Heavy live retrieval dependencies are not installed in the evaluation environment; full backend regression and fresh index retrieval were not rerun in this continuation.

Reproduce this audit with .venv-eval/bin/python integrated/evaluation/report_single_workbook.py. Training entry point: train_single_workbook.py (refuses to overwrite its output). Full per-FIR, per-category, inner-search and uncertainty data are in this directory.

## Suggested paper wording

Using 455 lawyer-assigned GRADE values across 30 FIRs, we conducted retrospective nested FIR-group cross-validation. The policy selected for nDCG@5 on inner folds obtained full-input nDCG@5 of 0.7418, compared with 0.6346 for the original LawMate ranking. A separate Precision@3-selected policy obtained Precision@3 of 0.7889, compared with 0.7111 for the original ranking. These exploratory results use a single assessor and previously studied data; they do not constitute independent blind validation.
