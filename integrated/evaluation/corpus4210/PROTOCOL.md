# Evaluation protocol: the 4,210-judgment corpus

Declared on 16 October 2026, before any grades for this round were returned. Built by
`../build_corpus4210_round.py` (seed 2026); rerunning it reproduces both packets.

## Corpus

4,210 judgments: the 2,122 ILPCSR judgments of the earlier rounds plus 2,088 added (632
CJPE, 1,456 AILA 2019). See `case_retrieval/data/selected_additions/README.md`.

## Queries

The 30 synthetic Kannada FIRs in `Synthetic FIR/`, with the same codes (F01–F30) and ids
as the earlier synthetic round, so the two corpora can be compared on identical queries:

- murder / attempt to murder: 12
- cheating / breach of trust: 6
- cheque dishonour (NI Act s.138): 5
- cruelty / dowry: 4
- theft / house-breaking / robbery: 3

Six FIRs have a deliberately wrong Act & Section field: SYN04, 06, 14, 22, 25, 28 (see
`answer_key.csv`). They are kept, as in the earlier round. The narratives come from
`synthetic_firs.csv`, not from OCR of the PDFs.

## Part 1: methods (455 pairs, `part1_methods/`)

Each of the three methods is run in two conditions, the full FIR and with some of its
sections hidden:

| Method | Full FIR (sections given) | Some sections hidden |
|---|---|---|
| Sections only: the FIR's own sections, ranked by overlap over the whole corpus | **A** | **AH** |
| Facts only: narrative similarity alone | **B** | **BH** |
| LawMate: similar-FIR section weighting + facts, **0.6 semantic / 0.4 sections** | **D** | **DH** |

**Hidden:** ⌈n/2⌉ of the FIR's n specific sections are removed from its field, at random
with a seed fixed per FIR, so the same sections are hidden in all three methods. Generic
sections (34, 109, 114, 120B, 149, 201, 511) are never hidden. In this condition:

- Sections-only search ranks on the remaining sections.
- LawMate can recover the hidden ones from the 5 similar FIRs.
- Facts-only search never reads the sections, so BH is identical to B. It is reported so
  every method appears in both conditions, and it adds no pairs to grade.

Further notes:

- With sections hidden, sections-only search (AH) returns fewer judgments (105 top-5 slots filled, against 140 for A): some FIRs are left with only generic sections, or none.
- Sections are hidden in 28 of the 30 FIRs. SYN19 and SYN21 cite only the NI Act, so they
  have no IPC section to hide: there AH = A and DH = D. A returns nothing for those two.
- Of the 47 hidden sections, 31 reappear among the similar FIRs' weighted sections, so
  LawMate has a route to recover them. Which sections were hidden, and which reappeared,
  is in `queries.csv`.
- D runs at 0.6, where the earlier rounds ran LawMate at 0.5. A and B are defined exactly
  as before.

## Part 2: semantic/section ratio (103 new pairs, `part2_ratios/`)

LawMate with the FIR's sections given, at semantic weight 0.0, 0.2, 0.4, 0.5, 0.6, 0.8 and
1.0 (score = w·semantic + (1−w)·weighted-section coverage):

| Code | R00 | R20 | R40 | R50 | D | R80 | B |
|---|---|---|---|---|---|---|---|
| Semantic weight | 0.0 | 0.2 | 0.4 | 0.5 | 0.6 | 0.8 | 1.0 |

D and B are graded in Part 1, and at weight 1.0 LawMate's ranking is exactly B's.
Part 2's packet holds only the pairs Part 1 does not, so no pair is graded twice. The
sweep is scored over the 343 pairs of both parts that any ratio retrieves.

## Grading

- Blind, on a 0–3 scale. Each system's top 5 is pooled and shuffled.
- Judgment codes (J-001 …) are shared across both packets.
- The lawyers see each FIR's stated sections in full, whichever system is being tested.

## Scoring

- **Cut-off K = 5.** The pool depth, so every system's top 5 is fully graded.
- **Relevance:** a judgment is relevant when any lawyer gives it 2 or 3. This rule is
  stated because it is more lenient than the majority rule of rounds 1 and 2.
- **nDCG gain:** the mean of the lawyers' grades. This does not depend on the rule.
- **Tests:** two-sided Wilcoxon signed-rank on per-FIR nDCG@5, and Friedman across the
  sweep.
- **Primary comparisons, fixed now:**
  - Full FIR: D vs B and D vs A. Does LawMate beat each single-signal method?
  - Hidden sections: DH vs AH and DH vs BH. Does it still beat them when sections are missing?
  - Robustness, each method full vs hidden: A vs AH and D vs DH. How much does each lose?
    B vs BH is identical by construction and is not tested.
  - Part 2: the weight with the highest mean nDCG@5, and whether it differs significantly
    from 0.6.

```bash
# Part 1, from integrated/evaluation
python analyze_graders.py --round corpus4210/part1_methods lawyer1_part1.xlsx lawyer2_part1.xlsx

# Part 2: merge each lawyer's two sheets, then score the sweep
python merge_sheets.py lawyer1_part1.xlsx lawyer1_part2.xlsx corpus4210/lawyer1_merged.xlsx
python merge_sheets.py lawyer2_part1.xlsx lawyer2_part2.xlsx corpus4210/lawyer2_merged.xlsx
python analyze_graders.py --round corpus4210/part2_ratios corpus4210/lawyer1_merged.xlsx corpus4210/lawyer2_merged.xlsx
```

Results are written to each part's `results/RESULTS.md`. Grader names are taken from the
sheet file names, so name each returned sheet after its lawyer.

## Scope

Synthetic FIRs of five offence types. The results speak to these, not to every FIR. The
corpus additions were chosen for the real FIR corpus's gaps, not for these queries; 12 of
the 30 queries are murder cases, an area AILA 2019 covers heavily.
