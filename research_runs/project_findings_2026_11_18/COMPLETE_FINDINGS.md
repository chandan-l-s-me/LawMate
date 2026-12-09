> Subsequent work: see [conference preparation report](../conference_readiness/REPORT.md). The runtime is now restored, new pairwise results are available, facts-preserving drafting is implemented, and the user has confirmed independent lawyer grading. The findings below preserve the earlier audit snapshot.

# LawMate: comprehensive project findings
Date: 18 November 2026

## Reading this report

This report combines direct source inspection, saved experiment artifacts, earlier audit reports, and checks rerun on this date. It does not represent a fresh retraining of every historical experiment. The current paper's sole authorized grading source is /Users/chandanls/Documents/Lawyergrading.xlsx, GRADE column. All two-assessor and Rating-column results below are historical context only.

Evidence levels:
- Current verification: source inspected or checks executed for this report.
- Recorded experiment: result and method documented in preserved experiment artifacts.
- Source comment: developer explanation in code; not independently measured here.
- Unresolved: missing data, conflicting provenance, or untested capability.

No independent blind nDCG@5 >= 0.800 result has been established. No drafting legal-accuracy score has been established in this audit.

## 1. Overall assessment

LawMate is a substantial integrated prototype for Kannada FIR processing, English judgment retrieval, and English legal-document drafting. The strongest measured result is a retrospective improvement in retrieval ranking. The most important outstanding gap is evaluation of the complete workflow, especially translation, draft factual fidelity, legal correctness, and practical lawyer editing effort.

The project contains two connected but distinct outputs: ranked judgments and a generated draft. The retrieved judgments are appended as an authorities list; their reasoning is not supplied to the drafting model. Therefore the existing implementation should not be described as a generator whose legal arguments are grounded in retrieved judicial reasoning.

This corrects any earlier broad suggestion that better judgment retrieval has already been shown to improve the generated draft's reasoning. That causal connection has not been implemented or measured. Section inference does influence drafting when declared sections are absent.

## 2. Workspace and artifacts

| Location | Role | Evidence / impact |
|---|---|---|
| integrated/backend | FastAPI service, retrieval, drafting integration, exports | Main application implementation |
| integrated/frontend | React/Vite user interface | Retrieval, judgment reading, drafting and report UI code exists; not browser-tested in this report |
| fir_retrieval/fir_retrieval/model | FIR FAISS index and training metadata | Earlier full load reported 1,725 indexed FIRs |
| integrated/artifacts | Judgment corpus, metadata, embedding matrix and FAISS index | Earlier full load reported 4,210 judgments |
| YEARWISE-FIR | Source FIR collection | Not a newly audited independent test set |
| Synthetic FIR | Synthetic query material | Current evaluation queries are synthetic |
| case_retrieval | Separate case preparation/retrieval work | Historical supporting module |
| drafting | Five dataset preparation/training/evaluation notebooks | Code exists; processed datasets and numerical notebook outputs absent from this folder |
| Model | Quantized drafting model and Ollama Modelfile | GGUF file present: 4,920,739,008 bytes |
| integrated/evaluation | Dataset packets, scoring, experiments, audit tools | Several protocols coexist; source choice must be explicit |
| integrated/tests | Retrieval/evaluation regression tests | Current pass/block status below |
| research_runs | Saved models, predictions, reports, provenance | Primary experiment audit trail |
| paper/lawmate_ieee.tex | Existing paper draft | Contains historical claims and does not match the latest single-workbook study |

There is no Git repository in this workspace. Historical source backups were recorded instead. The named Hybrid V2 upgrade ZIP was not available during the earlier audit. The user-supplied LawMate_Reranker_Fixed.zip contained a supervised prototype, not that backend upgrade. Changes were reconstructed from documentation; an exact patch-to-source merge was not verified.

The previous audit says it read the complete handoff at ../LAWMATE_VSCODE_COMPLETE_HANDOFF.md. That file is not presently available at that path or within this workspace, so this report does not claim to have reread it. Handoff-only numerical claims remain historical unless reproduced in the retained artifacts.

## 3. Implemented end-to-end workflow

