# LawMate boosting, bagging and deeper retrieval results

Full-input Precision@5 reached **0.8000 (120 of 150)** under the deeper retrieval policy selected by inner-fold nDCG@5. The same policy reached **0.7675 nDCG@5** and **0.8000 Precision@3 (72 of 90)**. Whole-FIR bagging produced **0.8111 Precision@3 (73 of 90)** under a separate policy.

These are retrospective development results on 30 synthetic FIRs and 455 unchanged scores from the independently grading lawyer. Independent blind nDCG@5 of 0.800 remains unverified. The observed development nDCG@5 is 0.0325 below that target.

The first experiment tested 39 configurations per outer fold across LightGBM LambdaMART, XGBoost ranking and pairwise logistic ranking. It compared raw retrieval features, cross-encoder features and within-query normalization. The second tested 48 configurations per outer fold. It added saved top-50 legacy and Hybrid V2 scores, reciprocal ranks and within-query rank percentiles for existing candidates, and included kernel ridge models trained on exponential gains. Both experiments compared single-model selection, whole-FIR bootstrap bagging with eight members, and rank fusion.

Five outer folds hold out entire FIRs, and four inner folds select configurations. Predictions are persisted before held-out grades are used for scoring. Each condition retains its original candidate pool and the same graded ideal per FIR. Candidate recall remains 0.8599 full and 0.6908 masked under the original judged-pool denominator. Only the GRADE column of Lawyergrading.xlsx supplies labels. The selection policy can pick different models across folds. Repeated experimentation on this collection limits the conclusions about generalization.

| Run | Condition | Policy | P@3 | nDCG@3 | P@5 | DCG@5 | nDCG@5 | Pooled Recall@5 |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Original features | full | best_ndcg | 0.7667 | 0.6918 | 0.7800 | 11.7211 | 0.7488 | 0.4967 |
| Original features | full | best_precision | 0.8000 | 0.7108 | 0.7800 | 11.8254 | 0.7545 | 0.5039 |
| Original features | full | boost_only | 0.7889 | 0.7073 | 0.7667 | 11.5070 | 0.7459 | 0.4767 |
| Original features | full | bagged_boost_8 | 0.8000 | 0.7185 | 0.7600 | 11.4980 | 0.7439 | 0.4823 |
| Original features | full | family_fusion | 0.7889 | 0.6926 | 0.7867 | 11.5282 | 0.7419 | 0.5072 |
| Original features | full | top3_equal | 0.7889 | 0.6969 | 0.7933 | 11.6979 | 0.7516 | 0.5139 |
| Original features | masked | best_ndcg | 0.6889 | 0.6677 | 0.6733 | 10.3346 | 0.6728 | 0.4422 |
| Original features | masked | best_precision | 0.7111 | 0.6723 | 0.6600 | 10.1630 | 0.6619 | 0.4343 |
| Original features | masked | boost_only | 0.6889 | 0.6717 | 0.6867 | 10.4664 | 0.6813 | 0.4478 |
| Original features | masked | bagged_boost_8 | 0.7111 | 0.6716 | 0.6733 | 10.2054 | 0.6550 | 0.4403 |
| Original features | masked | family_fusion | 0.6889 | 0.6640 | 0.6600 | 10.2418 | 0.6644 | 0.4372 |
| Original features | masked | top3_equal | 0.6778 | 0.6626 | 0.6467 | 10.0576 | 0.6535 | 0.4280 |
| Deeper retrieval | full | best_ndcg | 0.8000 | 0.7331 | 0.8000 | 12.1779 | 0.7675 | 0.4919 |
| Deeper retrieval | full | best_precision | 0.8000 | 0.7346 | 0.7800 | 11.8557 | 0.7648 | 0.5038 |
| Deeper retrieval | full | boost_only | 0.7889 | 0.7159 | 0.7533 | 11.4985 | 0.7365 | 0.4428 |
| Deeper retrieval | full | bagged_boost_8 | 0.8111 | 0.7276 | 0.7667 | 11.5608 | 0.7496 | 0.4939 |
| Deeper retrieval | full | family_fusion | 0.7889 | 0.7273 | 0.7800 | 11.9692 | 0.7660 | 0.4711 |
| Deeper retrieval | full | top3_equal | 0.7889 | 0.7312 | 0.7800 | 12.0326 | 0.7599 | 0.5094 |
| Deeper retrieval | masked | best_ndcg | 0.7667 | 0.7098 | 0.6933 | 10.7471 | 0.7019 | 0.4575 |
| Deeper retrieval | masked | best_precision | 0.7667 | 0.7106 | 0.6800 | 10.6855 | 0.6936 | 0.4367 |
| Deeper retrieval | masked | boost_only | 0.7667 | 0.7098 | 0.6933 | 10.7471 | 0.7019 | 0.4575 |
| Deeper retrieval | masked | bagged_boost_8 | 0.7556 | 0.7161 | 0.6800 | 10.7112 | 0.6960 | 0.4292 |
| Deeper retrieval | masked | family_fusion | 0.7667 | 0.7156 | 0.6867 | 10.6503 | 0.6947 | 0.4409 |
| Deeper retrieval | masked | top3_equal | 0.7778 | 0.7149 | 0.6867 | 10.7307 | 0.6976 | 0.4417 |

