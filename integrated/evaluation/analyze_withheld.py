"""Provisional score for LawMate when the FIR's sections are withheld, from grades
already collected.

    python analyze_withheld.py

Runs two extra variants on the same 30 FIRs:
  E      sections withheld entirely: only sections inferred from the 5 similar FIRs,
         plus the narrative
  E-app  what the app does when the FIR has no Act & Section field: sections written in
         the narrative itself, if any, plus the inferred ones, plus the narrative
Their top-5 judgments are looked up in the graded pool (results/per_pair_grades.csv,
from analyze_graders.py). A judgment nobody graded counts as not relevant, so the
scores are lower bounds; the share of top-5 slots already graded is reported with them.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import pandas as pd
from scipy.stats import wilcoxon

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "backend"))
from build_lawyer_packet import ALPHA, DEPTH, FIR_K, Variants  # noqa: E402
from pipeline import ROOT, IntegratedPipeline, WeightedSection  # noqa: E402

K, REL = 5, 2


def dcg(gains):
    return sum((2 ** g - 1) / math.log2(i + 2) for i, g in enumerate(gains))


def main():
    pairs = pd.read_csv(HERE / "results" / "per_pair_grades.csv")
    graders = [c for c in pairs.columns if c.startswith("grade_")]
    pairs["doc_id"] = pairs["doc_id"].astype(str)
    test = pd.read_csv(ROOT / "fir_retrieval" / "fir_retrieval" / "data" / "test.csv").set_index("fir_id")

    eng = IntegratedPipeline()
    var = Variants(eng)
    rows, coverage = [], []
    for fir_code, grp in pairs.groupby("fir_code"):
        fir_id = grp["fir_id"].iloc[0]
        text = str(test.loc[fir_id, "kannada_text"])
        firs = eng.similar_firs(text, FIR_K)

        inferred = eng.weight_sections(firs)
        e = var._top(eng.similar_cases(inferred, text, 40, ALPHA))

        app = eng.run(text, None, FIR_K, 40, ALPHA)
        e_app = var._top(app["cases"])
        mined = app["extracted"]["sections"]

        lookup = grp.set_index("doc_id")
        ideal = {g: dcg(sorted(grp[g], reverse=True)[:K]) for g in graders + ["cg"]}
        for name, ranked in (("E", e), ("E-app", e_app)):
            known = [d for d in ranked if d in lookup.index]
            coverage.append({"variant": name, "fir": fir_code, "graded": len(known), "slots": len(ranked),
                             "sections_in_narrative": " ".join(mined) if name == "E-app" else ""})
            for g in graders + ["cg"]:
                gains = [float(lookup.loc[d, g]) if d in lookup.index else 0.0 for d in ranked][:K]
                rel = [(lookup.loc[d, "cr"] if g == "cg" else lookup.loc[d, g] >= REL) if d in lookup.index else False
                       for d in ranked][:K]
                rows.append({"variant": name, "fir": fir_code, "category": grp["category"].iloc[0], "grader": g,
                             "nDCG@5": dcg(gains) / ideal[g] if ideal[g] else 0.0, "P@5": sum(map(bool, rel)) / K,
                             "MRR": next((1 / (i + 1) for i, x in enumerate(rel) if x), 0.0),
                             "Mean grade": sum(gains) / len(gains) if gains else 0.0})
        print(f"{fir_code}: E graded {coverage[-2]['graded']}/5, E-app {coverage[-1]['graded']}/5, "
              f"sections in narrative: {' '.join(mined) or 'none'}")

    new = pd.DataFrame(rows)
    cov = pd.DataFrame(coverage)
    old = pd.read_csv(HERE / "results" / "per_fir_scores.csv")
    old = old[old["grader"] == "Consensus"]
    cons = new[new["grader"] == "cg"]

    lines = ["# Sections withheld: provisional scores\n",
             "Scored against the grades already collected. A judgment nobody graded counts as not relevant, "
             "so E and E-app are lower bounds.\n", "## Coverage\n",
             "| Variant | Top-5 slots already graded | FIRs fully graded |", "|---|---|---|"]
    for v, c in cov.groupby("variant"):
        lines.append(f"| {v} | {c['graded'].sum()}/{c['slots'].sum()} ({c['graded'].sum() / c['slots'].sum():.0%}) | "
                     f"{int((c['graded'] == c['slots']).sum())}/30 |")
    mined = cov[(cov["variant"] == "E-app") & (cov["sections_in_narrative"] != "")]
    lines.append(f"\nFor E-app, {len(mined)} of 30 narratives name a section themselves.\n")

    lines += ["## Consensus scores beside the earlier variants\n", "| Variant | nDCG@5 | P@5 | MRR | Mean grade |", "|---|---|---|---|---|"]
    names = {"A": "A. Sections only (sections given)", "B": "B. Facts only", "C": "C. FIR sections + facts (sections given)",
             "D": "D. LawMate (sections given)"}
    for v, label in names.items():
        t = old[old["variant"] == v][["nDCG@5", "P@5", "MRR", "Mean grade"]].mean()
        lines.append(f"| {label} | {t['nDCG@5']:.3f} | {t['P@5']:.3f} | {t['MRR']:.3f} | {t['Mean grade']:.3f} |")
    for v, label in (("E", "E. LawMate, sections withheld (lower bound)"), ("E-app", "E-app. LawMate, no Act & Section field (lower bound)")):
        t = cons[cons["variant"] == v][["nDCG@5", "P@5", "MRR", "Mean grade"]].mean()
        lines.append(f"| {label} | {t['nDCG@5']:.3f} | {t['P@5']:.3f} | {t['MRR']:.3f} | {t['Mean grade']:.3f} |")

    lines += ["", "## Tests on per-FIR consensus nDCG@5 (n = 30)\n"]
    wide_old = old.pivot(index="fir", columns="variant", values="nDCG@5")
    for v in ("E", "E-app"):
        e = cons[cons["variant"] == v].set_index("fir")["nDCG@5"]
        for other in ("B", "D"):
            d = e - wide_old[other]
            p = wilcoxon(e, wide_old[other]).pvalue if (d != 0).any() else 1.0
            lines.append(f"- {v} vs {other}: mean difference {d.mean():+.3f}, {v} better on {int((d > 0).sum())} FIRs, "
                         f"worse on {int((d < 0).sum())}, p = {p:.4f}")
    lines += ["", "## Per grader, nDCG@5\n", "| Variant | " + " | ".join(g.replace("grade_", "") for g in graders) + " |",
              "|---|" + "---|" * len(graders)]
    for v in ("E", "E-app"):
        sub = new[new["variant"] == v]
        lines.append(f"| {v} | " + " | ".join(f"{sub[sub['grader'] == g]['nDCG@5'].mean():.3f}" for g in graders) + " |")
    by_cat = cons.pivot_table(index="category", columns="variant", values="nDCG@5", aggfunc="mean")
    by_cat = by_cat.join(old.pivot_table(index="category", columns="variant", values="nDCG@5", aggfunc="mean")[["B", "D"]])
    lines += ["", "## Consensus nDCG@5 by offence type\n", "| Offence type | E | E-app | B | D |", "|---|---|---|---|---|"]
    for cat, r in by_cat.iterrows():
        lines.append(f"| {cat} | {r['E']:.3f} | {r['E-app']:.3f} | {r['B']:.3f} | {r['D']:.3f} |")

    (HERE / "results" / "WITHHELD.md").write_text("\n".join(lines) + "\n")
    new.to_csv(HERE / "results" / "withheld_per_fir.csv", index=False)
    cov.to_csv(HERE / "results" / "withheld_coverage.csv", index=False)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