1. Accept Kannada FIR text or extract content from an uploaded PDF.
2. Extract visible Act/section information and normalize the narrative.
3. Embed the query with intfloat/multilingual-e5-large and retrieve similar FIRs.
4. Weight sections by their frequency among retrieved neighbours, with declared-section handling.
5. Retrieve and rank English judgments using semantic and section evidence.
6. Translate FIR facts into English, unless corrected English facts are supplied.
7. Select drafting sections and preserve their declared/inferred/user-corrected provenance.
8. Generate either a criminal complaint or anticipatory bail application through the local Ollama legal-drafter model.
9. Render retrieved authorities deterministically after generation.
10. Allow document/report export, including DOCX formatting independent of another model call.

The backend code default is five FIR neighbours, ten cases and alpha 0.5. The corpus4210 retrieval experiments used five neighbours, evaluation at five cases and alpha 0.6. Do not equate UI defaults with the experimental configuration.

The run method defaults to legacy unless the environment selects another retrieval mode. Learned single-workbook models are research fold artifacts, not automatically active in the production drafting route. The draft request does not expose a learned-reranker selection; it calls the pipeline's run method.

## 4. Original retrieval mechanics and limitations

Legacy retrieval first obtains up to 200 semantic candidates from the judgment index. Within that candidate set it computes weighted section coverage, min-max normalizes semantic and section scores, then combines them with alpha. A judgment excluded from the semantic candidate pool cannot be recovered by the legacy section-ranking term.

The FIR section weight is the fraction of retrieved neighbours citing that section. This provides an interpretable bridge between Kannada FIRs and English judgments, but it is not a calibrated probability that a charge is legally correct.

Narrative handling has multiple distinct limits:
- summarise_facts normalizes whitespace and clips at about 1,200 characters; it is not an abstractive summarizer.
- FIR-neighbour and judgment query embedding code passes the first 2,000 characters.
- The encoder also has its own token limit.
Consequently, do not describe the displayed clipped facts as the exact input of every retrieval stage.

Earlier index verification reported normalized vectors, equality of the saved judgment matrix and reconstructed FAISS vectors, and matching index/metadata counts. A native inference crash was reportedly resolved by single-threaded numerical libraries and disabling tokenizer parallelism. These are recorded historical execution findings, not a new full index load in this report.

## 5. Hybrid V2 engineering findings

Implemented changes recorded in the audit:
- Independent semantic top-200 and statutory top-200 candidate pools, union and deduplication.
- Full-corpus cosine calculation and deterministic tie handling.
- Act-aware provision identities, so equal section numbers from different Acts need not match.
- Paired Act-section metadata plus explicit citations from text.
- No Cartesian product of unpaired Act and section lists.
- Reduced influence of inferred IPC sections for special-Act-only queries.
- Explicit empty structured section fields preserved rather than silently re-extracted.
- API retrieval mode, legacy compatibility, and index consistency checks.
- Candidate provenance and strict evaluation rules for missing grades.

A text-only citation approach failed because judgment text often contained redacted placeholders. Existing paired metadata retained useful citation associations. Using that metadata recovered evidence, although metadata correctness itself still needs legal review.

BNS conversion remains a partial legacy mapping. Numeric subsection normalization can collapse distinctions before conversion. Source comments and historical review flag broad mappings such as bare section 3 and 331 as requiring scrutiny. This report does not certify statutory equivalence. A legally reviewed, subsection-preserving mapping and an explicit unmapped state remain outstanding.

Legal-issue matching is still approximate. Statute overlap, embedding similarity and reasoning cue words do not establish equivalence of issues, holdings, facts, or procedural posture.

## 6. Hybrid V2 measured impact — historical labels only

The corpus4210 two-assessor audit compared candidate coverage of previously graded relevant judgments:

| Condition | Legacy candidate recall | Hybrid V2 candidate recall | Mean Hybrid candidate count |
|---|---:|---:|---:|
| Full | 0.63039 | 0.90695 | 373.2 |
| Masked | 0.63039 | 0.90175 | 371.6 |

Legacy used 200 candidates. The candidate-coverage gains were +0.27655 and +0.27136, with paired bootstrap intervals excluding zero in that historical analysis. This establishes improved recovery of known relevant candidates under that old grading protocol, not superior final ranking or exhaustive corpus recall.

