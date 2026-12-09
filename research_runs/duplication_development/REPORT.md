# Training-data duplication experiment — 17 November 2026

Implemented and tested the mentor-suggested duplication approach. Actual expanded
training feature datasets are saved in this directory. Originals, evaluation FIRs,
judgment indexes and lawyer grades were not modified or duplicated into evaluation.

## Results

All methods use the same 30 original FIRs for outer-fold evaluation, with five
unique judgments per FIR. Precision retains the original rule (either lawyer >=2);
nDCG uses exponential gain of the unchanged mean grades and the original union ideal.

| Method | Full Precision@5 | Full nDCG@5 | Masked Precision@5 | Masked nDCG@5 |
|---|---:|---:|---:|---:|
| Original legacy | 0.74000 | 0.64838 | 0.70000 | 0.59920 |
| Precision classifier, no duplication | 0.78667 | 0.70304 | 0.73333 | 0.64742 |
| Exact 2x training copies | 0.80000 | 0.71490 | 0.72667 | 0.64512 |
| Exact 5x training copies | 0.80000 | 0.69622 | 0.74000 | 0.64746 |
| Exact 10x training copies | 0.80000 | 0.70091 | 0.74667 | 0.64998 |
| Negative training examples copied 2x | 0.78667 | 0.69912 | 0.73333 | 0.65825 |
| Eight whole-FIR bootstrap models | 0.77333 | 0.69815 | 0.74000 | 0.64182 |
| Augmentation selected inside training folds | 0.78667 | 0.70455 | 0.73333 | 0.64852 |

The fixed 2x experiment reaches **80% full Precision@5**, NOT 0.800 nDCG@5.
It retrieves 120 relevant full-condition slots out of 150, versus 118 for the
same classifier without duplication and 111 for legacy. Only the extra two slots
are the incremental precision gain from duplication in this comparison.
Masked precision declines by one relevant slot versus the no-duplication classifier.

The fixed 2x gain over the no-duplication classifier is +0.01333 P@5, with paired
95% FIR-bootstrap interval [0.00000,0.03333]. The nDCG gain is +0.01185,
interval [-0.00213,0.02552]. Masked P@5 changes by -0.00667, interval
[-0.02000,0.00000]; masked nDCG changes by -0.00230, interval [-0.02096,0.01637].
These are exploratory intervals without confirmatory multiple-comparison claims.
All fixed recipes were specified before the run, but highlighting the most favorable
one afterward does not establish an independently selected winner.

When the augmentation choice is actually selected on inner training folds, P@5 is
unchanged from no duplication in both conditions. Its nDCG gains are only
+0.00151/full and +0.00109/masked, with intervals that include no improvement.
The original independent >=0.800 nDCG@5 goal remains unmet. Legacy stays the default.

## What was duplicated

Each outer fold has 24 distinct training FIRs and six excluded evaluation FIRs.
Copies are made only AFTER splitting original FIRs. Exact 5x copies represent
120 FIR occurrences but still just 24 independent FIRs in each training partition.

For example, full_fold1_training_5x_private.csv contains **1,430 training rows**
from **286 distinct FIR–judgment pairs belonging to 24 FIRs**. Every original pair
occurs exactly five times. Each row records original FIR ID, original pair ID,
judgment ID, copy number, fold, condition, both unchanged lawyer grades and features.
There are ten such expanded CSVs, covering both conditions and all five outer folds.

This increases the number of training examples presented to the learner, not the
number of independently sourced cases or judgments. Copying the same judgment into
the retrieval index would not create new relevant precedents, so the 4,210-judgment
index remains intact. Evaluation always deduplicates by original judgment identity.

## Technical design

- Base model and feature choices are fixed to the previous precision experiment's
  training-only selections in each outer fold. The no-duplication control exactly
  reproduces that experiment, providing a comparable control.
- Six predefined recipes are evaluated: none, exact 2x/5x/10x, double negative rows,
  and an eight-model whole-FIR bootstrap ensemble.
- Four grouped inner folds choose the recipe by P@5, then nDCG@5 as tie-breaker.
  Each recipe is also reported separately as a fixed ablation.
- Every prediction is persisted before excluded-FIR labels are loaded for scoring.
- Every replica retains original identity for leakage checks. Bagging samples whole
  training FIRs and never samples from excluded FIRs.
- Exact replication may change the effects of regularization, minimum leaf sizes
  and random sampling. It does not add legal facts or independent evidence. This
  experiment does not isolate which mechanism caused the small observed changes.
- New partial Rating-column grades are not accessed for this experiment.

The same historical 30 FIRs have been inspected in prior experiments; this remains
retrospective development despite grouped folds. A frozen recipe and new blinded
FIR evaluation are necessary for independent confirmation.

## Code, artifacts and checks

Source: integrated/backend/training_resampling.py and
integrated/evaluation/duplication_experiment.py. New regression tests cover replica
counts, unchanged labels, negative oversampling, and rejection of original FIRs
crossing the train/evaluation boundary.

All ten expanded training CSVs were checked: exactly five copies per original pair,
no excluded FIRs, identical grades/features across copies, 24 unique training FIRs.
Original lawyer workbook hashes are unchanged. The no-duplication control reproduces
all prior P@5, nDCG@5 and recall values. Twenty-five relevant regression tests passed.

Results: results.json, ablation_uncertainty.json, per_fir.csv, per_category.csv,
training_counts.csv, selection.json and validation.json. Expanded datasets and
prediction keys are private research artifacts, not blind grading packets.

Run using the workspace .venv-eval environment. duplication_experiment.py refuses
to overwrite its output directory; use a fresh output path when reproducing it.
