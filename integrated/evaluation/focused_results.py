"""One claim, both evaluation rounds: LawMate retrieves useful judgments for an FIR
whose sections are not given, and does better than searching on facts alone.

    python focused_results.py

Compares, per FIR, two systems that see no stated sections:
  Facts only            narrative similarity alone (variant B)
  LawMate, no sections  sections inferred from the 5 similar FIRs + narrative (variant E)

Round 1 (30 real held-out FIRs, 3 graders) graded B directly; E's judgments are looked up
in the same graded pool, and any judgment nobody graded counts as grade 0, so E's round-1
scores are lower bounds. Round 2 (30 synthetic FIRs, 2 graders) graded both directly.

Relevance is reported at two thresholds: strict, grade 2 or more from most graders (the
evaluation's definition), and lenient, grade 1 or more. nDCG uses the grades themselves.
Writes results_focused/FOCUSED_RESULTS.md and per-FIR tables.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import pandas as pd
from scipy.stats import wilcoxon

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "backend"))

K = 5
OUT = HERE / "results_focused"


def dcg(gains):
    return sum((2 ** g - 1) / math.log2(i + 2) for i, g in enumerate(gains))


def score(ranked: list[str], grades: pd.DataFrame, graders: list[str], ideal: float) -> dict:
    """grades: one row per graded doc_id of this FIR, a column per grader."""
    g = grades.reindex(ranked)                       # ungraded -> NaN -> grade 0
    cons = g[graders].mean(axis=1).fillna(0.0).tolist()[:K]
    half = len(graders) / 2
    strict = [(row >= 2).sum() > half for _, row in g[graders].fillna(0).iterrows()][:K]
    lenient = [(row >= 1).sum() > half for _, row in g[graders].fillna(0).iterrows()][:K]
    def mrr(rel):
        return next((1 / (i + 1) for i, x in enumerate(rel) if x), 0.0)
    return {"nDCG@5": dcg(cons) / ideal if ideal else 0.0, "P@5 strict": sum(strict) / K, "MRR strict": mrr(strict),
            "P@5 lenient": sum(lenient) / K, "MRR lenient": mrr(lenient), "Hit@5 lenient": float(any(lenient)),
            "Mean grade": sum(cons) / len(cons) if cons else 0.0, "graded": int(g[graders[0]].notna().sum()),
            "slots": len(ranked)}


def round_scores(pairs: pd.DataFrame, graders: list[str], ranked_e: dict, ranked_b: dict) -> pd.DataFrame:
    rows = []
    for fir, grp in pairs.groupby("fir_code"):
        g = grp.set_index("doc_id")[graders]
        ideal = dcg(sorted(g.mean(axis=1), reverse=True)[:K])
        for name, ranked in (("Facts only", ranked_b[fir]), ("LawMate, no sections", ranked_e[fir])):
            rows.append({"fir": fir, "system": name, **score(ranked, g, graders, ideal)})
    return pd.DataFrame(rows)


def ranks_from_key(key: pd.DataFrame, v: str) -> dict:
    out = {}
    for fir, grp in key.groupby("fir_code"):
        top = grp[pd.to_numeric(grp[f"rank_{v}"], errors="coerce").notna()]
        top = top.assign(r=pd.to_numeric(top[f"rank_{v}"])).sort_values("r")
        out[fir] = top["doc_id"].astype(str).tolist()[:K]
    return out


def round1_e_ranks(key: pd.DataFrame) -> dict:
    from build_lawyer_packet import ALPHA, FIR_K, Variants
    from pipeline import ROOT, IntegratedPipeline
    test = pd.read_csv(ROOT / "fir_retrieval" / "fir_retrieval" / "data" / "test.csv").set_index("fir_id")
    eng = IntegratedPipeline()
    var = Variants(eng)
    out = {}
    for fir, fir_id in key.drop_duplicates("fir_code")[["fir_code", "fir_id"]].itertuples(index=False):
        text = str(test.loc[fir_id, "kannada_text"])
        inferred = eng.weight_sections(eng.similar_firs(text, FIR_K))
        out[fir] = var._top(eng.similar_cases(inferred, text, 40, ALPHA))
    return out


def summarise(per: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    metrics = ["nDCG@5", "P@5 strict", "MRR strict", "P@5 lenient", "MRR lenient", "Hit@5 lenient", "Mean grade"]
    t = per.groupby("system")[metrics].mean().loc[["Facts only", "LawMate, no sections"]]
    w = per.pivot(index="fir", columns="system", values="nDCG@5")
    d = w["LawMate, no sections"] - w["Facts only"]
    p = wilcoxon(w["LawMate, no sections"], w["Facts only"]).pvalue
    notes = [f"LawMate better on {int((d > 0).sum())} of {len(d)} FIRs, worse on {int((d < 0).sum())}, tied on {int((d == 0).sum())}",
             f"nDCG@5 {t.loc['LawMate, no sections', 'nDCG@5'] / max(t.loc['Facts only', 'nDCG@5'], 1e-9):.1f}× facts only; "
             f"Wilcoxon signed-rank p = {p:.2g}"]
    return t, notes


def md(t: pd.DataFrame) -> str:
    cols = ["System"] + list(t.columns)
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for i, r in t.iterrows():
        lines.append("| " + " | ".join([i] + [f"{v:.3f}" for v in r]) + " |")
    return "\n".join(lines)


def main():
    OUT.mkdir(exist_ok=True)
    report = ["# LawMate without stated sections versus facts-only search\n"]

    key1 = pd.read_csv(HERE / "_reveal_key_DO_NOT_SHARE.csv")
    pairs1 = pd.read_csv(HERE / "results" / "per_pair_grades.csv")
    g1 = [c for c in pairs1.columns if c.startswith("grade_")]
    pairs1["doc_id"] = pairs1["doc_id"].astype(str)
    per1 = round_scores(pairs1, g1, round1_e_ranks(key1), ranks_from_key(key1, "B"))
    cov = per1[per1["system"] == "LawMate, no sections"]
    t1, n1 = summarise(per1)

    key2 = pd.read_csv(HERE / "synthetic_round" / "_reveal_key_DO_NOT_SHARE.csv")
    pairs2 = pd.read_csv(HERE / "synthetic_round" / "results" / "per_pair_grades.csv")
    g2 = [c for c in pairs2.columns if c.startswith("grade_")]
    pairs2["doc_id"] = pairs2["doc_id"].astype(str)
    per2 = round_scores(pairs2, g2, ranks_from_key(key2, "E"), ranks_from_key(key2, "B"))
    t2, n2 = summarise(per2)

    report += [f"## Round 1: 30 real held-out FIRs, {len(g1)} graders\n", md(t1), "",
               *[f"- {n}" for n in n1],
               f"- LawMate's scores are lower bounds: {cov['graded'].sum()} of {cov['slots'].sum()} of its top-5 judgments "
               "were in the graded pool; the rest count as grade 0.", "",
               f"## Round 2: 30 synthetic FIRs written for the test, {len(g2)} graders\n", md(t2), "",
               *[f"- {n}" for n in n2], "",
               "Strict: relevant when most graders gave grade 2 or 3 (the evaluation's definition). Lenient: grade 1 or more.",
               "nDCG@5 uses the graders' mean grade, with the best five graded judgments for the FIR as the ideal.\n"]
    both = pd.concat([per1.assign(round=1), per2.assign(round=2)])
    both["fir"] = both["round"].astype(str) + "-" + both["fir"]
    tb, nb = summarise(both)
    report += ["## Both rounds pooled: 60 FIRs\n", md(tb), "", *[f"- {n}" for n in nb], ""]
    (OUT / "FOCUSED_RESULTS.md").write_text("\n".join(report))
    per1.assign(round=1).pipe(lambda a: pd.concat([a, per2.assign(round=2)])).to_csv(OUT / "focused_per_fir.csv", index=False)
    print("\n".join(report))


if __name__ == "__main__":
    main()
