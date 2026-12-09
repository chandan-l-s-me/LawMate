# Evidence audit: what LawMate's own corpus4210 evaluation files can and cannot support

Scope: local-file audit only (no web sources used). All paths are under `/Users/chandanls/Downloads/Capstone_new`. Nothing was modified, regraded or rescored. Where a paper figure had no generating script in the repo (Holm over six comparisons, bootstrap CIs, wrong-section subgroup means), I checked it by read-only arithmetic on the existing `per_fir_scores.csv`; those checks are labelled "audit recomputation". Timestamps are local IST (+0530) unless marked Z.

Source key (short name -> file):
- PROTOCOL = `integrated/evaluation/corpus4210/PROTOCOL.md`
- P1 = `integrated/evaluation/corpus4210/part1_methods/results/RESULTS.md`
- P2 = `integrated/evaluation/corpus4210/part2_ratios/results/RESULTS.md`
- POSTHOC = `integrated/evaluation/corpus4210/posthoc_act_aware/RESULTS.md` (+ `per_fir.csv`, `pairs_to_grade.csv`)
- POSTHOC.py = `integrated/evaluation/posthoc_act_aware.py`
- PIPELINE = `integrated/backend/pipeline.py`
- PAPER = `paper/lawmate_ieee.tex` (last modified 17 Oct 2026 17:48, i.e. before the post-hoc work of 16 Nov)
- SHEET1-P1 / SHEET2-P1 = `.../part1_methods/Evaluated result sheet/LawMate_Grading_Sheet_Evaluated_1.xlsx` / `..._graded_2.xlsx`
- SHEET1-P2 / SHEET2-P2 = `.../part2_ratios/Evaluated Results/LawMate_Grading_Sheet_Evaluated _1.xlsx` / `..._graded_2.xlsx`
- BUILDER = `integrated/evaluation/build_corpus4210_round.py`; PACKET.py = `integrated/evaluation/build_lawyer_packet.py`; ANALYZE = `integrated/evaluation/analyze_graders.py`
- MEMORY = `/Users/chandanls/.claude/projects/-Users-chandanls-Downloads-Capstone-new/memory/corpus4210-grading-workflow.md` (the owner's own recorded statement, not an evaluation artefact)

## 1. What are the exact declared headline results, and which pre-declared primary comparisons came out significant?

### Takeaway
On the declared protocol, LawMate (D, alpha = 0.6) scores nDCG@5 0.648 / P@5 0.740 / MRR 0.878, significantly above facts-only (B) but not significantly above sections-only (A); the declared Part 2 question ("does the best weight differ from 0.6?") came out not significant. Whether "DH beats BH" is significant depends on which Holm family is used (0.069 in the results file, 0.015 in the paper), and the protocol specified neither.

### Cited Findings
- Protocol header: "Declared on 16 October 2026, before any grades for this round were returned"; 4,210 judgments (2,122 ILPCSR + 632 CJPE + 1,456 AILA 2019); 30 synthetic Kannada FIRs; Part 1 = 455 pairs, Part 2 = 103 new pairs; sweep scored over 343 pairs. — [PROTOCOL:3-9, 26, 57, 66-68][protocol]
- Declared scoring: K = 5; relevant "when any lawyer gives it 2 or 3" (stated as "more lenient than the majority rule of rounds 1 and 2"); nDCG gain = mean of grades; tests = two-sided Wilcoxon signed-rank on per-FIR nDCG@5 and Friedman across the sweep. — [PROTOCOL:78-83][protocol]
- Declared primary comparisons: D vs B, D vs A; DH vs AH, DH vs BH; A vs AH, D vs DH; and for Part 2 "the weight with the highest mean nDCG@5, and whether it differs significantly from 0.6". — [PROTOCOL:84-90][protocol]
- The protocol does not mention Holm correction, a comparison family, bootstrap confidence intervals, a power analysis, or K = 3. — [PROTOCOL:76-90][protocol]
- Part 1 consensus table (any-grader rule), nDCG@5 / nDCG@3 / P@5 / P@3 / MRR: A 0.535 / 0.495 / 0.673 / 0.644 / 0.700; B 0.490 / 0.473 / 0.520 / 0.533 / 0.748; D 0.648 / 0.622 / 0.740 / 0.756 / 0.878; AH 0.322 / 0.318 / 0.433 / 0.500 / 0.550; BH = B; DH 0.599 / 0.585 / 0.700 / 0.711 / 0.789. — [P1:26-33][p1]
- Part 1 per grade set, nDCG@5: sheet 1 ("Lawyer1") A 0.606, B 0.476, D 0.635, AH 0.356, DH 0.591; sheet 2 ("Lawyer2") A 0.442, B 0.495, D 0.634, AH 0.277, DH 0.579. Per-set P@5 for D is 0.660 and 0.640 (vs 0.740 under the any-grader rule). — [P1:35-66][p1]
- Part 1 Friedman across 6 variants: chi2 = 35.09, p = 0.0000. — [P1:83][p1]
- Part 1 tests as written by the scoring script (Holm over all 15 pairwise comparisons, including the three that involve BH, which is identical to B): D vs B +0.158, 25-5, p = 5.1e-04, Holm 0.006; D vs A +0.113, 17-13, p = 0.237, Holm 1.000; DH vs AH +0.278, 23-7, p = 4.6e-04, Holm 0.006; DH vs BH +0.109, 22-8, p = 0.008, Holm 0.069; AH vs A -0.213, 1-24 (5 ties), p = 5.8e-05, Holm 8.6e-04; DH vs D -0.049, 2-21 (7 ties), p = 0.002, Holm 0.021. — [P1:85-101][p1]; Holm loop over every pair in [ANALYZE:196-211][analyze]
- Audit recomputation, Holm over only the six declared comparisons (from `per_fir_scores.csv`): D vs B 0.0023; D vs A 0.2367; DH vs AH 0.0023; DH vs BH 0.0152; A vs AH 0.0003; D vs DH 0.0064. These match the paper's Table II. — [per_fir_scores.csv][p1fir]; [PAPER:229-234][paper]
- Per grade set, D vs A on nDCG@5: sheet 1 p = 0.968 (audit count: D better on 14 FIRs, A on 16); sheet 2 p = 0.028 (D better on 19, A on 11). D vs B is p < 0.001 on both sets. — [P1:103-108][p1]; [per_fir_scores.csv][p1fir]
- nDCG@3 (not in the protocol): D vs B Holm-15 0.033; DH vs BH Holm-15 0.256; DH vs D Holm-15 0.384; audit Holm-6: DH vs BH 0.077, D vs DH 0.096. — [P1:114-130][p1]; [per_fir_scores.csv][p1fir]
- Part 2 consensus (343 pairs), nDCG@5 / P@5 / MRR by semantic weight: 0.0 -> 0.655 / 0.793 / 0.872; 0.2 -> 0.660 / 0.793 / 0.861; 0.4 -> 0.672 / 0.800 / 0.864; 0.5 -> 0.665 / 0.760 / 0.876; 0.6 (D) -> 0.670 / 0.740 / 0.878; 0.8 -> 0.570 / 0.620 / 0.807; 1.0 (B) -> 0.501 / 0.520 / 0.748. — [P2:26-34][p2]
- Part 2 declared question: best mean nDCG@5 is R40 (0.672); R40 vs D mean difference +0.003, 18-12, Wilcoxon p = 0.271, Holm 1.000. R00, R20, R50 vs D: p = 0.968, 0.984, 0.358. Only R80 vs D (-0.100, Holm 0.045) and D vs B (Holm 0.012) are significant among comparisons with D. Friedman chi2 = 43.59. — [P2:88-112][p2]
- D's nDCG@5 is 0.648 in Part 1 and 0.670 in Part 2 for the same top-5 lists, because the ideal ranking is "the best k graded judgments for the FIR" within each part's pool. — [P1:22, 30][p1]; [P2:22, 29][p2]
- By offence type (Part 1 nDCG@5, A / B / D): murder (12 FIRs) 0.680 / 0.455 / 0.634; cheating (6) 0.547 / 0.288 / 0.680; cheque (5) 0.159 / 0.847 / 0.577; cruelty/dowry (4) 0.703 / 0.492 / 0.665; theft (3) 0.330 / 0.434 / 0.738. — [P1:143-149][p1]
- A fills 140 of 150 top-5 slots and AH 105 of 150; B, D, DH fill 150. Empty slots count against P@5 (A: 101 relevant / 150 = 0.673; AH: 65 / 150 = 0.433). — [P1:164-171][p1]; [PROTOCOL:48-50][protocol]
- 47 sections hidden across 28 FIRs; 31 "reappear among the similar FIRs' weighted sections, so LawMate has a route to recover them". — [PROTOCOL:49-53][protocol]; [build_summary.json][summary]
- Section-Jaccard vs consensus grade: Spearman 0.180 (Part 1), 0.365 (Part 2). — [P1:175][p1]; [P2:193][p2]

### Inferences
- Of the six declared Part 1 comparisons, four are significant under either Holm family (D vs B, DH vs AH, A vs AH, D vs DH); D vs A is not significant under any; DH vs BH is significant only if the family is restricted to the six declared comparisons (0.015) and not under the script's own 15-comparison output (0.069). Since the protocol fixed the six comparisons but not a correction, the six-comparison family is defensible, but the choice was made after the results existed and should be disclosed as such.
- D's lead over A is concentrated outside the largest query class: audit recomputation of mean (D - A) nDCG@5 by type gives murder -0.046 (12 FIRs), cruelty/dowry -0.038 (4), cheating +0.133 (6), theft +0.408 (3), cheque +0.417 (5). On the cheque class A returns nothing for two FIRs.
- The two grade sets disagree on the D-vs-A question itself (p = 0.968 vs 0.028), so "LawMate vs sections-only" is not settled even in direction on one of the two sets.
- The DH-vs-AH gap (+0.278) is partly a comparison against empty result lists: AH fills only 105 of 150 slots.

### Gaps
- No version-control evidence of pre-declaration: the repository has no commits (`git log`: "your current branch 'main' does not have any commits yet"). Pre-declaration rests on the protocol's own header and file modification times (PROTOCOL.md 16 Oct 01:02; returned sheets 16 Oct 10:30-10:37; RESULTS.md 16 Oct 10:56).
- No script in the repo produces the paper's Holm-over-six values, bootstrap CIs or the 0.20 power figure (a search for "bootstrap" finds only research notes). They reproduce by hand, but are not part of the declared pipeline.

## 2. What exactly is post hoc, and how fragile are those numbers?

### Takeaway
Three things are post hoc: preferring weight 0.4 (the sweep's best P@5, 0.800), the act-aware matching change (code dated 16 Nov, a month after grades), and the 0.45/0.55 weights (not in the declared sweep). The act-aware P@5 "lower bounds" move between 0.780 and 0.813 across adjacent weights, non-monotonically; the best is 2 judgments out of 150 above the as-graded system at its best weight, with 6-13 retrieved slots ungraded.

### Cited Findings
- The post-hoc file states: "The change and the weights were chosen after the grades were seen, on these same 30 FIRs"; "Nothing is regraded"; an ungraded retrieved pair "is counted as not relevant and as grade 0, so P@5 and nDCG@5 are lower bounds; the upper bound counts every such pair as relevant". The script's docstring opens "Post-hoc analysis, NOT part of the declared corpus4210 protocol." — [POSTHOC:3-11][posthoc]; [POSTHOC.py:1-14][posthocpy]
- Post-hoc table, "LawMate as graded" (P@5 lower / upper / nDCG@5 lower / ungraded of 150): 0.40 -> 0.800 / 0.800 / 0.616 / 0; 0.45 -> 0.793 / 0.793 / 0.617 / 0; 0.50 -> 0.760 / 0.760 / 0.612 / 0; 0.55 -> 0.773 / 0.780 / 0.622 / 1; 0.60 -> 0.740 / 0.740 / 0.619 / 0. — [POSTHOC:15-19][posthoc]
- Post-hoc table, "LawMate act-aware": 0.40 -> 0.793 / 0.880 / 0.657 / 13; 0.45 -> 0.813 / 0.873 / 0.671 / 9; 0.50 -> 0.793 / 0.840 / 0.666 / 7; 0.55 -> 0.807 / 0.853 / 0.681 / 7; 0.60 -> 0.780 / 0.820 / 0.676 / 6. — [POSTHOC:20-24][posthoc]
- 16 distinct FIR-judgment pairs are ungraded (15 retrieved only by act-aware runs, 1 by as-graded 0.55), in F08, F18, F19, F20, F21, F23, F24, F27. — [pairs_to_grade.csv][pairs]
- Act-aware P@5 lower bound by offence type (0.4 / 0.45 / 0.5 / 0.55 / 0.6): cheating 0.900 / 0.900 / 0.833 / 0.833 / 0.800; cheque 0.520 / 0.600 / 0.640 / 0.720 / 0.800; cruelty/dowry 0.800 / 0.900 / 0.900 / 0.900 / 0.850; murder 0.867 / 0.833 / 0.817 / 0.800 / 0.767; theft 0.733 / 0.800 / 0.733 / 0.800 / 0.667. — [POSTHOC:28-34][posthoc]
- Audit summary of `per_fir.csv` (counts, no rescoring): relevant top-5 slots out of 150, act-aware vs as-graded at the same weight: 119 vs 120 (0.4), 122 vs 119 (0.45), 119 vs 114 (0.5), 121 vs 116 (0.55), 117 vs 111 (0.6). FIRs whose P@5 lower bound differs between the two at the same weight: 6, 5, 5, 6, 7 of 30. — [per_fir.csv][perfir]
- Same file, as-graded P@5 by type for comparison: cheque 0.40 / 0.40 / 0.48 / 0.56 / 0.64; cruelty/dowry 0.95 / 0.95 / 0.95 / 0.95 / 0.90; cheating 0.933 / 0.933 / 0.800 / 0.800 / 0.733. Ungraded act-aware slots by type at 0.4: cheque 6, cruelty/dowry 4, murder 2, cheating 1. — [per_fir.csv][perfir]
- The post-hoc nDCG@5 uses a third normalisation ("ideal = best 5 graded judgments for the FIR over all 558 pairs"): the unchanged system at 0.6 scores 0.619 there, against 0.648 (Part 1) and 0.670 (Part 2). — [POSTHOC:8-9, 19][posthoc]; [P1:30][p1]; [P2:29][p2]
- What act-aware mode changes (three things at once): non-IPC sections enter the section channel as "Act:number" keys; CrPC and Evidence Act sections are dropped on both sides; an IPC number no longer matches the same number under another act. Judgment keys come from a different field (`acts_sections` of the text corpus) than the default `_secs`. — [PIPELINE:187-236, 325, 333-336, 436, 500-503][pipeline]
- The flag is opt-in (`act_aware: bool = False`) and the code default weight is `DEFAULT_ALPHA = 0.5`; pipeline.py was last modified 16 Nov 2026 12:53, post-hoc outputs 13:17-13:18. — [PIPELINE:41, 418, 497][pipeline]
- Weights 0.45 and 0.55 appear only in the post-hoc script (`WEIGHTS = [0.4, 0.45, 0.5, 0.55, 0.6]`); the declared sweep is 0.0, 0.2, 0.4, 0.5, 0.6, 0.8, 1.0. — [POSTHOC.py:27][posthocpy]; [PROTOCOL:59-64][protocol]
- In the declared sweep, 0.4 is best on mean nDCG@5 by 0.002 over 0.6 (0.672 vs 0.670, p = 0.271) and on P@5 (0.800 vs 0.740 = 120 vs 111 relevant slots); P@5 differences were not tested. The two grade sets rank the weights in opposite directions: sheet 1 nDCG@5 falls from 0.710 (0.0) to 0.602 (0.6); sheet 2 rises from 0.570 (0.0) to 0.699 (0.6). Per-set P@5 at 0.4 vs 0.6: sheet 1 0.767 vs 0.660; sheet 2 0.580 vs 0.640. Per-set Wilcoxon D vs R40: 0.005 (sheet 1), 0.053 (sheet 2). — [P2:26-70, 100, 116-119, 179-189][p2]

### Inferences
- One judgment is 1/150 = 0.0067 P@5. The act-aware lower bound exceeds 0.80 (120 slots) only at 0.45 (122) and 0.55 (121), i.e. by 2 and 1 judgments, and falls below it at 0.4, 0.5 and 0.6 (119, 119, 117). A claim "P@5 >= 0.80" therefore depends on choosing one of two non-adjacent weights that were themselves selected on these 30 FIRs.
- The act-aware gain over the as-graded system at its own best weight is +2 slots (122 vs 120). The larger-looking gain (+11 slots, 122 vs 111) is against the declared 0.6 system and combines two post-hoc choices (weight and matching change).
- The change is not uniformly positive: at 0.4 the lower bound is one slot worse overall, cruelty/dowry falls 0.95 -> 0.80 and cheating 0.933 -> 0.900 while cheque rises 0.40 -> 0.52. Part of the cruelty/dowry and cheque movement sits in ungraded slots (4 and 6 at weight 0.4), so the true values lie somewhere between the lower and upper bounds.
- Upper bounds (0.82-0.88) assume every ungraded pair is relevant and are not evidence; the base rate of relevance among graded pairs is 363/558 = 65% (see Q4).
- The "best weight" is not a stable property of the system: it is 0.0 on one grade set and 0.6 on the other, and the consensus plateau from 0.0 to 0.6 spans only 0.655-0.672 nDCG@5.
- Post-hoc nDCG figures (0.657-0.681) must not be placed beside 0.648 or 0.670; the only like-for-like baseline is the post-hoc table's own 0.612-0.622.

### Gaps
- The 16 ungraded pairs have not been graded; no file records a plan or protocol for grading them (and the owner's recorded instruction is not to regrade or rescore — [MEMORY][memory]).
- No significance test exists for any post-hoc comparison, and none would be valid as confirmatory evidence on the same 30 FIRs.
- No file records why 0.6 was chosen for this round ("D runs at 0.6, where the earlier rounds ran LawMate at 0.5" — [PROTOCOL:54][protocol]); the same 30 queries had already been run and graded at 0.5 in the earlier synthetic round.

## 3. What are the inter-grader agreement figures, and what are they agreement between?

### Takeaway
Agreement is weighted kappa 0.705 / binary Fleiss kappa 0.564 on the 455 Part 1 pairs (0.729 / 0.575 on the 343 sweep pairs), between two grade sheets labelled "Lawyer1" and "Lawyer2". By the paper and the owner's recorded statement these are two LLM grade sets after a shared human review, not independent human assessors.

### Cited Findings
- Part 1 (455 pairs): weighted kappa 0.705, Spearman 0.713, exact agreement 0.558, relevant/not agreement 0.782; Fleiss' kappa on relevant (2-3) vs not (0-1) 0.564. Grade distributions (0/1/2/3, mean): Lawyer1 68/129/166/92, 1.62; Lawyer2 100/138/118/99, 1.47. — [P1:7-18][p1]
- Part 2 (343 pairs): weighted kappa 0.729, Spearman 0.737, exact 0.569, relevant/not 0.790; Fleiss 0.575. — [P2:7-18][p2]
- The graders are named from the file names ("Grader names are taken from the sheet file names"); the returned files are `..._Evaluated_1.xlsx` and `..._graded_2.xlsx`, copied to `graded/part1|part2/Lawyer1.xlsx|Lawyer2.xlsx` (byte-identical by MD5 in this audit). `grade_Lawyer1` matches sheet 1 and `grade_Lawyer2` matches sheet 2 on 455 of 455 Part 1 pairs. — [PROTOCOL:102-103][protocol]; [per_pair_grades.csv][p1pair]; [SHEET1-P1][s1p1]; [SHEET2-P1][s2p1]
- Owner's recorded statement: "Grades are LLM-produced, not lawyer grades ... sheet _1 = GPT-5 (via ChatGPT), sheet _2 = Claude Opus 5.5. Both graded blind from the booklet. A lawyer, law lecturers and law students then reviewed all pairs and corrected grades"; "agreement figures are between reviewed LLM grade sets, not human annotators". — [MEMORY][memory]
- The paper states the same and adds: "Because the same reviewers corrected both sets, this is agreement after review, not agreement between independent assessors." — [PAPER:180, 194][paper]
- Audit cross-tabulation over all 558 pairs (sheet 1 rows x sheet 2 columns, grades 0-3): [61, 11, 0, 1], [43, 80, 23, 6], [7, 83, 90, 33], [1, 10, 40, 69]. Relevant on both sheets 232; on sheet 1 only 101; on sheet 2 only 30; on either 363. — [P1 per_pair_grades.csv][p1pair]; [P2 per_pair_grades.csv][p2pair]
- Earlier rounds for comparison: R1 (real FIRs, 3 grade sets) binary Fleiss 0.128, pairwise weighted kappa 0.430 / 0.288 / 0.536; earlier synthetic round (same 30 FIRs, 2,122 corpus) weighted kappa 0.392, binary Fleiss -0.093, mean grades 0.75 vs 1.56; R3 (real, two-way) weighted kappa 0.552, binary Fleiss 0.232, mean grades 0.89 vs 1.70. — [results/RESULTS.md:7-21][r1]; [synthetic_round RESULTS.md:7-18][synth]; [real_two_way RESULTS.md:7-18][r3]

### Inferences
- The agreement statistic cannot be read as inter-annotator reliability in the usual sense: the two sets are not independent (same reviewers per the paper), and the pre-review LLM grades are not preserved in any file, so pre-review agreement cannot be computed.
- 131 of the 363 pairs counted relevant (36%) are relevant on one sheet only; the any-grader rule turns per-set P@5 of 0.660 / 0.640 for D into 0.740. All headline P@5 values carry this dependence.
- Binary agreement rose from -0.093 (earlier synthetic round, same 30 queries) to 0.564 here, and the mean-grade gap between the two sets narrowed from 0.81 to 0.15. The files do not record what changed in the grading process between rounds.

### Gaps
- No file contains pre-review grades, a list of which grades reviewers changed, how many, or in which direction.
- No independent human grade set exists for any sample of the 558 pairs, so agreement between the reviewed grades and independent expert judgment is unmeasured (the paper names this as future work — [PAPER:340, 355][paper]).

## 4. What do the grading sheets themselves reveal about the assessors and the grading process?

### Takeaway
The workbooks name no assessor, model or reviewer and carry no review trail. Both were written by software libraries rather than saved from desktop Excel. Sheet 2 annotates 147 of 558 grades as "Lenient"/"LENIENT: raised from X to Y" with the higher grade entered, whereas the booklet instructs graders to choose the lower grade when unsure; sheet 1 carries one identical boilerplate note on every grade-1 row in Part 1.

### Cited Findings
- Structure (all four returned sheets): two tabs, "Read me" and "Part A - judgments"; columns `pair_id, fir, judgment, judgment_title, full_text_page, GRADE, NOTE`; 455 rows (Part 1) and 103 rows (Part 2); no missing grades; no cell comments; no hidden sheets; no reviewer or second-grade column. The Read-me text is "LawMate lawyer evaluation: grading sheet ... Fill in the GRADE column on every row of the Part A tab. NOTE is optional." — [SHEET1-P1][s1p1]; [SHEET2-P1][s2p1]; [SHEET1-P2][s1p2]; [SHEET2-P2][s2p2]
- Workbook metadata, sheet 2 (both parts): `docProps/core.xml` creator "openpyxl", no lastModifiedBy; `docProps/app.xml` Application "Microsoft Excel Compatible / Openpyxl 3.1.5"; created 2026-10-15T19:30:43Z (Part 1) / 19:31:40Z (Part 2), i.e. the blank packet's creation time; modified 2026-10-16T05:03:12Z / 05:05:37Z. — [SHEET2-P1][s2p1]; [SHEET2-P2][s2p2]; blank packet [LawMate_Grading_Sheet.xlsx][blank]
- Workbook metadata, sheet 1 (both parts): no `docProps` at all (no creator, lastModifiedBy, application or dates); XML written with an `x:` namespace prefix and generated relationship ids, unlike the openpyxl-written packet; zip-entry timestamps 2026-10-15 20:12:20 (Part 1) and 20:10:10 (Part 2), with no time zone recorded. File-system times: 16 Oct 10:30 and 10:36. — [SHEET1-P1][s1p1]; [SHEET1-P2][s1p2]
- Timeline from file times: packets created 2026-10-15T19:30:43Z (= 16 Oct 01:00 IST); PROTOCOL.md modified 16 Oct 01:02; all four returned sheets in place by 16 Oct 10:37; merged sheets created 2026-10-16T05:19Z (10:49 IST); RESULTS.md written 16 Oct 10:56. — [blank][blank]; [graded/merged/Lawyer1.xlsx][merged]; [P1][p1]
- Sheet 1, Part 1 notes: 129 non-empty notes, all the identical string "Related law; facts/issue differ.", on exactly the 129 grade-1 rows; no note on any grade 0, 2 or 3 row. Sheet 1, Part 2 notes: 28 notes, all distinct sentences, on exactly the 28 rows graded 0 or 1; none on grades 2-3. No note in sheet 1 contains "lenient", "raised", "review", "corrected" or "changed". — [SHEET1-P1][s1p1]; [SHEET1-P2][s1p2]
- Sheet 2, Part 1 notes: a note on all 455 rows (419 distinct, mean 76 characters). 124 begin "Lenient (unsure X or Y)": 54 "unsure 1 or 2" (all entered as 2), 47 "unsure 2 or 3" (all entered as 3), 23 "unsure 0 or 1" (all entered as 1). — [SHEET2-P1][s2p1]
- Sheet 2, Part 2 notes: a note on all 103 rows. 23 begin "LENIENT: raised from X to Y": 15 "from 1 to 2", 4 "from 2 to 3", 4 "from 0 to 1"; the entered grade is the higher one. Example: "LENIENT: raised from 1 to 2. Land-platform quarrel; 302 converted to 304 for sudden quarrel. Useful only if defence argues sudden quarrel; facts not comparable." — [SHEET2-P2][s2p2]
- Total lenient-flagged grades in sheet 2: 147 of 558 (26%). 69 sit on the 1/2 boundary that decides relevance; for 13 of those pairs sheet 1's grade is below 2, so the pair is relevant under the any-grader rule only through the flagged grade. — [SHEET2-P1][s2p1]; [SHEET2-P2][s2p2]; [per_pair_grades.csv][p1pair]
- Booklet instruction to graders (both parts, page 2): "If you are unsure between two grades, choose the lower one and add a short note." Also: "Judge the FIR by its facts. A few FIRs list sections that do not match what the narrative describes; grade the judgments against the offence the facts show", and "Do not use outside search, and do not consult another grader." The cover describes "An evaluation booklet for a practising advocate" and says "only a practising lawyer can tell us which judgments would actually help". — [Part 1 booklet PDF][booklet1]; [PACKET.py:376-386][packetpy]; [BUILDER:53-60][builder]
- Sheet 2 is nevertheless the stricter set overall (mean 1.47 vs 1.62 in Part 1; 1.57 vs 1.73 over the sweep pairs). — [P1:9-10][p1]; [P2:9-10][p2]
- The paper acknowledges the flags: "The Claude set flags 147 borderline grades that it resolved upwards; we use all grades as reviewed." The owner's note: "The grades are final as returned, including the Claude sheet's 'Lenient'/'LENIENT: raised from' notes." — [PAPER:180][paper]; [MEMORY][memory]
- An Office lock file `~$LawMate_Grading_Sheet_Evaluated_1.xlsx` dated 16 Nov 2026 10:11 sits beside sheet 1 (the sheet was opened on that date; its own modification time is unchanged at 16 Oct 10:30). — [Evaluated result sheet folder][s1p1]

### Inferences
- The sheets alone identify neither the LLMs nor the human reviewers; the attribution to GPT-5 and Claude Opus 5.5 with expert review rests on the paper text and the owner's recorded statement, not on anything in the workbooks.
- Sheet 2's 147 upward resolutions run opposite to the booklet's written tie-break rule ("choose the lower one"). The paper reports the flags but not that they contradict the instruction given to graders.
- Both returned sheets are programmatic outputs (openpyxl for sheet 2; a different writer with no document properties for sheet 1), and the whole interval from packet creation to scored results is about 9 h 56 min overnight (01:00 to 10:56 IST on 16 Oct). The files neither show nor rule out a human review of all 558 pairs in both sets within that interval; they contain no trace of one (no reviewer field, no edit marks, no lastModifiedBy, uniform note style within each sheet). Sheet 1's zip timestamps cannot be placed on that timeline because they carry no time zone.
- Sheet 1's Part 1 notes (one fixed sentence on every grade-1 row and nothing else) and its Part 2 notes (individual sentences on every 0-1 row) follow two different conventions, which the files do not explain.
- Graders were shown each FIR's stated sections in full, including the six wrong ones, and were told to grade against the facts ([PROTOCOL:74][protocol]); that instruction defines relevance in a way that sections-only matching cannot satisfy on those six FIRs.

### Gaps
- No file records who the reviewers were, how many there were, how review was organised, how long it took, or which grades changed. A reviewer of the paper asking for this would find nothing in the artefacts.
- No file records the prompts, model versions, dates or interface settings used for the two LLM grade sets, or whether each model received the full-text PDF (247 pages for Part 1) or only the booklet's key passages.
- Whether the "Lenient" entries were written by the model or added during review is not determinable from the sheets.

## 5. Does the paper draft describe the assessors, query set, pooling and relevance rule accurately? (Every quantitative and "first" claim, checked)

### Takeaway
Almost every evaluation number in the draft matches the results files, and the draft is candid that assessors are LLMs with review, that queries are synthetic and author-written, and that the relevance rule is lenient. The discrepancies are: Holm values that differ from the results file (different family, not pre-declared), statistics with no generating script, two data-description figures that disagree with the files (947 murder judgments / 22%; "offence mix follows the corpus"), an omitted earlier round on the same 30 queries, and no mention of the post-hoc act-aware work (the draft predates it).

### Cited Findings
Matches (paper line -> file):
- Abstract and Table I: all 30 cells (A, B, D, AH, BH, DH x nDCG@5, nDCG@3, P@5, P@3, MRR) equal the Part 1 consensus table. — [PAPER:46, 208-214][paper]; [P1:28-33][p1]
- "558 FIR-judgment pairs" = 455 + 103; "343 pairs" for the sweep; "47 hidden sections in 28 FIRs", "31 (66%)". — [PAPER:46, 176, 180, 241][paper]; [build_summary.json][summary]; [PROTOCOL:49-53][protocol]
- Agreement: kappa 0.705, Spearman 0.713, exact 55.8%, binary 78.2%, Fleiss 0.564; sweep 0.729 and 0.575; means 1.47 vs 1.62. — [PAPER:194][paper]; [P1:9-18][p1]; [P2:16-18][p2]
- Table II differences and win-loss counts (+0.158, 25-5; +0.113, 17-13; +0.278, 23-7; +0.109, 22-8; +0.213, 24-1; +0.049, 21-2) equal the results file. — [PAPER:229-234][paper]; [P1:87-101][p1]
- Per-set sentence "the Claude set scores [A] at 0.442 and the GPT-5 set at 0.606, against 0.634 and 0.635 for LawMate". — [PAPER:239][paper]; [P1:59-66][p1]
- "40% of its score", "8%", "92%": 0.213/0.535 = 39.8%; 0.049/0.648 = 7.6%; 0.599/0.648 = 92.4%. — [PAPER:69, 241][paper]; [P1:28-33][p1]
- Wrong-section subgroup (A 0.234, B 0.559, D 0.730, DH 0.724; correct 24: 0.610, 0.473, 0.628): reproduced exactly by audit recomputation from per-FIR scores; no script in the repo outputs them. — [PAPER:243][paper]; [per_fir_scores.csv][p1fir]; [queries.csv][queries]
- Sweep figure and text: all 21 plotted values; Friedman 43.6; 0.4 vs 0.6 p = 0.27; 0.8 vs 0.6 -0.100, Holm 0.045 "over all 21 pairs". — [PAPER:259-263, 271][paper]; [P2:28-34, 88-112][p2]
- Table III (offence types): all 25 cells match. — [PAPER:285-289][paper]; [P1:145-149][p1]
- Table IV (earlier rounds): R1 A 0.681, B 0.141, C 0.610, D 0.603; D vs A p = 0.27; Fleiss 0.13; R3 B 0.302, E 0.716, p = 8e-6, 27 of 30, P@3 0.811 vs 0.422, weighted kappa 0.55. — [PAPER:308-319][paper]; [results/RESULTS.md:21, 31-34, 78-83][r1]; [real_two_way RESULTS.md:16, 28-29, 56][r3]
- Spearman 0.18 / 0.37 for section Jaccard. — [PAPER:69, 323][paper]; [P1:175][p1]; [P2:193][p2]
- "147 borderline grades" = 124 + 23 lenient-flagged notes. — [PAPER:180][paper]; [SHEET2-P1][s2p1]; [SHEET2-P2][s2p2]
- Description of A ("ranked by the share of S(q) they cite, ties broken by Jaccard"), 200-candidate pool, K = 5 neighbours, pinning stated sections at weight 1, min-max normalisation: match the code. — [PAPER:145-155, 170][paper]; [PACKET.py:158-163][packetpy]; [PIPELINE:39-42, 428, 447-454, 508-517][pipeline]
- "4.96 [sections] on average"; corpus composition 2,122 + 632 + 1,456 = 4,210. — [PAPER:99][paper]; `integrated/artifacts/case_meta.json` (audit count: 4,210 rows, mean 4.96 sections; id prefixes train 2,122, aila 1,456, cjpe 632) — [case_meta.json][casemeta]
- Assessor description (LLMs, reviewed), synthetic author-written queries, pool limited to compared systems, no external baselines, lenient rule: all stated in the draft. — [PAPER:46, 180, 186, 340-346][paper]

Discrepancies and unsupported statements:
- D1. Holm values. Abstract and Table II give D vs B p_Holm = 0.002, DH vs BH 0.015, D vs DH 0.006; the results file gives 0.006, 0.069 and 0.021 (Holm over 15). The paper's values are Holm over six comparisons, which reproduces by audit recomputation, but RESULTS.md never reports them and the paper presents the correction as part of the declared procedure. — [PAPER:46, 186, 220, 229-234, 241][paper]; [P1:92, 98, 101][p1]; [PROTOCOL:82-90][protocol]
- D2. "With sections hidden, LawMate beats sections-only by 0.278 and facts-only by 0.109, both significant": the second is 0.069 in the project's own results file. — [PAPER:241][paper]; [P1:95, 101][p1]
- D3. "The protocol was declared before any grades were returned" is followed in the same paragraph by K = 3 reporting, Holm over six comparisons, and "percentile bootstraps over FIRs (10,000 resamples)"; none of these is in PROTOCOL.md. The CIs reproduce to within resampling noise (e.g. D vs B paper [0.058, 0.247], audit [0.055, 0.246]) but no script generates them. — [PAPER:186, 229-234][paper]; [PROTOCOL:76-90][protocol]
- D4. Power statement "the smallest difference the test can detect with 80% power is about 0.20": not in any results file. Audit normal-approximation check from the SD of per-FIR D - A differences (0.396) gives 0.202, so it is plausible, but it is specific to D vs A, not a general property of "thirty queries" as line 344 words it. — [PAPER:239, 344][paper]; [per_fir_scores.csv][p1fir]
- D5. The protocol describes human lawyers ("The lawyers see each FIR's stated sections", "any lawyer gives it 2 or 3"; booklet "for a practising advocate"); the paper describes LLM assessors with review. The paper does not say that the pre-declared protocol assumed lawyer graders. — [PROTOCOL:72-80][protocol]; [booklet][booklet1]; [PAPER:180, 186][paper]
- D6. The draft does not report that the booklet told graders to choose the lower grade when unsure, while the 147 flagged grades were resolved upwards. — [PAPER:180][paper]; [booklet p.2][booklet1]
- D7. The draft does not report the booklet instruction to grade against the facts when the stated sections do not match, though it presents the six wrong-section FIRs as a robustness finding. — [PAPER:165, 180, 243][paper]; [BUILDER:56-58][builder]
- D8. "Murder (IPC 302) accounts for 947 judgments, about 22% of the corpus." The corpus README gives 947 as the number of AILA additions that are "mainly murder" ("Added ... 1,456 (947 mainly murder, 509 other offences)"), not a corpus-wide count; an audit count of `case_meta.json` finds 1,337 of 4,210 judgments (31.8%) citing a section numbered 302. — [PAPER:99][paper]; [selected_additions/README.md][additions]; [case_meta.json][casemeta]
- D9. "Their offence mix follows the judgment corpus": 12 of 30 queries (40%) are murder or attempt, against the paper's own 22% (or 31.8% by D8). The phrase comes from the synthetic-FIR README of 8 Oct ("same ratio as the judgment corpus"), written before the corpus was enlarged. — [PAPER:165][paper]; [Synthetic FIR/README.txt:8-13][synreadme]
- D10. "alpha = 0.6, fixed before this evaluation" agrees with the protocol, but the shipped code default is 0.5 and the same 30 queries had been evaluated at 0.5 in an earlier round. — [PAPER:155][paper]; [PROTOCOL:35, 54][protocol]; [PIPELINE:41][pipeline]; [BUILDER:41][builder]
- D11. Omitted round. The draft says "Two earlier rounds used 30 real FIRs" and never mentions the earlier synthetic round on these same 30 FIRs (2,122-judgment corpus, alpha 0.5, majority rule): D nDCG@5 0.648, P@5 0.207; D vs A Holm 0.369; D vs B Holm 0.023; E (sections withheld) vs B p = 0.088; binary Fleiss -0.093. — [PAPER:319, 342][paper]; [synthetic_round RESULTS.md:18, 28-32, 70-79][synth]
- D12. "Both were graded by GPT-5 and Claude Opus 5.5 (three grade sets in R1)": the R1 file lists three graders ("Lawyer C", "Lawyer Cl", "Lawyer G"); the draft does not say which model produced the third set, and the files name no model. — [PAPER:319][paper]; [results/RESULTS.md:3][r1]
- D13. "The full text of each judgment": the booklet shows a key passage and refers to a separate full-text PDF ("Read the key passage first. If it does not settle the grade, look the code up in the full-text file"). — [PAPER:180][paper]; [PACKET.py:379-380][packetpy]
- D14. "LawMate recovers most of what was removed" / abstract "recovering 31 of the 47 hidden sections": the measured quantity is that the section reappears among the neighbours' weighted sections at any weight ("has a route to recover them"), not that it restored the ranking. — [PAPER:46, 241][paper]; [PROTOCOL:51-53][protocol]
- D15. "The section channel matches IPC sections only; the NI Act and other special Acts rely on the facts" is true of the graded system; the code now has an opt-in act-aware mode added 16 Nov that the draft does not mention. — [PAPER:348][paper]; [PIPELINE:187-195][pipeline]
- D16. "LawMate is the best system on every measure, in both conditions": true for the consensus table; on sheet 1 alone A has the higher mean grade (1.857 vs 1.813) and the D - A nDCG@5 gap is 0.029 with p = 0.968. — [PAPER:239][paper]; [P1:39-41, 107][p1]
- D17. Conclusion: "matches section matching when the FIR's sections are correct" rests on an untested subgroup difference (0.628 vs 0.610 on 24 FIRs); "holds its quality when the sections are missing, partial or wrong" combines a different round and corpus (missing: R3, real FIRs, vs B only), the hidden-half test (partial), and six untested FIRs (wrong). — [PAPER:243, 355][paper]; [per_fir_scores.csv][p1fir]; [real_two_way PROTOCOL.md][r3prot]
- D18. Contribution 1 lists a "test set"; the owner's note records "No data release is planned." — [PAPER:66][paper]; [MEMORY][memory]
- "First/novel" claims in the draft (not checkable against local results; literature claims belong to another strand): "no published system retrieves the court judgments relevant to an FIR, and none works on FIRs written in an Indian language" (abstract); "no published system retrieves precedents for an FIR or reports an evaluation of doing so"; "Cross-lingual legal retrieval has been studied only for European material"; "To our knowledge, the first evaluation of FIR-to-judgment retrieval, and the first of Kannada-to-English legal case retrieval"; "We found no Kannada legal retrieval dataset". — [PAPER:46, 58, 66, 81][paper]

### Inferences
- The draft's evaluation numbers are transcribed accurately; the risk is in framing, not arithmetic. The three framing points a reviewer could treat as material are D1/D2 (significance of DH vs BH depends on an undeclared family), D5/D6 (protocol written for lawyers, tie-break instruction reversed in 147 grades), and D11 (prior use of the same queries not disclosed).
- D8 and D9 are plain factual errors in the data description and are easy to correct.
- Because the draft predates 16 Nov, none of the post-hoc numbers (0.4 as preferred weight, act-aware, 0.45/0.55) is in it; adding them would need the "post hoc, same 30 FIRs, lower bound" labelling the post-hoc file already carries.

### Gaps
- Not checked in this audit: the FIR-corpus figures (2,160 FIRs, 37 districts, 283 stations, 22.6% BNS, OCR vowel-sign ratios, 720 corrupted mentions), the 10-query pilot (0.317 nDCG@10, alpha = 0.1), and all cited external numbers. They lie outside the evaluation folders named in the brief.
- The paper's line 340 claim "Review of every pair" has no artefact to check it against (see Q4 gaps).

## 6. How were the 30 synthetic queries made and by whom, and how consistent is the story across earlier rounds?

### Takeaway
The synthetic set's README says only "Generated 08 Oct 2026"; no generator script or author is recorded in the repo, and the paper says the FIRs were "written by the authors". Across four rounds the qualitative pattern is stable (LawMate well above facts-only; never significantly above sections-only when sections are given), while absolute P@5 levels are not comparable because the relevance rule, corpus and grade distributions changed.

### Cited Findings
- README: "30 synthetic Kannada FIRs for evaluation. Generated 08 Oct 2026. All persons and events are fictitious"; split 12 / 6 / 5 / 4 / 3 "(same ratio as the judgment corpus)"; six FIRs with a wrong Act & Section field (SYN04, 06, 14, 22, 25, 28); "The narratives never mention section numbers, so the wrong field cannot be corrected from the text"; all dated before 1 July 2024. — [Synthetic FIR/README.txt][synreadme]
- answer_key.csv: per FIR, offence type, CORRECT/WRONG, stated and correct sections and what is wrong, e.g. SYN14 registered as theft (379) where the facts are cheating/forgery (406, 420, 468, 471, 506, 34); SYN22 registered under IPC 447/504/506 where the facts are NI Act s.138. — [answer_key.csv][answerkey]
- No file in the repo generates the synthetic FIRs: the only files referring to them are the README, the round builder and the protocol. Narratives are read from `synthetic_firs.csv`, "not from OCR of the PDFs". — [PROTOCOL:23-24][protocol]; [BUILDER:38-39][builder]
- Paper: "synthetic Kannada FIRs written for this evaluation"; "30 synthetic FIRs written by the authors ... designer bias is possible". — [PAPER:165, 342][paper]
- Round 1 (30 real held-out FIRs, eligibility-filtered to FIRs "the corpus can serve"; 2,122 judgments; 422 pairs; three grade sets; majority rule): nDCG@5 A 0.681, B 0.141, C 0.610, D 0.603; P@5 A 0.213, D 0.193; D vs A -0.078, p = 0.271; D vs B +0.462, 30-0; per-set P@5 for D 0.640 / 0.140 / 0.187. — [results/RESULTS.md:27-34, 36-61, 76-83][r1]; [SELECTION.md:5-49][selection]
- Round 1 post-hoc "sections withheld" (lower bounds, 114 of 150 slots graded): E nDCG@5 0.453 vs B 0.141, vs D 0.603. — [WITHHELD.md:3-30][withheld]; [FOCUSED_RESULTS.md:3-12][focused]
- Earlier synthetic round (same 30 FIRs and codes; 2,122 judgments; 455 pairs; two grade sets; majority rule; alpha 0.5): nDCG@5 A 0.527, B 0.423, C 0.643, D 0.648, E 0.553; P@5 D 0.207 (per set 0.207 and 0.840); D vs A Holm 0.369; D vs B Holm 0.023; D vs C +0.005; E vs B p = 0.088. — [synthetic_round RESULTS.md:26-62, 68-79][synth]
- Round 3 (real two-way; protocol declared 13 Oct; 251 pairs; K = 3; any-grader rule): nDCG@3 E 0.716 vs B 0.302; P@3 0.811 vs 0.422; E better on 27 of 30, p = 8.0e-06; per-set P@3 for E 0.378 and 0.811. — [real_two_way PROTOCOL.md][r3prot]; [real_two_way RESULTS.md:26-63][r3]
- The any-grader rule was introduced in round 3 and kept for corpus4210, each time with the note that it is more lenient than the majority rule and "not directly comparable". — [real_two_way PROTOCOL.md:11-16][r3prot]; [PROTOCOL:79-80][protocol]

### Inferences
- Consistent across rounds: D (or E) beats facts-only in every round; D never significantly beats sections-only when sections are given (R1: A numerically higher; earlier synthetic: Holm 0.369; corpus4210: p = 0.237); plain "sections + facts" without neighbour weighting (C) was indistinguishable from D in both rounds that tested it (-0.007 and +0.005) and was dropped from corpus4210, so the specific contribution of neighbour weighting when sections are given has no supporting contrast in the latest round.
- Not consistent: headline precision. D's P@5 is 0.193 (R1, majority), 0.207 (earlier synthetic, majority) and 0.740 (corpus4210, any-grader). The change coincides with a rule change, a corpus doubling and a shift in grade distributions, which the files do not separate.
- The 30 synthetic queries are not a fresh test set for corpus4210: they had been run, pooled and graded once before the protocol fixed alpha = 0.6 and the any-grader rule.
- Facts-only is much weaker on real FIRs (0.141 nDCG@5, 0.302 nDCG@3) than on the synthetic FIRs (0.423-0.490), which suggests the synthetic narratives are easier for cross-lingual semantic matching than OCR'd real narratives; the files do not test this directly.

### Gaps
- Authorship and method of the synthetic FIRs (hand-written, LLM-drafted, by which team member, with what legal checking of the Kannada or of the "correct sections" key) are not recorded in any file.
- No real-FIR round exists on the 4,210-judgment corpus.

## 7. Which threats to validity follow directly from the files?

### Takeaway
The files themselves establish: a small, author-made, previously used synthetic query set skewed to murder; relevance judged by reviewed LLM grades under a lenient rule with one set's borderlines resolved upwards; a pool built only from LawMate's own variants; no external baseline; and post-hoc tuning on the test queries.

### Cited Findings
- 30 queries; 12 murder/attempt, 6 cheating, 5 cheque, 4 cruelty/dowry, 3 theft. Protocol's own scope note: "The results speak to these, not to every FIR ... 12 of the 30 queries are murder cases, an area AILA 2019 covers heavily." — [PROTOCOL:13-20, 105-109][protocol]
- Six FIRs have deliberately wrong sections and graders were told to grade against the facts. — [PROTOCOL:22-23][protocol]; [BUILDER:56-58][builder]
- Graders saw each FIR's stated sections in full regardless of system. — [PROTOCOL:74][protocol]
- Pool = top 5 of A, B, D, AH, DH plus the sweep settings; all are LawMate's own components or weightings. Variant C (FIR sections + facts, no neighbour weighting) of earlier rounds is absent. — [PROTOCOL:26-35, 57-68][protocol]; [BUILDER:47-50][builder]
- No BM25, translate-then-retrieve, alternative embedding, RRF or reranker baseline in any round; the paper says so ("We compare LawMate with its own components"). — [PAPER:346][paper]
- Candidate generation is the 200 semantically nearest judgments for every LawMate setting, while A ranks over the whole corpus. — [PIPELINE:42, 428-429][pipeline]; [PACKET.py:158-163][packetpy]
- Section matching in the graded system compares bare section numbers "whatever act they belong to", and non-IPC sections never reach the channel. — [PIPELINE:188-193][pipeline]
- Relevance rule: any-grader; 36% of relevant pairs are relevant on one sheet only; 147 sheet-2 grades flagged lenient. — [PROTOCOL:79-80][protocol]; Q3, Q4 above
- Corpus additions "were chosen for the real FIR corpus's gaps, not for these queries"; 1,428 AILA judgments were added wholesale and are "mostly murder appeals". — [PROTOCOL:107-109][protocol]; [selected_additions/README.md][additions]
- Post-hoc changes "chosen after the grades were seen, on these same 30 FIRs". — [POSTHOC:11][posthoc]
- nDCG ideal is pool-relative, so the same ranking scores 0.648, 0.670 or 0.619 depending on the pool. — [P1:22][p1]; [P2:22][p2]; [POSTHOC:8-9][posthoc]

### Inferences
- Statistical power: with n = 30 and SD about 0.40 on D - A, only differences near 0.20 nDCG@5 are detectable; subgroup statements (five offence types of 3-12 FIRs, six wrong-section FIRs) are descriptive only.
- Query-set bias: the same team wrote the queries, built the system and chose the corpus additions; 40% of queries fall in the offence class the added AILA judgments cover most heavily.
- Pool bias: any system outside the pool (including the act-aware variant) is penalised by ungraded documents, so the test collection is not reusable without more grading; conversely it cannot show how LawMate compares with a standard baseline.
- Wrong-section design: six of 30 queries (20%) are constructed so that sections-only matching fails by definition under the grading instruction, which contributes to D's overall margin over A (A 0.234 vs D 0.730 on those six; 0.610 vs 0.628 on the other 24).
- Assessor validity: relevance is defined by two LLM grade sets with an undocumented review; no independent human reference exists.
- Test-set tuning: weight 0.4, weights 0.45/0.55 and act-aware matching were all selected on the evaluation queries after grades were seen; none has held-out confirmation.

### Gaps
- No held-out query set, no second corpus, and no human-graded sample exist against which any of the above could be bounded.

## 8. Which claims are safely supportable as written, which need softening, and which are unsupported?

### Takeaway
The files support a modest, clearly scoped result: on 30 synthetic FIRs with reviewed-LLM grades, the fused system beats semantic-only retrieval and degrades far less than section matching when half the sections are hidden. They do not support superiority over section matching, an optimal fusion weight, any P@5 threshold claim from the post-hoc runs, or generalisation to real FIRs on the current corpus.

### Cited Findings
Supportable as written (with the assessor description kept):
- D beats B on nDCG@5: +0.158, 25 of 30 FIRs, significant under both Holm families (0.006 / 0.002) and on both grade sets (p < 0.001 each); the same direction held in every earlier round. — [P1:92, 107-108][p1]; [results/RESULTS.md:82][r1]; [synthetic_round RESULTS.md:75][synth]
- D vs A is not significant (p = 0.237) and the draft already says "inconclusive, not equal". — [P1:88][p1]; [PAPER:239, 344][paper]
- Hiding half the specific sections costs A 0.213 nDCG@5 and D 0.049; both drops significant; DH vs AH +0.278 significant under both families. — [P1:89, 98, 100][p1]
- The sweep is flat from 0.0 to 0.6 (0.655-0.672) and drops at 0.8 and 1.0; 0.8 vs 0.6 Holm 0.045. — [P2:28-34, 102][p2]
- Section-overlap (Jaccard) correlates weakly with the reviewed grades (Spearman 0.18 / 0.37). — [P1:175][p1]; [P2:193][p2]
- Agreement figures, provided they are described as agreement between two reviewed LLM grade sets. — [P1:16-18][p1]; [PAPER:194][paper]
- Cheque-dishonour FIRs are the system's weak class (D 0.577 vs B 0.847), stated in the draft. — [P1:146][p1]; [PAPER:294][paper]

Need softening or added disclosure:
- "DH beats BH, significant": 0.015 only under the six-comparison family; 0.069 in the results file; not significant at K = 3 under either. — [P1:95, 124][p1]; [PAPER:241][paper]
- "Pre-declared protocol": true for systems, K = 5, the relevance rule, tests and the six comparisons; not for Holm, CIs, K = 3, or the assessor type (protocol says lawyers). — [PROTOCOL:72-90][protocol]
- "Recovers 31 of 47 hidden sections": the sections reappear among neighbour-weighted sections. — [PROTOCOL:51-53][protocol]
- "Graded ... every grade was reviewed and corrected by a lawyer, law lecturers and law students": rests on the authors' statement; the artefacts contain no review record, and the 147 upward resolutions against the booklet rule should be disclosed with the rule. — [SHEET2-P1][s2p1]; [booklet p.2][booklet1]
- "Matches section matching when the FIR's sections are correct" and "holds its quality when sections are missing, partial or wrong": untested subgroup / different round / six FIRs. — [PAPER:355][paper]
- Wrong-section result (0.730 vs 0.234): descriptive, n = 6, and partly a consequence of the grading instruction. — [PAPER:243][paper]; [BUILDER:56-58][builder]
- "Section evidence carries most of the measured relevance": consistent with the flat sweep, but the two grade sets disagree on direction (sheet 1 favours sections, sheet 2 favours semantics). — [P2:62-70][p2]
- Real-FIR evidence (R1, R3): earlier corpus, alpha 0.5, different rules, lower agreement (Fleiss 0.128 and 0.232); R3 compares only against facts-only. — [results/RESULTS.md:21][r1]; [real_two_way RESULTS.md:18][r3]
- Data description: 947 / 22% murder figure and "offence mix follows the judgment corpus" (D8, D9). — [selected_additions/README.md][additions]; [Synthetic FIR/README.txt][synreadme]
- The earlier synthetic round on the same queries should be disclosed (D11). — [synthetic_round RESULTS.md][synth]

Unsupported by the evaluation files:
- LawMate is better than sections-only matching (any round, sections given). — [P1:88][p1]; [results/RESULTS.md:80][r1]; [synthetic_round RESULTS.md:72][synth]
- Any specific weight (0.4, 0.45, 0.55) is optimal or better than 0.6: declared test p = 0.271; grade sets disagree; 0.45 and 0.55 are post hoc. — [P2:100, 62-70][p2]; [POSTHOC.py:27][posthocpy]
- Act-aware matching improves retrieval, or "P@5 of 0.81" / "P@5 above 0.80" as a result: post hoc, tuned on the test queries, lower bounds with 6-13 ungraded slots, margin of 1-2 judgments over 0.80, non-monotonic across adjacent weights, and -1 slot at weight 0.4. — [POSTHOC:11-24][posthoc]; [per_fir.csv][perfir]
- Neighbour weighting adds value over simply fusing the FIR's own sections with semantics when sections are given: variant C was not run on this corpus; earlier differences were -0.007 and +0.005. — [results/RESULTS.md:83][r1]; [synthetic_round RESULTS.md:77][synth]
- Superiority over standard baselines (BM25, translate-then-retrieve, other embedders, rerankers): none evaluated. — [PAPER:346][paper]
- Performance on real FIRs with the 4,210-judgment corpus, or on offence types outside the five tested. — [PROTOCOL:105-109][protocol]
- Human-expert-validated relevance in the sense of independent human assessment. — [MEMORY][memory]; [PAPER:340][paper]
- A released, reusable test collection. — [MEMORY][memory]

### Inferences
- The publishable core, on these files alone, is a system-description / pilot-evaluation paper whose confirmatory claims are limited to D > B and the hidden-sections robustness contrast, with everything else labelled exploratory. The draft as dated 17 Oct is already close to that framing; the main corrections are disclosure items (D1, D5, D6, D11) and two factual fixes (D8, D9).
- Folding the 16 Nov post-hoc numbers into headline claims would weaken rather than strengthen the paper as the evidence stands: they are explicitly labelled post hoc in the project's own file, and their advantage over the as-graded system at its best weight is 2 judgments in 150.
- The single most consequential evidential gap for a reviewer is the assessor chain: LLM grades, an undocumented review, a reversed tie-break in one set, and no independent human sample.

### Gaps
- Whether the venue targeted accepts reviewed-LLM relevance judgments and 30 synthetic queries as sufficient is a norms question outside this local audit.
- The novelty ("first") claims were listed but not verified here.

[protocol]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/corpus4210/PROTOCOL.md
[p1]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/corpus4210/part1_methods/results/RESULTS.md
[p1fir]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/corpus4210/part1_methods/results/per_fir_scores.csv
[p1pair]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/corpus4210/part1_methods/results/per_pair_grades.csv
[p2]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/corpus4210/part2_ratios/results/RESULTS.md
[p2pair]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/corpus4210/part2_ratios/results/per_pair_grades.csv
[queries]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/corpus4210/part1_methods/queries.csv
[summary]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/corpus4210/build_summary.json
[posthoc]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/corpus4210/posthoc_act_aware/RESULTS.md
[perfir]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/corpus4210/posthoc_act_aware/per_fir.csv
[pairs]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/corpus4210/posthoc_act_aware/pairs_to_grade.csv
[posthocpy]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/posthoc_act_aware.py
[pipeline]: file:///Users/chandanls/Downloads/Capstone_new/integrated/backend/pipeline.py
[analyze]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/analyze_graders.py
[builder]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/build_corpus4210_round.py
[packetpy]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/build_lawyer_packet.py
[paper]: file:///Users/chandanls/Downloads/Capstone_new/paper/lawmate_ieee.tex
[s1p1]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/corpus4210/part1_methods/Evaluated%20result%20sheet/LawMate_Grading_Sheet_Evaluated_1.xlsx
[s2p1]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/corpus4210/part1_methods/Evaluated%20result%20sheet/LawMate_Grading_Sheet_graded_2.xlsx
[s1p2]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/corpus4210/part2_ratios/Evaluated%20Results/LawMate_Grading_Sheet_Evaluated%20_1.xlsx
[s2p2]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/corpus4210/part2_ratios/Evaluated%20Results/LawMate_Grading_Sheet_graded_2.xlsx
[blank]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/corpus4210/part1_methods/lawyer_packet/LawMate_Grading_Sheet.xlsx
[booklet1]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/corpus4210/part1_methods/lawyer_packet/LawMate_Evaluation_Booklet.pdf
[merged]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/corpus4210/graded/merged/Lawyer1.xlsx
[casemeta]: file:///Users/chandanls/Downloads/Capstone_new/integrated/artifacts/case_meta.json
[additions]: file:///Users/chandanls/Downloads/Capstone_new/case_retrieval/data/selected_additions/README.md
[synreadme]: file:///Users/chandanls/Downloads/Capstone_new/Synthetic%20FIR/README.txt
[answerkey]: file:///Users/chandanls/Downloads/Capstone_new/Synthetic%20FIR/answer_key.csv
[r1]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/results/RESULTS.md
[withheld]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/results/WITHHELD.md
[focused]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/results_focused/FOCUSED_RESULTS.md
[selection]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/SELECTION.md
[synth]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/synthetic_round/results/RESULTS.md
[r3]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/real_two_way/results/RESULTS.md
[r3prot]: file:///Users/chandanls/Downloads/Capstone_new/integrated/evaluation/real_two_way/PROTOCOL.md
[memory]: file:///Users/chandanls/.claude/projects/-Users-chandanls-Downloads-Capstone-new/memory/corpus4210-grading-workflow.md