The full-input deeper retrieval policy improves upon legacy nDCG@5 (0.6346) by 0.1329 and upon the previous pairwise policy (0.7568) by 0.0107. The paired comparisons below use 10,000 FIR bootstrap draws. The intervals are exploratory and omit uncertainty from repeated experiment design and policy comparison.

| Condition | Control | Metric at 5 | Mean difference | 95% interval |
|---|---|---|---:|---|
| full | D | precision | +0.1400 | [+0.0467, +0.2400] |
| full | D | ndcg | +0.1329 | [+0.0528, +0.2145] |
| full | D | recall | +0.0550 | [-0.0577, +0.1569] |
| full | pairwise_ndcg_at5 | precision | +0.0333 | [-0.0267, +0.1000] |
| full | pairwise_ndcg_at5 | ndcg | +0.0107 | [-0.0527, +0.0893] |
| full | pairwise_ndcg_at5 | recall | +0.0042 | [-0.0872, +0.0864] |
| masked | DH | precision | +0.0667 | [-0.0267, +0.1533] |
| masked | DH | ndcg | +0.1109 | [+0.0337, +0.1861] |
| masked | DH | recall | +0.0419 | [-0.0408, +0.1215] |
| masked | pairwise_ndcg_at5 | precision | +0.0267 | [-0.0200, +0.0733] |
| masked | pairwise_ndcg_at5 | ndcg | +0.0320 | [-0.0073, +0.0744] |
| masked | pairwise_ndcg_at5 | recall | +0.0328 | [-0.0083, +0.0806] |

Full-input deeper retrieval Precision@5 has a 95% FIR bootstrap interval of [0.7067, 0.8800]. Its nDCG@5 interval is [0.7095, 0.8248]. Bagged Precision@3 has an interval of [0.6889, 0.9222].

Category breakdown for the deeper retrieval nDCG-selected policy at cutoff five.

| Condition | Category | FIRs | P@5 | nDCG@5 | Pooled Recall@5 |
|---|---|---:|---:|---:|---:|
| full | Cheating / breach of trust | 6 | 0.8000 | 0.6695 | 0.4203 |
| full | Cheque dishonour (NI Act s.138) | 5 | 0.9200 | 0.9277 | 0.7243 |
| full | Cruelty / dowry | 4 | 0.9000 | 0.7961 | 0.4306 |
| full | Murder / attempt to murder | 12 | 0.7333 | 0.7256 | 0.4251 |
| full | Theft / house-breaking / robbery | 3 | 0.7333 | 0.8258 | 0.5972 |
| masked | Cheating / breach of trust | 6 | 0.8333 | 0.8214 | 0.4617 |
| masked | Cheque dishonour (NI Act s.138) | 5 | 0.6800 | 0.6932 | 0.5071 |
| masked | Cruelty / dowry | 4 | 0.8000 | 0.6841 | 0.3931 |
| masked | Murder / attempt to murder | 12 | 0.6000 | 0.6334 | 0.4110 |
| masked | Theft / house-breaking / robbery | 3 | 0.6667 | 0.7756 | 0.6389 |

Lowest scoring FIRs for that policy:
- full — F12 (0.380), F04 (0.502), F16 (0.573), F25 (0.587)
- masked — F22 (0.000), F08 (0.266), F04 (0.320), F29 (0.392)

The first experiment did not improve full nDCG@5 over the previous pairwise result. Bagging improved early precision but traded away nDCG@5 relative to the deeper retrieval nDCG-selected policy. The deeper experiment uses cached scores from the previously executed retrieval run. Its new models are evaluation artifacts.

Both runs were replayed from 120 saved fold models, across 720 held-out FIR/condition/policy combinations. The audit recomputed metric values and precision counts, checked FIR separation and workbook hash, and saved verification.json and verified_precision_counts.csv per run. The integrated suite passed 54 tests and the evaluation contract suite passed three. This iteration tested the ranking experiments through their evaluation entry points.

Run the replay from the project root with:

    sh integrated/evaluation/run_boosting.sh integrated/evaluation/audit_boosting_workbook.py research_runs/single_workbook_deep_retrieval

The training command takes integrated/evaluation/boosting_workbook_experiment.py followed by --deep-retrieval through the same shell launcher. Training refuses to overwrite the previous output directory.
