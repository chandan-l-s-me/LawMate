# Boosting and bagging result

Nested five-fold FIR-level development evaluation, with four-fold model selection
inside each training partition. Eight configurations and two feature sets were
compared: LightGBM, XGBoost, Extra Trees, random forest, whole-FIR bootstrap bagging,
and rank ensembles, with/without cross-encoder features. Duplicate training FIR
copies never entered an excluded fold. Original mean grades and evaluation gains
were preserved. This is retrospective development, not independent confirmation.

| Condition | Original legacy nDCG@5 | Nested-selected nDCG@5 | Delta | Paired 95% CI |
|---|---:|---:|---:|---|
| Full | 0.64838 | 0.66732 | +0.01893 | [-0.09327,0.12394] |
| Masked | 0.59920 | 0.65423 | +0.05503 | [-0.02363,0.13462] |

All 30 FIRs are included in each condition. Pooled Recall@5 changes from
0.42487 to 0.41488/full and 0.39969 to 0.41752/masked. Neither nDCG improvement is
reliably distinguishable from zero with these intervals. The 0.800 goal was not
reached, and no default was changed. Detailed folds, source predictions and category
results are preserved alongside this report. Newly supplied Rating-column checks
are separate in ../lawyergrading_review/REPORT.md; those grades were not used here.
