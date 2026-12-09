"""Merge one lawyer's graded Part 1 and Part 2 sheets of a round into a single sheet.

    python merge_sheets.py part1_akhilesh.xlsx part2_akhilesh.xlsx corpus4210/akhilesh_merged.xlsx

The corpus4210 round splits its pool across two packets so that no FIR-judgment pair is
graded twice. The ratio sweep is scored over the pairs of both, so each lawyer's two sheets
are merged first, then scored as usual:

    python analyze_graders.py --round corpus4210/part2_ratios corpus4210/akhilesh_merged.xlsx corpus4210/chinnappa_merged.xlsx
"""
import sys

import pandas as pd

import build_lawyer_packet as bp

COLS = ["pair_id", "fir", "judgment", "judgment_title", "full_text_page", "GRADE", "NOTE"]


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    a, b, out = sys.argv[1:]
    parts = [pd.read_excel(p, sheet_name="Part A - judgments") for p in (a, b)]
    for p, df in zip((a, b), parts):
        missing = [c for c in COLS if c not in df.columns]
        if missing:
            sys.exit(f"{p}: not a LawMate grading sheet (missing {missing})")
    both = pd.concat(parts, ignore_index=True)
    dup = both["pair_id"].duplicated()
    if dup.any():
        sys.exit(f"{int(dup.sum())} pairs appear in both sheets, e.g. {both.loc[dup, 'pair_id'].iloc[0]}; "
                 "these are not the two halves of one round")
    blank = int(both["GRADE"].isna().sum())
    rows = both[COLS].astype(object).where(both[COLS].notna(), None).values.tolist()
    bp.write_sheet(out, rows, [], [])
    print(f"wrote {out}: {len(both)} pairs ({len(parts[0])} + {len(parts[1])}), {blank} without a grade")


if __name__ == "__main__":
    main()
