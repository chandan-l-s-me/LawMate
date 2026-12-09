# Precision audit and additional-data experiments — 18 November 2026

No further result exceeded the earlier exploratory 80.0% Precision@5. No independent
0.800 nDCG@5 result has been achieved. Labels, evaluation denominators and held-out
boundaries were preserved.

## Why the exact 0.800 occurs

An independent arithmetic script reread the two original Part 1 workbooks and the
saved predictions, rather than trusting the earlier summary CSV. For 2x, 5x and 10x
training duplication, each run returns 150 full-condition result slots, of which
exactly 120 satisfy the original relevance rule. Thus P@5 = 120/150 = 0.800.
The 5x and 10x ordered lists match the 2x lists on only 8 and 5 of 30 FIRs,
respectively. The same precision count does not imply identical rankings;
their nDCG values differ.

The primary rule is **either original lawyer gives 2 or 3**. It was already specified
in corpus4210/PROTOCOL.md, not introduced to obtain this result. Supplementary rules
were checked consistently for every method:

| Full-condition method | Primary: either lawyer >=2 | Supplementary: both >=2 | Supplementary: mean >=2 |
|---|---:|---:|---:|
| Legacy | 0.7400 | 0.5600 | 0.5800 |
| Fixed 2x duplication | 0.8000 | 0.6067 | 0.6467 |

These alternate columns are sensitivity analyses, not replacement metrics or changed
grades. The primary 80% does not mean 80% agreement from both lawyers. The new partial
Rating column was not used in these experiments.

Audit artifacts are in duplication_development:
independent_arithmetic_audit.json, independent_arithmetic_slot_audit_private.csv,
and precision_definition_sensitivity_all_methods.csv.

## Additional real graded examples

Part 2 supplies 103 additional unique FIR–judgment pairs with two existing grades,
bringing the common graded union from 455 to 558 pairs. The eight full-section
source lists (sections, facts, legacy, and five existing alpha variants) make 471
pairs eligible versus the old 359. Of the 112 newly eligible full-condition pairs,
103 are new graded pairs and nine were previously eligible only under other original
source lists but are genuinely returned by a full-condition ratio source here.

There are still only 30 distinct FIRs. More graded pairs do not create independent
FIRs. Full-only ratio candidates were not allowed into masked evaluation.

Both experiments use the same five outer FIR folds. Classifier and fusion selection
use four grouped inner folds within training. Predictions are saved before outer
FIR grades are loaded for scoring. Grades remain unchanged.

The first experiment compares training on the original eligible pairs with training
on all expanded eligible pairs, while evaluating both on the same expanded candidate
pool. The second blends a classifier's reciprocal ranking with legacy's reciprocal
ranking, selecting the blend within training folds.

## Common expanded-pool results

All rows below use the SAME 558-pair ideal pool and relevant-document denominator.
Legacy nDCG is therefore 0.6192 here rather than the primary study's 0.6484.
Its retrieved judgments and grades have not changed; only the separately declared,
larger analysis pool changes IDCG. Do not substitute this analysis for the original
455-pair primary study or compare nDCG across the two pools without this distinction.

| Full-condition method | Precision@5 | nDCG@5 | Pooled Recall@5 |
|---|---:|---:|---:|
| Legacy | 0.7400 | 0.6192 | 0.3420 |
| Rank-feature classifier, trained on original eligible pairs | 0.7600 | 0.5818 | 0.3249 |
| Same feature/model family, trained on expanded eligible pairs | 0.7667 | 0.5897 | 0.3315 |
| Training-selected learned/legacy fusion | 0.7867 | 0.6188 | 0.3576 |
| Earlier fixed 2x predictions, rescored on this same ideal | 0.8000 | 0.6803 | 0.3457 |

Additional training pairs produce only +0.0067 precision versus the original-data
classifier, paired 95% bootstrap interval [-0.0533,+0.0667]. This is not a reliable gain.

The learned/legacy blend adds +0.0467 precision versus legacy, interval approximately
[0.0000,+0.0867], while nDCG changes by -0.0004, interval [-0.0648,+0.0615].
The lower precision bound is numerically about 4e-18 and must be interpreted as zero,
not as proof of significance. These are exploratory intervals after repeated work on
the same historical FIRs, not confirmatory multiple-testing-adjusted evidence.

These new feature sets use eight source ranks and corpus metadata, not the earlier
E5/cross-encoder feature set. The original-versus-expanded training comparison is
controlled within that common feature set; differences from prior classifiers are
not attributable solely to additional data.

## Implementation and validation

New source modules:
- integrated/backend/multisource_retrieval.py
- integrated/evaluation/expanded_pool_experiment.py
- integrated/evaluation/protected_fusion_experiment.py

The retriever can construct the eight source lists without grades or evaluation keys.
Feature validation rejects absent provenance and invalid ranks, and the full-only
retriever rejects masked-mode use. Live E5 inference for this new wrapper has not
been rerun in the current evaluation environment; these experiments use the existing
source rankings recorded before this work.

Thirty-two relevant tests passed. All 471 stored fusion predictions were reproduced
from the saved models. All four original Part 1/Part 2 workbook hashes were verified
unchanged. Grade exports and the original retrieval indexes were not altered.
Per-FIR, per-category, selection, model and prediction artifacts are preserved in
expanded_pool_development and protected_fusion_development.

The new methods were not promoted to the default. The stronger next evidence needs
new FIRs and complete blind grading; repeated changes to these same 30 FIRs cannot
establish independent performance, regardless of the numerical score.