Hybrid known-relevant Recall@5 was 0.31480/full and 0.31764/masked, below legacy. There were 56 full and 58 masked ungraded top-five slots. Thus complete Hybrid V2 nDCG@5 was not measurable from the Part 1 grades.

The historical grading-gap audit identified 79 unique pairs absent from Part 1, 36 available in Part 2, leaving 43 needing new grades. Under the current user's single-workbook-only policy, Part 2 grades are excluded: the 43 count must not be reused as the current single-workbook grading requirement. A fresh pair-set reconciliation is required before scoring expanded Hybrid output.

Impact: candidate recall improved substantially, but ordering and missing labels remained bottlenecks. Legacy was not replaced by Hybrid V2 on the strength of candidate recall alone.

## 7. Current authoritative evaluation data

The source is Lawyergrading.xlsx, sheet Part A - judgments, column GRADE. It contains 455 valid 0–3 scores across 30 synthetic FIRs. The pair identities match the original corpus4210 Part 1 key.

Grade counts: 0 = 68; 1 = 129; 2 = 166; 3 = 92. There are 258 relevant graded pairs under GRADE >= 2.

Rating is a separate column with only 155 completed scores across F01–F10; the remaining 300 are blank. It is excluded entirely from the current study, as are other grading workbooks. No blanks are filled from a different column.

The source workbook hash is:
f8faffb7e0ea3183a513a731f9db897f5f7f15c3fa44a8625e0bd7441d562733

Query composition:
- Murder / attempt: 12 FIRs.
- Cheating / breach of trust: 6.
- Cheque dishonour: 5.
- Cruelty / dowry: 4.
- Theft / house-breaking / robbery: 3.
There are 24 marked CORRECT-section FIRs and six marked WRONG-section FIRs. Categories and section-status labels are reporting metadata, not ranking inputs.

Important provenance conflict: the existing paper describes earlier grading as LLM-generated and subsequently reviewed by legal experts. The user identifies the current workbook as the sheet supplied by the lawyer. The GRADE values match a historical grade set, but matching scores does not establish authorship. It is currently safe to say “grades in the lawyer-provided workbook”; it is not established whether these were independently authored by the lawyer, reviewed from model suggestions, or prepared another way. Resolve this before writing the paper's annotation methodology. Do not silently choose whichever provenance sounds stronger.

## 8. Current single-source experimental design

Every new fitted model uses only GRADE from that workbook. Previously trained two-assessor models are not reused.

Candidate eligibility is fixed to the original condition-specific retrieved union:
- 359 full-condition FIR/judgment pairs.
- 326 masked-condition pairs.
The 455-pair union supplies the common per-FIR ideal ranking and pooled relevant denominator. Candidates visible only in the other condition do not enter ranking.

Five outer FIR-group folds evaluate held-out FIRs; four inner FIR-group folds select configurations within each outer training set. Models use equal aggregate training weight per FIR. The model search compares:
- Logistic regression C=0.1 and C=1.
- Extra Trees classifier.
- Random forest classifier.
- Gradient boosting classifier.
- Extra Trees grade regressor.
- Gradient boosting grade regressor.
- Ridge grade regressor.
Each is evaluated with 20 retrieval/statute features or 22 features including frozen cross-encoder scores and query-local cross rank, and with one or two training copies. That is 32 configurations per inner search.

The 20 base features encode source ranks/presence, number of source votes, semantic similarity, declared and weighted statute coverage, citation count, Act indicators, and corpus-source indicators. Raw FIR IDs, categories, hidden sections and grades are not feature inputs. Document IDs provide deterministic tie-breaking and source-prefix indicators; it would be inaccurate to claim the pipeline never uses document IDs at all.

Four independent selection policies optimize Precision@3, nDCG@3, Precision@5 or nDCG@5 on inner folds. All are scored at both cutoffs. Forty final outer-fold models are saved, and 240 FIR/condition/policy prediction sets were reproduced.

Outer predictions are persisted before that fold's grades are used for scoring. The workbook reader necessarily opens a file containing all rows, then filters to the selected FIRs; the guarantee is exclusion of outer grades from fitting/selection, not physical isolation of the test workbook. Moreover, an FIR held out in one outer fold can be training data in another fold, as expected in cross-validation.

