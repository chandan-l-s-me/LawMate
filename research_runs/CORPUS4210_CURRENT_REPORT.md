# Current evaluation: corpus4210

User-confirmed latest evaluation: integrated/evaluation/corpus4210. This supersedes
the previous real_two_way selection. The historical 0.8168 result is not a result
for this evaluation and is not evidence of achieving the current target.

Recomputed from both unchanged graded/part1 workbooks: 455 pairs, 30 synthetic FIRs.
Each workbook's pair/grade mapping equals its original Part 1 copy. Source hashes
are recorded in corpus4210_current/results.json and verified unchanged after scoring.

| Condition | Sections-only nDCG@5 | Facts-only nDCG@5 | LawMate nDCG@5 | LawMate pooled Recall@5 |
|---|---:|---:|---:|---:|
| Full | 0.53490 | 0.48990 | 0.64838 | 0.42487 |
| Masked | 0.32167 | 0.48990 | 0.59920 | 0.39969 |

LawMate 95% FIR-bootstrap intervals: full [0.58713, 0.70760], masked
[0.53655, 0.66120]. Gain remains exponential on the mean of unchanged grades;
IDCG uses the Part 1 six-system graded union. Recall relevance remains either
lawyer >=2. Empty sections-only lists count as zero; all methods include 30 FIRs.
Part 2 is not added to this primary IDCG pool.

Final-code retrieval rerun: original and current legacy both reproduce LawMate's
full and masked nDCG exactly. Alpha is 0.6, five neighbour FIRs, 4,210 judgments.
Predictions are persisted by a separate label-free process before scoring.

| Condition | Legacy known-relevant candidate recall | Hybrid V2 known-relevant candidate recall | Paired gain, 95% bootstrap CI |
|---|---:|---:|---|
| Full | 0.63039 | 0.90695 | +0.27655 [0.19242, 0.36153] |
| Masked | 0.63039 | 0.90175 | +0.27136 [0.18453, 0.36279] |

Candidate recall measures coverage of historically graded relevant documents, not
exhaustive corpus relevance. Hybrid uses on average 373.2/full and 371.6/masked
candidates versus legacy's 200. This is a development finding, not an independent test.

Hybrid's known-relevant top-five recall is 0.31480/full and 0.31764/masked, below
legacy. Novel candidates are unknown, not irrelevant: 56/full and 58/masked top-five
slots lack Part 1 grades. Therefore no complete Hybrid nDCG or relevance Recall@5
is claimed. Legacy stays the default.

Across conditions there are 79 unique pairs without Part 1 grades. Of these, 36
appear in Part 2's key, whose two workbooks have valid complete 103-pair grades.
That leaves 43 unique pairs requiring fresh grades. needs_fresh_grades.csv contains
those pairs, FIR narratives and full judgment text without method/rank identities.
Before combining Part 2 and new grades, define a common expanded ideal pool for
ALL compared methods and report that comparison separately from the primary results.
No existing grade is modified and Part 2 was not used to retune the model.

Artifacts in corpus4210_current:
- results.json: exact scores, uncertainty, input workbook hashes and coverage.
- original_per_fir.csv / original_per_category.csv: baseline breakdowns.
- candidate_recall_per_fir.csv / candidate_recall_per_category.csv: new retrieval breakdowns.
- manifest.json: retrieval configuration and source hashes.
- needs_fresh_grades.csv: 43-pair grading packet; never distribute private ranking files.

Reproduction (existing output directories are not overwritten): run
compare_hybrid_modes.py with --output pointing to a fresh directory. The scoring
script audit_corpus4210.py currently reads research_runs/corpus4210_current.
No supervised models were trained, and these historically exposed synthetic FIRs
cannot become an independent test through resplitting. New held-out FIRs remain
necessary for a confirmatory 0.800 claim.

## Subsequent ranking development

Two additional experiments are documented in RANKING_DEVELOPMENT_REPORT.md. Neither
achieved 0.800 or improved validation reliably. Legacy remains the default. The
fixed development partition is now recorded under ranker_development; it is not an
independent test.

## Precision-focused experiment, 17 November 2026

See precision_development/REPORT.md. Nested development Precision@5 rises from
0.7400 to 0.7867/full and 0.7000 to 0.7333/masked; nDCG@5 is 0.7030/0.6474.
Intervals include no improvement; this is not independent confirmation. Legacy
remains the default. The newly supplied partial Rating column was not used.

## Training duplication experiment

See duplication_development/REPORT.md. Fixed 2x training duplication yields full
Precision@5 0.8000 and nDCG@5 0.7149; masked results are 0.7267/0.6451.
This is an exploratory fixed-recipe result, not independent 0.800 nDCG. Inner-fold
selection of augmentation leaves precision unchanged from the previous classifier.
Actual 5x replicated training CSVs and provenance checks are saved.

## 18 November precision audit and expanded-data experiments

See EXPANDED_POOL_AND_PRECISION_AUDIT.md. The exact 0.800 was independently
recomputed as 120/150 relevant slots under the original either-lawyer rule.
Both-lawyer agreement yields 0.6067 for that model. Using the additional 103
Part 2 graded pairs and a learned/legacy fusion did not exceed 0.800 precision.
The expanded 558-pair analysis uses a separately declared common ideal for all methods.
