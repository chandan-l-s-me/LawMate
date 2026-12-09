> Historical report: the current paper uses only Lawyergrading.xlsx, GRADE (455 scores). See [current paper source](PAPER_RESULTS_SOURCE.md) and [current results](single_workbook_grade_training/REPORT.md). Earlier grading sources and metrics below are not current paper results.

> Superseded selection: the user subsequently confirmed corpus4210 as the latest evaluation. See CORPUS4210_CURRENT_REPORT.md for current results. The real_two_way figures below are historical only.

# LawMate workspace audit — 16 November 2026

No newly independent nDCG@5 >= 0.800 result has been established. The final default remains legacy.

## Data and execution

The complete handoff was read at ../LAWMATE_VSCODE_COMPLETE_HANDOFF.md.
Backend: integrated/backend; FIR index: fir_retrieval/fir_retrieval/model;
judgment artifacts: integrated/artifacts; evaluation: integrated/evaluation;
source FIRs: YEARWISE-FIR and Synthetic FIR; separate case preparation: case_retrieval;
drafting model: Model; UI: integrated/frontend.

Loaded 1,725 FIR vectors and 4,210 judgment vectors. The saved matrix exactly equals
the FAISS reconstructed vectors, and all rows are normalized. Model weights for
intfloat/multilingual-e5-large are cached. The working Python is
/Users/chandanls/Downloads/Capstone/.venv/bin/python; default Homebrew Python lacks
the retrieval dependencies. Versions are in environment.json. Kannada Tesseract and
Poppler are installed. PDF OCR tools were checked; a complete PDF-upload run was not performed.

The requested HybridV2 ZIP was not available. The user-identified
LawMate_Last_Two_Files/LawMate_Reranker_Fixed.zip contains only the supervised
prototype, not the backend upgrade. Changes were reconstructed from the handoff,
not represented as an exact ZIP merge. Original backend files were copied to
source_backup; this workspace has no Git repository.

The first native inference process exited 139. Single-threaded OpenMP/OpenBLAS and
TOKENIZERS_PARALLELISM=false resolved it. run_local.sh records that workaround.
API health and both JSON retrieval modes passed. Nineteen new retrieval, scoring
integrity and paragraph-reranker tests passed. Existing drafting checks passed.
The handoff's eleven original test files were absent; these are newly written tests.

## User-selected evaluation and reproduced metrics

The final selected evaluation is integrated/evaluation/real_two_way, replacing
previous workbook suggestions. It contains 251 pairs, 30 real FIRs and two separate
grade columns in results/per_pair_grades.csv. Those columns were read unchanged;
source SHA256 is recorded in real_two_way_paired/results.json. Original completed
workbooks are not in this selected folder, so workbook-to-export reconciliation is
still outstanding. No grades were written back or changed.

The existing primary cutoff is THREE. Exact reproduction:

| Historical system | Primary nDCG@3 | Supplementary nDCG@5 | 95% bootstrap CI for @5 | Pooled Recall@5 |
|---|---:|---:|---|---:|
| Facts only B | 0.30249 | 0.35105 | 0.28389–0.42205 | 0.43365 |
| LawMate, sections withheld E | 0.71582 | 0.81678 | 0.74925–0.87175 | 0.78135 |

The supplementary @5 is not a changed primary metric and not evidence of newly
achieving the requested independent target. Paired @5 difference E minus B is
0.46573 (95% paired bootstrap interval 0.34441–0.56776). These are pooled historical
rankings, not reruns on today's expanded corpus. Gain is 2**mean(original grades)-1,
discount log2(rank+1), IDCG from the same graded union, and relevance is either
lawyer >=2, preserving this round's protocol. Bootstrap resamples FIRs, seed 20261116,
10,000 replicates. Categories are reporting metadata, never ranking inputs.

Per-category and per-FIR scores are in real_two_way_paired/historical_per_category.csv
and historical_per_fir.csv. LawMate supplementary @5 ranges from 0.65045 for
hurt/intimidation to 0.89772 for road accidents; groups contain only 3–5 FIRs.

## New retrieval experiments

All real FIR stated sections were withheld. Only narratives and neighbour-derived
sections reach ranking; labels are loaded after predictions are saved. Both new
methods use alpha 0.5. No supervised fitting or label-based parameter search occurred.