Repeated historical inspection and feature design prevent these folds from being a genuinely independent blind test. Fresh fitting and grouped cross-validation reduce fitting leakage but do not erase development exposure.

## 9. Metric definitions and interpretation

Precision@k = number of retrieved judgments with GRADE >= 2 in the first k slots / k. The denominator stays k for short lists.

DCG@k sums (2^grade - 1) / log2(rank + 1).
nDCG@k divides that DCG by the best possible ordering of the same FIR's complete graded pool.
Pooled Recall@k divides the number of relevant returned judgments by all relevant judgments in that graded pool.
Candidate recall uses the same judged relevant denominator but checks the entire eligible candidate set.

Metrics are macro-averaged across FIRs. @5 is the historical cutoff; @3 is supplementary. Raw DCG is not a probability or percentage. Precision, nDCG and recall measure different properties and cannot be substituted for one another.

Changing the label source, relevance rule, candidate eligibility, or ideal pool changes the study. Historical and current numbers must not be mixed into one improvement table.

## 10. Main current findings and impact

The full-input nDCG@5-selected policy obtains:
- nDCG@5 0.741778 versus legacy 0.634634: +0.107144, approximately +16.88% relative.
- Precision@5 0.766667 versus 0.660000: 115 relevant slots versus 99 out of 150.
- DCG@5 11.546608 versus 9.680808.
- Pooled Recall@5 0.501665 versus 0.436989.

The separate Precision@3-selected policy obtains:
- Precision@3 0.788889 versus 0.711111: 71 relevant slots versus 64 out of 90.
- nDCG@3 0.708935 versus 0.610652.
This is a different selection policy; do not present both headline metrics as one model's result.

The highest observed full Precision@5 is 0.773333 under the nDCG@3-selected policy, not the policy explicitly optimized for Precision@5. This illustrates sampling variability and why reporting all policies matters.

The largest observed masked nDCG@5 is 0.668162 under the nDCG@3-selected policy; masked legacy is 0.591061. Highlighting this policy after viewing the outer results is exploratory. The nDCG@5-selected masked policy itself scores 0.647644.

FIR bootstrap intervals:
- Full nDCG@5-selected: 0.7418, 95% CI [0.6726, 0.8045].
- Paired nDCG@5 improvement: +0.1071, CI [0.0106, 0.1987].
- Full Precision@3-selected: 0.7889, CI [0.6778, 0.8889].
- Paired Precision@3 improvement: +0.0778, CI [-0.0333, 0.1889].
- Highlighted masked nDCG@5: 0.6682, CI [0.5843, 0.7501]; improvement CI includes zero.

These are exploratory 10,000-resample FIR-bootstrap intervals, not a correction for all historical searching or outer-fold dependence. An upper confidence limit above 0.800 does not demonstrate performance of at least 0.800.

Current strict-union candidate recall is 0.8599/full and 0.6908/masked. These are different candidate pools and labels from the historical Hybrid V2 comparison. Lower masked candidate coverage leaves more relevant judgments inaccessible to any reranker over this pool.

The full nDCG@5-selected policy's category nDCG values range from 0.6559 for cheating to 0.8050 for theft. The theft category has only three FIRs; that subgroup score is not overall independent achievement of the target. Lowest scoring FIRs are F22 (0.131), F25 (0.504), F07 (0.518), F18 (0.534), and F13 (0.551). They are error-review priorities, not enough evidence to assign a particular legal cause without examining each ranked pair.

## 11. Cross-encoder and paragraph experiments

The multilingual BAAI/bge-reranker-v2-m3 model was downloaded and pinned to revision 953dc6f6f85a1b2dbfca4c34a2796e7dde08d41e. Its local files occupy approximately 2.1 GB. Local inference was recorded; FIR text was not sent to a remote inference API.

The recorded reasoning experiment selected three passage types: a facts excerpt, a window rich in reasoning cue words, and the last 180 words. The maximum passage logit became the judgment score. Query and passage budgets were 256 and 224 tokens. Truncation affected 323/455 pairs. The 455 cached scores were produced in 489.2 seconds; this is a batch experiment runtime, not end-to-end user latency.

On the historical ten-FIR validation subset:
- Full legacy nDCG@5 0.64402; selected cross fusion 0.61461.
- Masked legacy 0.59668; selected fusion 0.53712.
The cross-encoder did not reliably improve that experiment and was not promoted.

