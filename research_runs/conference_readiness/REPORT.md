# Conference preparation: completed work and evidence

This report supersedes the earlier status that the runtime lacked FAISS and that no fresh retrieval had been rerun. It does not supersede negative historical results.

The current study uses only Lawyergrading.xlsx::GRADE, 455 scores across 30 synthetic FIRs. The user explicitly confirmed that the lawyer graded independently. That confirmation is recorded in annotation_provenance.json. No grade was changed.

## Retrieval experiment

Implemented a within-FIR pairwise logistic ranker. Training pairs are generated only among judgments of the same training FIR with unequal grades, in both orientations. Preference weights use the difference in exponential gains and are normalized per FIR with available preferences. Feature scaling is fitted on training rows. Models compare C=0.01/0.1/1 and original versus cross-extended features; no duplication is used in this experiment.

Five outer FIR-group folds and four inner folds select by nDCG@5, with precision as tie-breaker. Source eligibility, grades, metric formulas and ideal pools match the previous single-workbook experiment. The baseline and previous policy use the same outer FIR groups. Sixty saved FIR/condition predictions were replayed, then rescored independently from the workbook.

| Input | Method | P@3 | nDCG@3 | P@5 | nDCG@5 | Pooled Recall@5 |
|---|---|---:|---:|---:|---:|---:|
| full | Legacy | 0.7111 | 0.6107 | 0.6600 | 0.6346 | 0.4370 |
| full | Previous nDCG@5-selected policy | 0.7778 | 0.7003 | 0.7667 | 0.7418 | 0.5017 |
| full | Pairwise nDCG@5-selected policy | 0.7444 | 0.7135 | 0.7667 | 0.7568 | 0.4878 |
| masked | Legacy | 0.6444 | 0.5717 | 0.6267 | 0.5911 | 0.4156 |
| masked | Previous nDCG@5-selected policy | 0.6667 | 0.6243 | 0.6533 | 0.6476 | 0.4289 |
| masked | Pairwise nDCG@5-selected policy | 0.6778 | 0.6588 | 0.6667 | 0.6700 | 0.4248 |

Full nDCG@5 improves by 0.0150 over the previous policy; its paired 95% FIR-bootstrap interval is [-0.0299, 0.0599]. Masked improvement over that same policy is 0.0223, interval [-0.0158, 0.0741]. Thus the point estimates improved, but superiority to the previous policy is not established reliably. Full P@5 is unchanged and pooled recall declines. The prior best masked nDCG@5 across all policies was 0.6682; the new 0.6700 exceeds that by only about 0.0018.

New full nDCG@5: 0.7568, 95% interval [0.6788, 0.8225]. Masked: 0.6700, interval [0.5870, 0.7524]. The older Precision@3-selected policy still has the higher full Precision@3 of 0.7889; do not attribute that number to the pairwise model.

This is another exploratory development experiment on historically exposed FIRs. It is not independent blind confirmation, and no >=0.800 nDCG claim is warranted. The pairwise policy has not replaced the production retrieval default.

## Fresh retrieval verification

Restored FAISS, sentence-transformers, torch and API/export dependencies in .venv-eval and captured the installed versions in ../conference_requirements_lock.txt. Loaded the complete 1,725-FIR and 4,210-judgment indexes. Executed original legacy, current legacy and Hybrid V2 on all 30 FIRs in both conditions: 180 retrieval runs.

Fresh legacy results reproduce the GRADE-only baseline: full nDCG@5 0.6346 and masked 0.5911. Hybrid V2 still has 56/full and 58/masked ungraded top-five slots. Those unknown judgments were not assigned zero grades; no complete new Hybrid nDCG is claimed. Pairwise evaluation uses the existing strict source union and cached pretrained cross scores, not the expanded Hybrid pool.

The candidate oracle file is DIAGNOSTIC ONLY. Sorting eligible candidates by known grades gives full oracle nDCG@5 0.9779 and masked 0.8719. Those values show headroom and the limit imposed by missing candidates; they are not model results and must never be used as inference scores or research achievements.

## Drafting: live failure found, bounded alternative implemented

A real local Ollama smoke test translated the fixed synthetic theft example in about 17 seconds and drafted in about 26 seconds on this machine. These are one-example timings, not a performance benchmark.