| Current method | Mean candidate count | Known-relevant candidate recall | Known-relevant recall@5 | @30 | @50 | Ungraded top-five slots |
|---|---:|---:|---:|---:|---:|---:|
| Legacy | 200 | 0.90012 | 0.26377 | 0.81421 | 0.87929 | 100/150 |
| Reconstructed Hybrid V2, paired citations | 366.13 | 1.00000 | 0.10671 | 0.46024 | 0.57603 | 130/150 |

These recall denominators contain ONLY historically graded relevant documents.
They are not exhaustive corpus relevance. New documents are unknown, not irrelevant.
The pool extension recovers all known relevant documents, but the current fusion
orders them poorly relative to legacy. New nDCG@5 and complete relevance Recall@5
are unavailable until new pairs are graded. Do not claim overall ranking improvement.
Candidate recall uncertainty is in freeze_and_validation.json. No same-ID neighbour
was found among the five neighbours; this is not a complete near-duplicate audit.

A first text-citation-only reconstruction performed badly because older judgment
texts redact citations as [SECTION]/[ACT]. Full corpus columns section_act_map and
acts_sections retain their associations. Using these columns corrected the missing
statute evidence. The failed run remains in real_two_way_audit for auditability;
real_two_way_paired is the final retrieval experiment.

Before the user corrected the evaluation location, a 30-synthetic-query exploratory
run compared original source, updated legacy and an earlier reconstruction at
alpha 0.6. Updated legacy preserved all original top-five lists in both conditions.
Those results in hybrid_audit_retry are superseded for the final Hybrid V2 implementation
and were not scored with the excluded synthetic grading workbooks.

## Source changes

- Independent semantic/statutory top-200 pools, union/deduplication, deterministic
  ties, Act-aware provisions and full-corpus cosine similarity.
- Use paired corpus citation metadata plus explicit text citations. Never create
  the Cartesian product of unpaired Acts and sections.
- Retain special-Act declaration provenance; down-weight inferred IPC evidence
  for special-Act-only queries. Narrative BNS references use the existing conversion.
- Explicit empty structured fields do not fall back to narrative section extraction.
- JSON and multipart API retrieval_mode; legacy default; compatible result fields.
- Matrix/index/count/duplicate-ID/normalization validation.
- Label-free comparison, persisted candidate pools, full-text blinded grading CSV,
  strict missing-grade rejection, fixed exponential nDCG and pooled recall scoring.
- Optional paragraph reranker, disabled by default: E5 selects passages across the
  full judgment, then a cross-encoder scores FIR facts against those passages.
  Unit-tested mechanics only; no cross-encoder effectiveness measured.

## Remaining limitations and next work

The multilingual candidate is BAAI/bge-reranker-v2-m3, per its official model card:
https://huggingface.co/BAAI/bge-reranker-v2-m3 . It is multilingual, not demonstrated
Kannada legal expertise. Its weights are missing locally (cached bge-reranker-base
is not a substitute for a validated Kannada model). No model was downloaded or
trained. Paragraph scores do not themselves establish procedural-posture or
holding equivalence. Validate on development FIRs and freeze the model revision.

BNS conversion remains a partial, legally unreviewed legacy table. Dropping numeric
subsections before conversion loses distinctions; broad 3→34 and 331→448 are
particularly unsafe. Official BNS text distinguishes section 329 criminal/house
trespass and section 331 house-trespass/house-breaking punishments:
https://www.indiacode.nic.in/bitstream/123456789/20062/1/a2023-45.pdf . No claim of
validated legal equivalence is made. A subsection-preserving, source-reviewed
mapping remains necessary. Upstream paired citation metadata can itself contain
wrong Act assignments and needs legal review. OCR quality, wrong-charge handling,
query-adaptive fusion and procedural issue matching remain open.

A 24/6 FIR-level development split is recorded. It does not erase historical
exposure; there is no independent test set. No supervised model was fitted this run.
See INDEPENDENT_EVALUATION_PROTOCOL.md for frozen-code/new-FIR testing. Original
lawyers' source workbooks and new independent labels are external evidence still needed.

## Reproduction

Use the existing Python environment and offline cached E5. In a fresh output folder:

```
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 \
LAWMATE_AUDIT_OUTPUT=research_runs/real_two_way_fresh \
/Users/chandanls/Downloads/Capstone/.venv/bin/python integrated/evaluation/audit_real_round.py

/Users/chandanls/Downloads/Capstone/.venv/bin/python -m unittest discover -s integrated/tests -v
```

The scripts refuse to overwrite an existing run directory. Ranking keys and candidate
files are private; only blind_grading.csv is intended for the graders. No files were
published or sent to lawyers. The selected original evaluation files remain unchanged.