This does not contradict the current learned models using cross scores as one feature among others. All five outer full nDCG@5 selections included cross features, but other configurations changed too; this is not a controlled causal ablation proving cross features alone cause the gain.

An additional paragraph_reranker module uses E5 passage selection followed by cross scoring. Mechanical tests are distinct from evidence of retrieval effectiveness. Neither system is verified to identify the decisive holding or match procedural posture.

## 12. Historical experiments and why their numbers differ

These results are preserved for project history, not authorized current paper evidence:

| Experiment | Setting | Full result | Masked result | Interpretation |
|---|---|---|---|---|
| Original corpus4210 | Two grade sets, original union | nDCG@5 0.64838 | 0.59920 | Historical baseline |
| Earlier learned ranker | Fixed 20/10 split, validation only | 0.62955 vs legacy 0.64402 | 0.60943 vs 0.59668 | No reliable improvement |
| Cross fusion | Same validation subset | 0.61461 | 0.53712 | Negative result |
| Precision classifier | Nested retrospective CV | P@5 0.78667; nDCG 0.70304 | P@5 0.73333; nDCG 0.64742 | Modest exploratory gain |
| Exact 2x copies | Same old grading protocol | P@5 0.80000; nDCG 0.71490 | P@5 0.72667; nDCG 0.64512 | Not 0.800 nDCG |
| Exact 5x copies | Same old protocol | P@5 0.80000; nDCG 0.69622 | P@5 0.74000; nDCG 0.64746 | No independent data added |
| Exact 10x copies | Same old protocol | P@5 0.80000; nDCG 0.70091 | P@5 0.74667; nDCG 0.64998 | Same precision, different rankings |
| Whole-FIR bagging | Eight bootstrap models | P@5 0.77333; nDCG 0.69815 | P@5 0.74000; nDCG 0.64182 | No consistent win |
| Inner-selected augmentation | Old nested experiment | P@5 0.78667; nDCG 0.70455 | P@5 0.73333; nDCG 0.64852 | Did not reproduce fixed-recipe P gain |

The exact historical 0.800 was independently recomputed as 120 relevant slots / 150. The old relevance rule was either of two graders >= 2. For the same predictions, both graders >=2 produced 0.6067 and mean grade >=2 produced 0.6467. These are different definitions, not evidence that original grades were changed. None is the current GRADE-only result.

Exact training duplication may change regularization strength, minimum leaf-size effects or stochastic sampling. It adds no new facts. The experiment did not isolate which numerical mechanism caused the small change. Duplicates were created after FIR splitting; the index and evaluation judgments were not duplicated.

The expanded historical study added 103 Part 2 graded pairs, increasing the ideal pool to 558 and eligible full candidates to 471. It still had only 30 FIRs. Expanded-trained classifier P@5 was 0.7667; learned/legacy fusion was 0.7867. The old 2x model rescored on the expanded ideal had nDCG@5 0.6803. This drop is due to the changed ideal pool, not changed retrieved grades.

An older real_two_way round reported primary nDCG@3 0.71582 and supplementary @5 0.81678 for LawMate with sections withheld. It uses a different historical query/evaluation setup and is not a current independent 0.800 result. The earlier handoff's roughly 0.687/0.648 and stricter 0.695/0.605 prototype figures should likewise remain exploratory; they were not newly reproduced for this report.

## 13. Drafting: what is verified in code

Two supported document types: criminal complaint and anticipatory bail application. Ollama serves legal-drafter locally. The prompt contains station, district, date, IPC-labelled sections, age/sex metadata and English facts. User corrections override extraction; supplied English facts can bypass translation.

Declared sections take priority. Otherwise inferred sections meeting the default 0.4 neighbour-support floor enter drafting. Provenance and excluded sections are returned to the UI. This is an engineering transparency feature, not proof of charge correctness.

A language guard rejects text that still looks substantially Kannada before English drafting. It does not detect mistranslation, entity swaps or factual omission.

Authorities are built from retrieved records, rather than model-generated citations. This reduces invented references in that appended block. It does not establish that the authorities support the draft, that metadata is accurate, or that the generated body cannot invent facts or legal assertions.

