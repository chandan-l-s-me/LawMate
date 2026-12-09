"""Score the lawyer evaluation once the grading sheet comes back.

    python score_lawyer_eval.py graded.xlsx [second_grader.xlsx]

Joins the grades onto the hidden key and scores each variant on its own top-5 list:
nDCG@5 (the ideal ranking comes from every judgment graded for that FIR, so a variant
is penalised for missing good judgments another one found), P@5 and MRR with grade >= 2
counting as relevant, and the mean grade. LawMate (D) is compared with each other variant
by a two-sided Wilcoxon signed-rank test over FIRs. With a second sheet, inter-grader
agreement is reported on the pairs both graded. Results are printed and written to
lawyer_eval_results.md.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
KEY = HERE / "_reveal_key_DO_NOT_SHARE.csv"
VARIANTS = {"A": "Sections only", "B": "Facts only", "C": "FIR sections + facts",
            "D": "LawMate: similar-FIR weighting + facts"}
K, RELEVANT = 5, 2


def read_sheet(path: str, tab: str) -> pd.DataFrame:
    df = pd.read_excel(path, sheet_name=tab)
    df["GRADE"] = df["GRADE"].map(lambda g: str(g).strip() if pd.notna(g) else None)
    return df


def md_table(df: pd.DataFrame) -> str:
    cols = [df.index.name or ""] + [str(c) for c in df.columns]
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join([str(i)] + [f"{v:.3f}" if isinstance(v, float) else str(v) for v in row]) + " |"
              for i, row in zip(df.index, df.itertuples(index=False))]
    return "\n".join(lines)


def dcg(gains) -> float:
    return sum((2 ** g - 1) / math.log2(i + 2) for i, g in enumerate(gains))


def score(key: pd.DataFrame, grades: pd.DataFrame) -> pd.DataFrame:
    g = grades.set_index("pair_id")["GRADE"]
    key = key.assign(grade=key["pair_id"].map(g).map(lambda x: float(x) if x not in (None, "") else math.nan))
    rows = []
    for fir, grp in key.groupby("fir_code"):
        graded = grp.dropna(subset=["grade"])
        if graded.empty:
            continue
        ideal = dcg(sorted(graded["grade"], reverse=True)[:K])
        for v in VARIANTS:
            ranked = grp[grp[f"rank_{v}"].notna() & (grp[f"rank_{v}"].astype(str) != "")]
            ranked = ranked.assign(r=ranked[f"rank_{v}"].astype(float)).sort_values("r")
            gains = [x for x in ranked["grade"].tolist()[:K] if not math.isnan(x)]
            rel = [x >= RELEVANT for x in gains]
            rows.append({"fir": fir, "category": grp["category"].iloc[0], "variant": v,
                         "ndcg5": dcg(gains) / ideal if ideal else 0.0,
                         "p5": sum(rel) / K,
                         "mrr": next((1 / (i + 1) for i, x in enumerate(rel) if x), 0.0),
                         "mean_grade": sum(gains) / len(gains) if gains else math.nan})
    return pd.DataFrame(rows)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    key = pd.read_csv(KEY)
    a = read_sheet(sys.argv[1], "Part A - judgments")
    done = a["GRADE"].notna().sum()
    out = [f"# LawMate lawyer evaluation: results\n", f"Grades returned: {done} of {len(a)} judgment pairs.\n"]

    per = score(key, a)
    table = per.groupby("variant")[["ndcg5", "p5", "mrr", "mean_grade"]].mean().round(3)
    table.index = [f"{v}. {VARIANTS[v]}" for v in table.index]
    out += ["## Judgments (Part A)\n", "Relevant = grade 2 or 3. Each variant is scored on its own top 5.\n",
            md_table(table.rename(columns={"ndcg5": "nDCG@5", "p5": "P@5", "mrr": "MRR", "mean_grade": "Mean grade"})), ""]

    try:
        from scipy.stats import wilcoxon
        wide = per.pivot(index="fir", columns="variant", values="ndcg5")
        out.append("## LawMate (D) against each variant: Wilcoxon signed-rank on per-FIR nDCG@5\n")
        for v in "ABC":
            diff = (wide["D"] - wide[v]).dropna()
            p = wilcoxon(wide["D"], wide[v]).pvalue if (diff != 0).any() else 1.0
            out.append(f"- D vs {v}: mean difference {diff.mean():+.3f}, p = {p:.3f} (n = {len(diff)} FIRs)")
        out.append("")
    except ImportError:
        pass

    by_cat = per.pivot_table(index="category", columns="variant", values="ndcg5", aggfunc="mean").round(3)
    out += ["## nDCG@5 by offence type\n", md_table(by_cat), ""]

    b = read_sheet(sys.argv[1], "Part B - similar FIRs")
    bg = pd.to_numeric(b["GRADE"], errors="coerce").dropna()
    if len(bg):
        out.append(f"## Similar FIRs (Part B)\n\nMean grade {bg.mean():.2f} of 2; "
                   f"{(bg >= 1).mean():.0%} related or better, {(bg == 2).mean():.0%} the same kind of incident "
                   f"({len(bg)} graded).\n")
    c = read_sheet(sys.argv[1], "Part C - sections")
    cg = c["GRADE"].dropna().str.lower()
    if len(cg):
        out.append(f"## Suggested sections (Part C)\n\n{(cg == 'yes').mean():.0%} judged worth considering "
                   f"({len(cg)} answered).\n")

    if len(sys.argv) > 2:
        from sklearn.metrics import cohen_kappa_score
        a2 = read_sheet(sys.argv[2], "Part A - judgments")
        both = a.merge(a2, on="pair_id", suffixes=("_1", "_2")).dropna(subset=["GRADE_1", "GRADE_2"])
        if len(both):
            g1, g2 = both["GRADE_1"].astype(float), both["GRADE_2"].astype(float)
            kappa = cohen_kappa_score(g1, g2, weights="quadratic")
            out.append(f"## Agreement between graders\n\n{len(both)} pairs graded by both: quadratic-weighted "
                       f"kappa {kappa:.2f}, exact agreement {(g1 == g2).mean():.0%}, "
                       f"agreement on relevant / not relevant {((g1 >= RELEVANT) == (g2 >= RELEVANT)).mean():.0%}.\n")

    text = "\n".join(out)
    print(text)
    (HERE / "lawyer_eval_results.md").write_text(text)
    per.to_csv(HERE / "lawyer_eval_per_fir.csv", index=False)


if __name__ == "__main__":
    main()
