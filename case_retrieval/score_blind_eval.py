"""Reveal and score the blind three-way method comparison.

Run this AFTER the reviewer returns the completed grading sheet. It joins their
grades onto the hidden key and scores Section-only, Semantic-only and Hybrid
against human judgment — the labels the automated evaluation could not provide.

    python score_blind_eval.py                       # uses the default paths
    python score_blind_eval.py path/to/completed.csv

Each method is scored on its OWN top-10 ranking, drawn from the pooled set the
reviewer graded. Because every method's candidates were graded blind and by the
same person, the three are directly comparable.
"""
import math
import sys
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent / "data" / "blind_eval"
KEY = BASE / "_reveal_key_DO_NOT_SHARE.csv"
GRADED = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / "grading_sheet_BLIND_completed.csv"

METHODS = ["section", "semantic", "hybrid"]
LABELS = {"section": "Section-only", "semantic": "Semantic-only", "hybrid": "Hybrid"}
RELEVANT = 2          # grade >= 2 counts as relevant, matching the pipeline's threshold
K = 10


def ndcg(grades, k=K):
    g = list(grades)[:k]
    dcg = sum((2 ** x - 1) / math.log2(i + 2) for i, x in enumerate(g))
    idcg = sum((2 ** x - 1) / math.log2(i + 2) for i, x in enumerate(sorted(g, reverse=True)))
    return dcg / idcg if idcg > 0 else 0.0


def main():
    if not KEY.exists():
        sys.exit(f"Missing reveal key: {KEY}")
    if not GRADED.exists():
        sys.exit(
            f"Missing completed grades: {GRADED}\n"
            "Save the reviewer's returned sheet there, or pass its path as an argument."
        )

    key = pd.read_csv(KEY)
    graded = pd.read_csv(GRADED)

    if "RELEVANCE_GRADE" not in graded.columns:
        sys.exit("The completed sheet has no RELEVANCE_GRADE column.")

    df = key.merge(graded[["candidate_id", "RELEVANCE_GRADE"]], on="candidate_id", how="left")
    df["grade"] = pd.to_numeric(df["RELEVANCE_GRADE"], errors="coerce")

    missing = df["grade"].isna().sum()
    print(f"Graded {len(df) - missing}/{len(df)} candidates" + (f"  ({missing} still blank)" if missing else ""))
    bad = df["grade"].dropna()
    if not bad.between(0, 3).all():
        print("  WARNING: grades outside 0-3 found; they are excluded.")
        df.loc[~df["grade"].between(0, 3), "grade"] = pd.NA
    print("\nGrade distribution across the pooled set:")
    print(df["grade"].value_counts().sort_index().rename("candidates").to_string())

    # ---- score each method on its own ranking -------------------------------
    per_query = []
    for qn, q in df.groupby("query_no"):
        for m in METHODS:
            col = f"rank_{m}"
            ranked = q[q[col].notna()].sort_values(col)
            grades = ranked["grade"].dropna().tolist()
            if not grades:
                continue
            hits = [g >= RELEVANT for g in grades]
            rr = next((1 / i for i, h in enumerate(hits, 1) if h), 0.0)
            per_query.append({
                "query_no": qn, "method": m,
                "precision@10": sum(hits) / len(grades),
                "mrr": rr,
                "ndcg@10": ndcg(grades),
                "mean_grade": sum(grades) / len(grades),
                "n_graded": len(grades),
            })

    pq = pd.DataFrame(per_query)
    metrics = ["precision@10", "mrr", "ndcg@10", "mean_grade"]
    summary = pq.groupby("method")[metrics].mean().reindex(METHODS)
    summary.index = [LABELS[m] for m in summary.index]

    print("\n" + "=" * 64)
    print("HUMAN-GRADED RESULTS  (higher is better)")
    print("=" * 64)
    print(summary.round(4).to_string())

    best = summary["ndcg@10"].idxmax()
    print(f"\nBest by nDCG@10 against practitioner judgment: {best}")

    # ---- paired comparison, per query ---------------------------------------
    wide = pq.pivot(index="query_no", columns="method", values="ndcg@10")
    print("\nPer-query nDCG@10, head to head:")
    print(wide.rename(columns=LABELS).round(3).to_string())

    print("\nPairwise wins across the 10 queries:")
    for a, b in (("hybrid", "section"), ("hybrid", "semantic"), ("section", "semantic")):
        if a in wide and b in wide:
            d = (wide[a] - wide[b]).dropna()
            print(f"  {LABELS[a]:<14} vs {LABELS[b]:<14} "
                  f"wins {int((d > 0).sum())}, losses {int((d < 0).sum())}, ties {int((d == 0).sum())}"
                  f"   mean delta {d.mean():+.4f}")
    try:
        from scipy import stats
        print("\nWilcoxon signed-rank (two-sided) on per-query nDCG@10:")
        for a, b in (("hybrid", "section"), ("hybrid", "semantic"), ("section", "semantic")):
            d = (wide[a] - wide[b]).dropna()
            if len(d) >= 6 and d.abs().sum() > 0:
                st, p = stats.wilcoxon(wide[a].dropna(), wide[b].dropna())
                flag = "significant" if p < 0.05 else "not significant at n=10"
                print(f"  {LABELS[a]:<14} vs {LABELS[b]:<14} p={p:.4f}  ({flag})")
    except Exception as exc:
        print(f"\n(Wilcoxon skipped: {exc})")

    # ---- what only one method found ----------------------------------------
    print("\n" + "-" * 64)
    print("UNIQUE FINDS — candidates only one method retrieved")
    print("-" * 64)
    solo = df[df["found_by"].str.split("|").apply(len) == 1]
    tbl = solo.groupby("found_by")["grade"].agg(["count", "mean"])
    tbl.columns = ["candidates", "mean_grade"]
    tbl["relevant(>=2)"] = solo[solo["grade"] >= RELEVANT].groupby("found_by").size().reindex(tbl.index).fillna(0).astype(int)
    tbl["hit_rate"] = (tbl["relevant(>=2)"] / tbl["candidates"]).round(3)
    tbl.index = [LABELS.get(i, i) for i in tbl.index]
    print(tbl.round(3).to_string())
    print("\nThis is the table that answers whether semantic retrieval earns its place:")
    print("if its unique finds grade well, it is contributing cases statutory")
    print("matching alone would never surface.")

    out = BASE / "human_evaluation_results.csv"
    summary.to_csv(out)
    pq.to_csv(BASE / "human_evaluation_per_query.csv", index=False)
    print(f"\nWrote -> {out}")
    print(f"Wrote -> {BASE / 'human_evaluation_per_query.csv'}")


if __name__ == "__main__":
    main()