DOCX headings, cause-title structure, verification and affidavit scaffolding are rendered deterministically. Blank user details can remain placeholders. Re-exporting a correction does not require regenerating the draft.

The drafting model uses raw prompts to preserve the training chat format. Temperature is zero, context windows are 4096, translation generation is capped at 600 tokens, drafting at 500, and repeat penalty is 1.15. Exact repeated paragraphs are removed and the removal count is reported.

## 14. Drafting training and evaluation findings

Direct notebook inspection shows:
- Synthetic draft generation uses meta-llama/Llama-3.2-3B-Instruct.
- Draft targets are generated with a 500-token cap.
- A quality filter compares drafts and facts using BERTScore and semantic similarity; a BERTScore threshold of 0.50 appears in code.
- The current split notebook defaults to synthetic_filtered.json. Its note says the original preparation mistakenly used the unfiltered dataset.
- Train/validation/test proportions are 70/15/15, stratified by document type.
- The split function does not group by fir_id. Drafts from one FIR can cross partitions if multiple types/variants exist. This is a code-level leakage risk; without the processed split files we cannot quantify whether it actually happened.
- Fine-tuning notebook specifies Meta-Llama-3.1-8B-Instruct-4bit with LoRA rank 16, alpha 32, dropout 0.05, 16 adapted layers, two epochs, learning rate 2e-4, and maximum sequence length 2048.
- Evaluation notebook specifies a 900-token generation budget and ROUGE-1/2/L plus BERTScore against reference drafts.

No numerical drafting evaluation outputs or processed split datasets were present in the inspected drafting folder. Model-file presence does not prove that every current notebook setting generated the installed GGUF; a model lineage manifest is missing.

The serving code comments report 51.7% truncated training targets and historical repetition/latency problems. Those percentages and timings were not recomputed from raw training data here and must be labelled source-comment claims. The 500-token serving cap is a mitigation, not proof that drafts finish properly.

Translation trims Kannada input to 1,200 characters. Draft context further clips English facts around 1,800 characters. These safeguards improve bounded runtime but can omit material events late in the FIR. A valid-looking English output can still be wrong.

The notebook's 900-token evaluation differs from the 500-token serving cap. Any future drafting metrics must identify which configuration was scored. Similarity to synthetic references does not by itself measure lawyer usefulness, legal validity, citation support or hallucination rate.

Current drafting evidence is therefore implementation and integration evidence, not established legal-quality performance.

## 15. Current verification and execution limits

For this report:
- The standalone drafting checks passed, covering prompt format, metadata normalization, section provenance, overrides, language checks, clipping and rendered authorities.
- General unittest discovery ran 33 entries: 32 passed and one module failed to import because FAISS is missing. That failure prevents execution of the Hybrid retrieval module's tests; it is not a demonstrated ranking assertion failure.
- The three single-workbook contract tests passed in the preceding continuation.
- All 240 current saved held-out prediction sets were reproduced from 40 saved models within 1e-12 in the preceding continuation.
- Source workbook SHA256 was verified unchanged.
- No fresh OCR upload, browser interaction, live drafting generation or full-index retrieval was run for this report.

Earlier audits recorded successful full-index loading, JSON API smoke checks, and broader retrieval tests under a different Python environment. That environment is no longer present. The current workspace .venv-eval supports tabular/sklearn evaluation but lacks heavy live retrieval dependencies such as FAISS, torch and sentence-transformers.

Do not sum historical test counts into a claim that all tests currently pass. The current logs are saved beside this report.

## 16. Existing manuscript discrepancies

paper/lawmate_ieee.tex must be reconciled before submission:
1. It describes two LLM assessors and legal review; the current requested paper uses one workbook's GRADE column. Annotation provenance remains unresolved.
2. It mixes historical 455-pair Part 1 and 558-pair expanded analysis descriptions. Each table needs its own precise pool and denominator.
3. Its “needs no training” statement applies to the original fusion method, not the new supervised ranker.
4. Its broad first/only-system novelty claims have not been independently verified in this report.
5. Historical significance tests and agreement statistics cannot be carried into the current single-assessor experiment.
6. Its drafting section acknowledges lack of evaluation; do not add claims of validated drafting quality.
7. Its old baselines, subgroup results and cutoffs must not be silently relabelled as current results.

