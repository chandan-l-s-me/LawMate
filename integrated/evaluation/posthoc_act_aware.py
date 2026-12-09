"""Post-hoc analysis, NOT part of the declared corpus4210 protocol.

    python posthoc_act_aware.py          (from integrated/evaluation)

Runs LawMate with act-aware section matching (pipeline.run(..., act_aware=True)) at several
semantic weights and scores each top 5 against the grades already returned for the
corpus4210 round (both parts, 558 pairs). Nothing is regraded. A retrieved pair that was
never graded is counted as not relevant and as grade 0, so P@5 and nDCG@5 are lower
bounds; the upper bound counts every such pair as relevant. Relevance and gain follow the
round's rule: relevant when any grader gave 2 or 3, gain = mean grade, ideal = best 5
graded judgments for the FIR over all 558 pairs.

The change and the weights were chosen after the grades were seen, on these same 30 FIRs.
Writes corpus4210/posthoc_act_aware/RESULTS.md, per_fir.csv and pairs_to_grade.csv.
"""
import math
from pathlib import Path

import numpy as np
import pandas as pd

import build_lawyer_packet as bp

HERE = Path(__file__).resolve().parent
ROUND = HERE / "corpus4210"
OUT = ROUND / "posthoc_act_aware"
WEIGHTS = [0.4, 0.45, 0.5, 0.55, 0.6]


def dcg(g):
    return sum((2 ** v - 1) / math.log2(i + 2) for i, v in enumerate(g))


def table(df):
    out = ["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)]
    out += ["| " + " | ".join(f"{v:.3f}" if isinstance(v, float) else str(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join(out)


def main():
    OUT.mkdir(exist_ok=True)
    g = pd.concat([pd.read_csv(ROUND / p / "results" / "per_pair_grades.csv")
                   for p in ("part1_methods", "part2_ratios")]).drop_duplicates("pair_id")
    graders = [c for c in g.columns if c.startswith("grade_")]
    gain = {(r.fir_code, r.doc_id): v for r, v in zip(g.itertuples(), g[graders].mean(axis=1))}
    rel = {(r.fir_code, r.doc_id): v for r, v in zip(g.itertuples(), (g[graders] >= 2).any(axis=1))}
    q = pd.read_csv(ROUND / "queries_input.csv")
    eng = bp.IntegratedPipeline()
    var = bp.Variants(eng)
    systems = [("LawMate as graded", a, False) for a in WEIGHTS] + [("LawMate act-aware", a, True) for a in WEIGHTS]
    rows, todo = [], []
    for r in q.itertuples():
        pool = sorted((v for (f, _), v in gain.items() if f == r.fir_code), reverse=True)
        for name, a, aware in systems:
            top = var._top(eng.run(str(r.kannada_text), str(r.acts_and_sections), bp.FIR_K, 40, a, act_aware=aware)["cases"])
            miss = [d for d in top if (r.fir_code, d) not in gain]
            todo += [{"fir_code": r.fir_code, "doc_id": d, "system": f"{name} {a}"} for d in miss]
            hits = sum(rel.get((r.fir_code, d), False) for d in top)
            rows.append({"fir": r.fir_code, "offence_type": r.offence_type, "system": name, "semantic_weight": a,
                         "nDCG@5_lower": dcg([gain.get((r.fir_code, d), 0) for d in top]) / dcg(pool[:5]),
                         "P@5_lower": hits / 5, "P@5_upper": (hits + len(miss)) / 5, "ungraded": len(miss)})
    per = pd.DataFrame(rows)
    per.to_csv(OUT / "per_fir.csv", index=False)
    t = pd.DataFrame(todo)
    (t.groupby(["fir_code", "doc_id"])["system"].agg("; ".join).reset_index() if len(t) else t).to_csv(OUT / "pairs_to_grade.csv", index=False)
    s = per.groupby(["system", "semantic_weight"], sort=False).agg(
        **{"P@5 lower": ("P@5_lower", "mean"), "P@5 upper": ("P@5_upper", "mean"),
           "nDCG@5 lower": ("nDCG@5_lower", "mean"), "Ungraded pairs (of 150)": ("ungraded", "sum")}).round(3)
    cat = per[per.system == "LawMate act-aware"].pivot_table(index="offence_type", columns="semantic_weight", values="P@5_lower").round(3)
    md = ["# Post-hoc: LawMate with act-aware section matching", "", __doc__.split("\n\n", 2)[2].split("Writes")[0].strip(), "",
          table(s.reset_index()), "", "## Act-aware P@5 (lower bound) by offence type", "", table(cat.reset_index()), ""]
    (OUT / "RESULTS.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
