# corpus4210 ranking development — 16 November 2026

This continues the user-selected corpus4210 evaluation. The target is genuinely
independent nDCG@5 >=0.800, not a threshold forced on existing grades.

## Fixed development experiment

A label-free feature process generated only candidates retrieved by at least one
original method in the exact condition: 359 full-condition pairs, 326 masked.
The 455-pair graded union remains the fixed nDCG ideal pool. Other-condition-only
candidates never enter training or ranking. Raw lawyer grades are unchanged.

Twenty FIRs were assigned to training and ten to validation by normalized-narrative
hash, before this experiment opened the workbooks. The split is in
ranker_development/split_and_plan.json. These FIRs have historical exposure; neither
partition is a new independent test. No independent test data were available.
Character 3–5-gram TF-IDF maximum cross-split similarity was 0.4123. This diagnostic
does not establish absence of semantic/template overlap or shared incidents.

Three models were compared using five-fold FIR-grouped CV within the training set:
rank-only Extra Trees, richer Extra Trees, and regularized Ridge. Rich features add
E5 semantic similarity, Act-aware declared/inferred coverage and judgment metadata.
No gold category, raw document ID, lawyer grade or hidden section is an input.
Both conditions selected Ridge based on training CV. Validation predictions were
saved before validation grades were loaded for scoring.

| Condition | Legacy on same 10 FIRs | Selected ranker | Paired difference, 95% bootstrap CI |
|---|---:|---:|---|
| Full | 0.64402 | 0.62955 | -0.01446 [-0.26379, 0.16085] |
| Masked | 0.59668 | 0.60943 | +0.01274 [-0.02861, 0.05525] |

This did not establish a reliable improvement; the model is not the default.
The subset legacy values differ from the all-30 baseline (0.64838/0.59920) because
the comparison uses only the same ten validation FIRs. Per-FIR, category and recall
results are in ranker_development/validation_per_fir.csv and validation_per_category.csv.

## Inference implementation and validation

learned_reranker.py accepts retrieved candidates and a fixed feature schema; it
rejects candidates with no source rank, mixed conditions and training-query hashes.
source_union_retriever.py builds source lists from the actual indexes without any
evaluation key. An end-to-end parity check passed on all 30 FIRs in both conditions:
all candidate IDs, source ranks and feature vectors match the development inputs.
No API default was changed.

rerank_new_fir.py provides an explicit experimental inference command. It takes only
text and visible_acts, never labels or an answer key. For masked inference the caller
must supply the reduced field. It refuses to overwrite an existing prediction file.
Stored sklearn models use the 20 training FIRs only and are research artifacts.

## Multilingual cross-encoder experiment

The official BAAI/bge-reranker-v2-m3 weights were downloaded into the workspace,
pinned at revision 953dc6f6f85a1b2dbfca4c34a2796e7dde08d41e. Reference:
https://huggingface.co/BAAI/bge-reranker-v2-m3 . The official card identifies v2-m3
as multilingual; this does not demonstrate Kannada legal expertise.

All inference is local. No FIR or judgment text is transmitted for remote inference.
reasoning_reranker.py uses three fixed passage sources: a facts excerpt, the window
with most reasoning-related cue words, and the final 180 words. The strongest passage
logit supplies the document score. This is a heuristic passage selection, not a
verified identification of the holding. Query and passage budgets are 256 and 224
tokens; long Kannada narratives are truncated, a material limitation.

The fusion options were fixed before scoring: cross-encoder reciprocal-rank weights
0, 0.25, 0.5, 0.75, 1 against legacy reciprocal rank. Weight selection uses only the
20 training FIRs; validation predictions are persisted before validation scoring.
Condition-specific eligibility is maintained even when a pair's cross score is cached
across conditions. Predictions are not drawn from cross-condition invisible candidates.

All 455 unique pair predictions completed locally in 489.2 seconds. There are 359
eligible full-condition and 326 eligible masked-condition pairs; these are the
original strict source-list unions, not the larger Hybrid V2 candidate pools.
No new/ungraded judgment was silently assigned relevance zero.

Training selected cross-rank weight 1.0/full and 0.75/masked. Results on the same
fixed ten validation FIRs:

| Condition | Legacy nDCG@5 | Selected cross fusion nDCG@5 | Legacy pooled Recall@5 | Cross fusion pooled Recall@5 | Paired nDCG difference, 95% CI |
|---|---:|---:|---:|---:|---|
| Full | 0.64402 | 0.61461 | 0.40722 | 0.35703 | -0.02941 [-0.11570, 0.06826] |
| Masked | 0.59668 | 0.53712 | 0.38953 | 0.32865 | -0.05956 [-0.10647, -0.00068] |

The cross-encoder alone scored 0.61461/full and 0.49512/masked. Training-selected
fusion did not generalize to this validation subset and was not enabled by default.
All intervals are exploratory FIR-level paired bootstrap intervals, 10,000 draws,
seed 20261116, without a confirmatory multiple-testing claim.

Truncation affected 323/455 pairs. The heuristic reasoning window may select quoted
law or generic evidence discussion instead of the decisive holding. The model was
not legally fine-tuned. Neither limitation is proven to explain the failure.
Full-condition subgroup means improve for cruelty/dowry and theft, but decline for
cheating, cheque dishonour and murder. There are only 1–4 validation FIRs per group,
so these are error leads rather than reliable subgroup findings. Per-FIR and
per-category outputs are in reasoning_experiment/validation_per_fir.csv and
validation_per_category.csv. Scores and the complete training weight comparison
are in reasoning_experiment/results.json.

## Outcome and remaining evidence

The >=0.800 objective was NOT reached. The corpus4210 all-30 baseline remains
0.64838/full and 0.59920/masked. Legacy remains the default. The prior candidate
recall improvements remain separate from these unsuccessful ranking experiments.

Twenty-five regression tests pass. Saved-model inference passed for a validation
query in each condition; all candidate/rank/feature parity checks passed across
60 FIR-condition runs. Both original lawyer workbook hashes remain unchanged.
The downloaded model occupies approximately 2.1 GB under research_runs/models.

The next defensible development work is preserving the full Kannada facts, testing
paragraph selection against actual judicial reasoning, and legal-domain training
on more diverse FIRs. New independent FIRs and blind relevance grades are still
required to demonstrate the requested target. The existing ten-FIR validation
results have now been inspected and must not be relabelled as an untouched test.
The 43-pair grading packet from the Hybrid V2 run remains available separately;
grading it would measure that experiment, not create a fresh independent FIR test.