The paper was inspected but not rewritten here. No publication or indexing eligibility was checked in this project audit.

## 17. Practical impact and unresolved risks

Positive demonstrated impact:
- More known relevant candidates can be recovered with independent statutory pooling.
- Fresh supervised fitting with the chosen GRADE labels improves observed full-input ranking.
- The system preserves visible section provenance and permits user corrections.
- Deterministic authorities/export reduce dependence on generation for document structure and reference listing.
- Saved predictions, strict scoring, grouped splits and source hashes make experiment arithmetic auditable.

Unmeasured impact:
- Time saved for a lawyer.
- Translation accuracy or entity preservation.
- Draft factual fidelity, completeness and legal correctness.
- Whether better retrieval improves generated legal reasoning.
- Generalization to independently collected real FIRs.
- Robustness to OCR errors, unseen offence categories, near-duplicate incidents and changing corpus content.

Priority work:
1. Resolve and document grade authorship/review provenance.
2. Repair drafting splits to group by original FIR/incident before preparing any variants.
3. Recover training datasets and model lineage; audit truncated targets and regenerate complete targets if needed.
4. Restore a reproducible live environment and exercise PDF-to-retrieval-to-draft-to-export.
5. Review BNS mappings, special-Act handling and wrong-charge behavior with a qualified legal reviewer.
6. Preserve full facts with a documented long-input strategy.
7. Freeze a selected ranking policy and obtain a genuinely new blind FIR evaluation.
8. Evaluate drafting separately with lawyer ratings for factual correctness, unsupported claims, legal suitability, completeness and editing effort.
9. If claiming judgment-grounded drafting, implement and evaluate explicit evidence-to-claim grounding rather than appending an authority list.
10. Rewrite paper tables and claims around one declared protocol.

## 18. How to reproduce and locate evidence

Current sole-source scoring: integrated/evaluation/single_workbook_evaluation.py.
Training/search: integrated/evaluation/train_single_workbook.py.
Saved prediction verification/report: integrated/evaluation/report_single_workbook.py.
Contract tests: integrated/evaluation/test_single_workbook.py.
Label-free inference model: integrated/backend/single_source_ranker.py.

Commands:
    .venv-eval/bin/python integrated/evaluation/report_single_workbook.py
    .venv-eval/bin/python -m unittest discover -s integrated/evaluation -p test_single_workbook.py -v
    .venv-eval/bin/python integrated/backend/test_drafting.py

Training refuses to overwrite its existing output directory. Its output path must be changed to a fresh directory for another full run.

Current results and fold artifacts: research_runs/single_workbook_grade_training.
Current source policy: research_runs/PAPER_RESULTS_SOURCE.md.
Historical engineering: research_runs/LAWMATE_AUDIT_REPORT.md.
Historical Hybrid metrics: research_runs/CORPUS4210_CURRENT_REPORT.md.
Earlier learned/cross experiments: research_runs/RANKING_DEVELOPMENT_REPORT.md.
Old precision and duplication: research_runs/precision_development and duplication_development.
Expanded-pool history: research_runs/EXPANDED_POOL_AND_PRECISION_AUDIT.md.

Private ranking keys, predictions, training replicas and source FIR material are audit artifacts, not blinded grader packets. This report does not expose FIR narratives or publish any files externally.

## Appendix A. Complete current numerical report

The following is the preserved single-workbook report, including every baseline, policy, cutoff, category summary and uncertainty statement.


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


## Appendix B. Current category and section-status tables


### full, nDCG@5-selected policy, grouped by offence_type

| Group | FIRs | P@5 | nDCG@5 | Pooled Recall@5 |
|---|---:|---:|---:|---:|
| Cheating / breach of trust | 6 | 0.7333 | 0.6559 | 0.3745 |
| Cheque dishonour (NI Act s.138) | 5 | 0.8000 | 0.7177 | 0.6043 |
| Cruelty / dowry | 4 | 0.9000 | 0.7953 | 0.4306 |
| Murder / attempt to murder | 12 | 0.7500 | 0.7611 | 0.5362 |
| Theft / house-breaking / robbery | 3 | 0.6667 | 0.8050 | 0.5417 |

### full, nDCG@5-selected policy, grouped by section_status