The original draft invented locking, absence of forced entry and a known accused. A stronger facts-only instruction still invented a known accused, prior sightings, absence of witnesses and suspicion. Both outputs are preserved. The prompt experiment failed to establish factual reliability; a stopped generation is not proof of factual accuracy.

Added facts-preserving mode: the user supplies reviewed English facts, the body preserves them verbatim (including long inputs), and legal grounds/relief remain explicit advocate-completion fields. This is deterministic document preparation, not a validated generated legal argument. It preserves the supplied account; it cannot correct errors already in that account.

The UI now defaults to this facts-preserving approach and offers model-written drafting as experimental. The API default remains model for backward compatibility; callers can explicitly select draft_mode=facts_only. The UI allows reviewed English facts and reports observed input/output truncation. Model completion reason and output-token counts are returned, rather than silently discarding this evidence. Unsupported under-one-minute UI wording was removed.

A real-index end-to-end smoke test ran Kannada query retrieval -> reviewed-facts draft body -> authorities -> DOCX. It loaded both complete indexes, returned five judgments and verified that the supplied account appears exactly in the exported document. Recorded elapsed time was about 10.1 seconds including model/index loading. This path uses supplied English facts and no generative drafting; it must not be described as a measured PDF/OCR/translation/LLM end-to-end run.

Retrieved judgments are still appended as authorities rather than fed into model reasoning. No claim of judgment-grounded drafting or lawyer-rated drafting accuracy is made.

## Draft dataset integrity repair

Added drafting/grouped_split.py and wired the preparation notebook to it. Original FIR identity and exact normalized duplicate facts form connected groups; all variants stay in one partition. Metadata differences in formatted records do not conceal identical facts. Assignment is deterministic and approximately balances document types, while group integrity takes precedence.

The writer refuses to overwrite existing partitions and records hashes/counts. This repairs future preparation. It does not certify or retrain the existing GGUF model because its actual processed training records are unavailable. FIR IDs should be district-qualified; semantic near-duplicates and incident variants still need review.

## Verification

- 54 integrated regression tests passed, including Hybrid retrieval, preference learning, grouped splitting, generation metadata and exact fact preservation.
- Three single-workbook evaluation-contract tests passed.
- 38 standalone drafting prompt/context checks passed.
- Frontend production build passed.
- Real legacy/Hybrid retrieval completed for all 30 FIRs in both conditions.
- Pairwise saved scores and metrics were independently replayed; workbook hash unchanged.
- Local Ollama translation/drafting executed; the temporary server was stopped after testing.
- Full-index facts-preserving draft and DOCX export completed.

No browser interaction or new PDF OCR sample was exercised in this iteration. Mechanical tests are not a legal-quality evaluation.

## Source changes

- integrated/backend/pairwise_ranker.py: within-FIR preference learning.
- integrated/evaluation/train_pairwise_workbook.py: nested selection and saved fold artifacts.
- integrated/evaluation/conference_audit.py: replay, fresh retrieval scoring and oracle diagnostic.
- drafting/grouped_split.py and step2 notebook: grouped data preparation and provenance.
- integrated/backend/drafting_model.py: generation/translation completion metadata and experimental prompt revision.
- integrated/backend/drafting.py: shared versioned factual instructions.
- integrated/backend/facts_only_draft.py: exact facts with advocate-completion fields.
- integrated/backend/draft_api.py: explicit draft mode, reviewed-facts handling, warnings and provenance.
- integrated/frontend/src/DraftStage.jsx: reviewed-facts entry and drafting-mode choice.
- integrated/evaluation/conference_end_to_end.py: real-index/DOCX smoke test.

## What remains before a strong conference submission

The strongest remaining need is independent evidence: genuinely new FIRs and blind grades with a frozen ranking policy. Existing scores are human-authored per user confirmation, but these repeatedly studied FIRs are not independent test data. Additional human drafting evaluation is also required.

The paper should report all policies and unsuccessful experiments, distinguish deterministic document preparation from generative drafting, and avoid claiming all metrics improved. The target conference is still unspecified, so format, track fit, page limit and indexing status have not been verified.

Use paper/current_methods_results.tex as an updated methods/results insert. The older manuscript is retained as historical material and must not be submitted unchanged.
