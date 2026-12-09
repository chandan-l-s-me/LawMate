# Precision-focused development — 17 November 2026

The new experiment improves measured Precision@5 on the original 30-FIR corpus4210
set. It is retrospective development, not an independent test. The newly supplied
partial Rating column was not read or used for training, selection or scoring.

| Condition | Method | Precision@5 | nDCG@5 | Pooled Recall@5 |
|---|---|---:|---:|---:|
| Full | Legacy | 0.74000 | 0.64838 | 0.42487 |
| Full | Precision-selected classifier | 0.78667 | 0.70304 | 0.43359 |
| Masked | Legacy | 0.70000 | 0.59920 | 0.39969 |
| Masked | Precision-selected classifier | 0.73333 | 0.64742 | 0.42065 |

Full: 118 relevant top-five slots versus 111, a gain of 7 out of 150.
Masked: 110 versus 105, a gain of 5 out of 150. Every FIR has five results.
These are Precision@5 figures, not overall accuracy or nDCG percentages.
The original >=0.800 nDCG@5 goal remains unmet.

## Uncertainty and errors

Paired 95% FIR-bootstrap intervals (10,000 draws, seed 20261117):

| Condition | Precision@5 difference | 95% CI | nDCG@5 difference | 95% CI |
|---|---:|---|---:|---|
| Full | +0.04667 | [-0.07333, +0.16017] | +0.05466 | [-0.06343, +0.16308] |
| Masked | +0.03333 | [-0.06667, +0.12667] | +0.04822 | [-0.03965, +0.13912] |

The intervals include no improvement. Full P@5 improves on 12 FIRs, declines on 7,
and ties on 11. Masked improves on 9, declines on 4, and ties on 17.

Full-condition precision gains occur in cheating (0.7333→0.8333), cheque dishonour
(0.6400→0.7600), and murder/attempt (0.7500→0.8000). Cruelty/dowry declines from
0.9000 to 0.8000; theft stays at 0.6667. These categories contain only 3–12 FIRs.
In the masked condition, cruelty/dowry also declines (0.9000→0.8500).
Per-category nDCG and recall can move differently from precision; see per_category.csv.
The classifier is therefore not enabled as the default.

## Method and integrity

- Binary relevance remains the previously declared corpus4210 rule: either original
  lawyer gives 2 or 3. This is not a new leniency rule. Original grades are unchanged.
- Primary model selection targets P@5, with nDCG@5 as the tie-breaker. P@5 always
  divides by five; returning fewer results does not inflate it.
- nDCG retains exponential gain on the original mean grades, log2 discounts, and
  the original six-system union-pool ideal. Recall remains pooled relevance recall.
- Five outer FIR-grouped folds, with four inner FIR-grouped folds for model selection.
  Each excluded FIR's predictions are saved before its labels are loaded for scoring.
- Logistic regression at C=0.1 or 1, Extra Trees, random forest and gradient boosting
  are compared with original features and with additional frozen cross-encoder scores.
- Equal training weight per FIR avoids letting larger candidate lists dominate.
- Only original condition-eligible candidates enter the experiment: 359 full and
  326 masked pairs. Other-condition-only documents and ungraded documents are not
  silently introduced or assigned zero relevance.
- The same historical FIRs have been inspected repeatedly. Nested CV limits fitting
  leakage, but it does not turn this into fresh independent validation.

## Changes and checks

New source: integrated/backend/precision_reranker.py and
integrated/evaluation/precision_experiment.py. The inference interface accepts only
candidate features/provenance and a saved model, rejects training-query hashes and
condition mismatches, and never reads lawyer files. Scores are ranking scores, not
validated confidence estimates. Models for each outer fold are saved beside this report.

Six new precision-specific tests passed. Together with relevant existing evaluation,
learned-ranker and passage tests, 20 tests passed. Saved-model inference reproduces
all 60 FIR-condition runs, including top-five IDs and scores. Original workbook
hashes remain unchanged. Full API/model-loading/OCR tests were not rerun this iteration.

The previous Python environment is absent. A new workspace-local .venv-eval contains
only evaluation dependencies; versions are captured in requirements-lock.txt.

To reproduce in a fresh run location, adjust OUT in precision_experiment.py; the
script refuses to overwrite an existing experiment directory. Run with:

```
.venv-eval/bin/python integrated/evaluation/precision_experiment.py
.venv-eval/bin/python -m unittest discover -s integrated/tests -p 'test_precision_reranker.py' -v
```

Artifacts: plan.json, results.json, folds.json, inner_search.csv, per_fir.csv,
per_category.csv, validation.json, tests.log, fold models and private predictions.
Do not distribute prediction keys or model-selection records as blind grader material.

Further confirmation requires a frozen implementation and genuinely new FIRs with
complete blind lawyer grades. The 43-pair Hybrid V2 packet remains a separate pending
assessment; scoring it would not validate these classifiers on new FIRs.