| Group | FIRs | P@5 | nDCG@5 | Pooled Recall@5 |
|---|---:|---:|---:|---:|
| CORRECT | 24 | 0.8417 | 0.7688 | 0.4979 |
| WRONG | 6 | 0.4667 | 0.6336 | 0.5167 |

### masked, nDCG@5-selected policy, grouped by offence_type

| Group | FIRs | P@5 | nDCG@5 | Pooled Recall@5 |
|---|---:|---:|---:|---:|
| Cheating / breach of trust | 6 | 0.7000 | 0.6472 | 0.3867 |
| Cheque dishonour (NI Act s.138) | 5 | 0.6400 | 0.6749 | 0.4786 |
| Cruelty / dowry | 4 | 0.8500 | 0.6439 | 0.3993 |
| Murder / attempt to murder | 12 | 0.6000 | 0.6373 | 0.4110 |
| Theft / house-breaking / robbery | 3 | 0.5333 | 0.6495 | 0.5417 |

### masked, nDCG@5-selected policy, grouped by section_status

| Group | FIRs | P@5 | nDCG@5 | Pooled Recall@5 |
|---|---:|---:|---:|---:|
| CORRECT | 24 | 0.6917 | 0.6531 | 0.3882 |
| WRONG | 6 | 0.5000 | 0.6258 | 0.5917 |


## Appendix C. Selected configurations

Each row gives how often a configuration was selected across the five outer folds. Selection is based on inner-fold metrics.

| Condition | Policy | Model | Cross features | Copies | Folds |
|---|---|---|---|---:|---:|
| full | ndcg_at3 | grade_extra_trees | True | 2 | 1 |
| full | ndcg_at3 | grade_ridge | True | 1 | 1 |
| full | ndcg_at3 | gradient_boosting | True | 1 | 1 |
| full | ndcg_at3 | logistic_1 | True | 2 | 2 |
| full | ndcg_at5 | grade_gradient_boosting | True | 1 | 2 |
| full | ndcg_at5 | grade_ridge | True | 1 | 1 |
| full | ndcg_at5 | gradient_boosting | True | 2 | 1 |
| full | ndcg_at5 | logistic_1 | True | 2 | 1 |
| full | precision_at3 | grade_gradient_boosting | False | 2 | 1 |
| full | precision_at3 | grade_gradient_boosting | True | 1 | 1 |
| full | precision_at3 | grade_gradient_boosting | True | 2 | 1 |
| full | precision_at3 | gradient_boosting | True | 1 | 1 |
| full | precision_at3 | gradient_boosting | True | 2 | 1 |
| full | precision_at5 | extra_trees | False | 2 | 1 |
| full | precision_at5 | grade_gradient_boosting | False | 2 | 2 |
| full | precision_at5 | grade_gradient_boosting | True | 1 | 2 |
| masked | ndcg_at3 | extra_trees | False | 2 | 1 |
| masked | ndcg_at3 | grade_ridge | True | 1 | 1 |
| masked | ndcg_at3 | grade_ridge | True | 2 | 1 |
| masked | ndcg_at3 | gradient_boosting | False | 1 | 1 |
| masked | ndcg_at3 | logistic_0.1 | False | 1 | 1 |
| masked | ndcg_at5 | extra_trees | False | 2 | 1 |
| masked | ndcg_at5 | grade_ridge | False | 1 | 1 |
| masked | ndcg_at5 | gradient_boosting | False | 1 | 1 |
| masked | ndcg_at5 | logistic_0.1 | False | 1 | 1 |
| masked | ndcg_at5 | logistic_0.1 | True | 2 | 1 |
| masked | precision_at3 | extra_trees | False | 1 | 1 |
| masked | precision_at3 | grade_gradient_boosting | False | 1 | 1 |
| masked | precision_at3 | grade_gradient_boosting | False | 2 | 1 |
| masked | precision_at3 | gradient_boosting | False | 1 | 2 |
| masked | precision_at5 | grade_ridge | False | 1 | 1 |
| masked | precision_at5 | gradient_boosting | False | 1 | 1 |
| masked | precision_at5 | logistic_0.1 | False | 2 | 2 |
| masked | precision_at5 | random_forest | False | 2 | 1 |
