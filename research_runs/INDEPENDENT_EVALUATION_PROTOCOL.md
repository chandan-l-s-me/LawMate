> Historical report: the current paper uses only Lawyergrading.xlsx, GRADE (455 scores). See [current paper source](PAPER_RESULTS_SOURCE.md) and [current results](single_workbook_grade_training/REPORT.md). Earlier grading sources and metrics below are not current paper results.

> Current evaluation: corpus4210. New ranking experiments use the fixed 20/10 development split in ranker_development/split_and_plan.json. The older 24/6 real_two_way split below is historical. Neither supplies an independent test. See RANKING_DEVELOPMENT_REPORT.md for results.

# Independent evaluation gate

Neither the 30 synthetic FIRs nor the selected historical real_two_way FIRs are
fresh independent tests. Existing results informed this engineering session.
The 24/6 FIR-level development partition is recorded in development_split.json;
no supervised model was fitted. Do not deploy the supplied prototype as a held-out
result: its training data are historically exposed.

Before confirmatory evaluation:

1. Select new FIR incidents and deduplicate narrative/incident identity against
   development data AND the 1,725-neighbour index. Group related FIRs together.
   Record eligibility, source/date and category without showing ranking engineers labels.
2. Review BNS mappings and citation metadata using development examples. Select
   fusion/reranker settings on development/validation only. Preserve wrong-section cases.
3. Freeze code, model revision/weights, corpus, query inputs, mask policy, parameters
   and metric protocol with SHA256 hashes before receiving any test grades.
4. Fix primary nDCG@5: exponential gain of the arithmetic mean of two unchanged
   0–3 lawyer grades; log2 discount; ideal from a common graded union. Preserve
   the selected protocol's any-lawyer>=2 threshold for pooled recall. Report
   zero-relevant queries explicitly. Do not silently redefine recall or IDCG.
5. Pool methods blindly. Have lawyers grade every unique returned top-five pair;
   use deeper pooled adjudication for meaningful candidate Recall@30/50. Without
   exhaustive corpus judgments, call this pooled recall, never absolute recall.
6. Keep private rankings outside grader packets. FIR facts and full judgment text
   are included in generated blind_grading.csv, with empty independent grade fields.
7. Run scoring only after predictions are persisted. Reject missing/invalid grades,
   duplicate pairs and duplicate ranks. Report FIR-level paired bootstrap intervals,
   categories, missing-list coverage, self-neighbour overlap and negative results.
8. Test once. Subsequent improvements require another independent test collection.

The real_two_way historical primary metric remains nDCG@3. Its supplementary
nDCG@5 must never be substituted for that primary result or presented as a new
independently achieved 0.800 target.
