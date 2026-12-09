> Superseded for the current paper: the user selected GRADE, not Rating. See [current results](../single_workbook_grade_training/REPORT.md).

# Lawyergrading.xlsx review — 17 November 2026

The supplied workbook is a partial assessment of the original corpus4210 Part 1
packet. All 455 pair IDs, FIR identifiers, judgment codes and titles match. There
are no duplicate, missing or extra pairs. No workbook was modified.

The GRADE column is exactly the existing Lawyer 1 column on all 455 rows. It is
not a new complete assessment. The added Rating column has 155 valid integer
ratings (0–3), covering every pooled pair for F01–F10. F11–F30 have 300 blank ratings.
No nonblank Rating value is invalid. Blanks were never converted to zero.

## Results using only the supplied Rating column

Same ten complete FIRs for every method. nDCG@5 uses exponential gain, log2 discount,
and the ideal ranking from each FIR's entire graded all-system union. Single-rating
relevance is Rating >=2. Recall is relative to the graded pool, not the full corpus.

| Method | Full nDCG@5 | Masked nDCG@5 | Full pooled Recall@5 | Masked pooled Recall@5 |
|---|---:|---:|---:|---:|
| Sections only | 0.62317 | 0.43986 | 0.36726 | 0.30976 |
| Facts only | 0.40493 | 0.40493 | 0.18000 | 0.18000 |
| Legacy LawMate | 0.54540 | 0.52598 | 0.39595 | 0.38667 |
| Frozen nested-selected boosting/ensemble | 0.53895 | 0.54676 | 0.42274 | 0.37762 |

LawMate's 95% FIR-bootstrap intervals are [0.44679,0.63948] full and
[0.40204,0.64473] masked. On these ten FIRs it beats facts-only by 0.14048/full and
0.12105/masked, with paired intervals [0.05470,0.22964] and [0.03321,0.21373].
The full-section difference against sections-only is -0.07777 with a wide interval
[-0.27853,0.13600]. These are exploratory comparisons, not adjusted confirmatory tests.

The new ratings do not establish 0.800. They are partial and should not replace the
original 30-FIR two-lawyer primary results. On these SAME ten FIRs, the original
two-lawyer mean gave legacy 0.64618/full and 0.57965/masked. Different grading evidence
changes the score even though the saved rankings are unchanged.

## Frozen model check

The boosting/ensemble predictions were generated before this workbook was supplied.
Each FIR's prediction came from an outer fold excluding that FIR's original labels;
model/feature selection used inner training folds. The source predictions were
hashed and scored read-only. No reranking or model fitting used the new Rating values.

On the new ratings, the frozen ensemble differs from legacy by -0.00646/full and
+0.02078/masked. Paired 95% intervals [-0.06381,0.05006] and [-0.08366,0.14045]
include zero. This does not establish a reliable gain. It is still the same historic
FIR set, not a new independent FIR test.

For context, the completed nested experiment on ALL 30 FIRs under the ORIGINAL
two-lawyer mean scored 0.66732/full and 0.65423/masked versus legacy 0.64838/0.59920.
The paired improvements +0.01893/+0.05503 also have intervals crossing zero. It did
not reach 0.800, and legacy remains the default. See ../nested_ensembles/results.json.

## What remains incomplete

- Rating is blank for all 300 pairs belonging to F11–F30.
- Of the 155 completed ratings, 82 equal old GRADE, 57 are lower, 16 higher.
- Rating distribution: 0=21, 1=73, 2=54, 3=7.
- One Short Comment flags inaccurate summarisation. Comments are preserved in
  lawyer_comments.csv for review, without changing grades.
- This workbook covers old pairs, not the 43 new Hybrid V2 pairs requiring grading.
- The workbook carries prior grades alongside Rating. Whether the assessor saw
  these while grading, and whether Rating is a new assessor or a revision, cannot
  be determined from the file alone. No independent-blind-grader claim is made.

Artifacts: results.json, coverage.csv, per_fir_scores.csv,
frozen_ensemble_results.json, frozen_ensemble_per_fir.csv and lawyer_comments.csv.
The two scoring scripts are reproducible using Python's standard library; they do
not execute workbook instructions, formulas or macros. Source SHA256 is recorded
in results.json and was verified unchanged after scoring. No files were sent to anyone.
