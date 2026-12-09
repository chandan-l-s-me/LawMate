"""Score several returned grading sheets together: each grader, their consensus, and
how far they agree.

    python analyze_graders.py sheet1.xlsx sheet2.xlsx sheet3.xlsx
    python analyze_graders.py --round synthetic_round sheet1.xlsx sheet2.xlsx ...

Each variant is scored on its own top K against the pooled grades, as in
score_lawyer_eval.py. The combined grade of a pair is the mean of the graders' grades.
A pair counts as relevant when most graders gave it 2 or more (rule "majority"), or when
any grader did (rule "any"). K and the rule come from the round's analysis_config.json
when it has one ({"k": 3, "relevance": "any"}); otherwise K = 5 and "majority". Writes
results/RESULTS.md (inside the round's folder) and the per-FIR and per-pair tables beside
it. The variants scored are those present in the round's reveal key.
"""
from __future__ import annotations

import argparse
import itertools
import re
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import friedmanchisquare, spearmanr, wilcoxon
from sklearn.metrics import cohen_kappa_score

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "backend"))
from pipeline import BRIDGE, ROOT, parse_acts_and_sections, normalise_section  # noqa: E402

ALL_VARIANTS = {"A": "Sections only", "B": "Facts only", "C": "FIR sections + facts",
                "D": "LawMate (similar-FIR weighting + facts)", "E": "LawMate, FIR's sections withheld",
                # corpus4210 round: each method with some sections hidden, and the semantic/section ratio sweep
                # (R60 is D and R100 is B in that round; see corpus4210/PROTOCOL.md)
                "AH": "Sections only, some sections hidden", "BH": "Facts only, some sections hidden",
                "DH": "LawMate, some sections hidden",
                "R00": "LawMate, 0.0 semantic / 1.0 sections", "R20": "LawMate, 0.2 semantic / 0.8 sections",
                "R40": "LawMate, 0.4 semantic / 0.6 sections", "R50": "LawMate, 0.5 semantic / 0.5 sections",
                "R80": "LawMate, 0.8 semantic / 0.2 sections"}
VARIANTS = dict(ALL_VARIANTS)
K, REL, RULE = 5, 2, "majority"
NDCG, PREC = "nDCG@5", "P@5"
CUTS = [5, 3]  # K first; nDCG and P are also reported at the shallower cut-off
METRICS = ["nDCG@5", "nDCG@3", "P@5", "P@3", "MRR", "Mean grade"]
OUT = HERE / "results"


def dcg(gains):
    return sum((2 ** g - 1) / math.log2(i + 2) for i, g in enumerate(gains))


def per_fir(key: pd.DataFrame, grade: pd.Series, relevant: pd.Series) -> pd.DataFrame:
    k = key.assign(g=key["pair_id"].map(grade), rel=key["pair_id"].map(relevant))
    rows = []
    for fir, grp in k.groupby("fir_code"):
        best = sorted(grp["g"], reverse=True)
        for v in VARIANTS:
            ranked = grp[grp[f"rank_{v}"].notna()].sort_values(f"rank_{v}")
            top = ranked.head(K)
            rel = top["rel"].tolist()
            row = {"fir": fir, "category": grp["category"].iloc[0], "variant": v}
            for c in CUTS:
                ideal = dcg(best[:c])
                row[f"nDCG@{c}"] = dcg(ranked["g"].head(c)) / ideal if ideal else 0.0
                row[f"P@{c}"] = ranked["rel"].head(c).sum() / c
            row["MRR"] = next((1 / (i + 1) for i, x in enumerate(rel) if x), 0.0)
            row["Mean grade"] = top["g"].mean()
            rows.append(row)
    return pd.DataFrame(rows)


def summary(per: pd.DataFrame) -> pd.DataFrame:
    t = per.groupby("variant")[METRICS].mean().reindex(list(VARIANTS))
    t.index = [f"{v}. {VARIANTS[v]}" for v in t.index]
    return t


def fmt(v, digits: int = 3) -> str:
    if isinstance(v, (float, np.floating)):
        return f"{v:.1e}" if 0 < abs(v) < 0.001 else f"{v:.{digits}f}"
    return str(v)


def md(df: pd.DataFrame, digits: int = 3) -> str:
    cols = [df.index.name or ""] + [str(c) for c in df.columns]
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for i, row in zip(df.index, df.itertuples(index=False)):
        out.append("| " + " | ".join([str(i)] + [fmt(v, digits) for v in row]) + " |")
    return "\n".join(out)


def fleiss_kappa(table: np.ndarray) -> float:
    n = table.sum(axis=1)[0]
    p = table.sum(axis=0) / table.sum()
    P = ((table ** 2).sum(axis=1) - n) / (n * (n - 1))
    pe = (p ** 2).sum()
    return (P.mean() - pe) / (1 - pe)


def main():
    global VARIANTS, OUT, K, RULE, NDCG, PREC, CUTS, METRICS
    ap = argparse.ArgumentParser(description="Score returned grading sheets together.")
    ap.add_argument("--round", default=".", help="folder holding the round's reveal keys (default: this folder)")
    ap.add_argument("--k", type=int, help="rank cut-off (default: the round's config, else 5)")
    ap.add_argument("--relevance", choices=["majority", "any"], help="relevance rule (default: the round's config, else majority)")
    ap.add_argument("sheets", nargs="+")
    args = ap.parse_args()
    paths = args.sheets
    if len(paths) < 2:
        sys.exit(__doc__)
    rnd = (HERE / args.round).resolve()
    OUT = rnd / "results"
    cfg = json.loads((rnd / "analysis_config.json").read_text()) if (rnd / "analysis_config.json").exists() else {}
    K = args.k or cfg.get("k", 5)
    RULE = args.relevance or cfg.get("relevance", "majority")
    NDCG, PREC = f"nDCG@{K}", f"P@{K}"
    CUTS = [K] + [c for c in (3,) if c < K]
    METRICS = [f"nDCG@{c}" for c in CUTS] + [f"P@{c}" for c in CUTS] + ["MRR", "Mean grade"]
    names = [re.sub(r"(?i)lawmate|grading|graded|sheet|evaluated|filled|_+", " ", Path(p).stem).split() for p in paths]
    names = [" ".join(n).title() or f"Grader {i + 1}" for i, n in enumerate(names)]
    key = pd.read_csv(rnd / "_reveal_key_DO_NOT_SHARE.csv")
    VARIANTS = {v: label for v, label in ALL_VARIANTS.items() if f"rank_{v}" in key.columns}
    for v in VARIANTS:
        key[f"rank_{v}"] = pd.to_numeric(key[f"rank_{v}"], errors="coerce")

    A = pd.DataFrame({n: pd.read_excel(p, sheet_name="Part A - judgments").set_index("pair_id")["GRADE"]
                      for n, p in zip(names, paths)}).astype(float)
    has_bc = "Part B - similar FIRs" in pd.ExcelFile(paths[0]).sheet_names
    if has_bc:
        B = pd.DataFrame({n: pd.read_excel(p, sheet_name="Part B - similar FIRs").set_index("pair_id")["GRADE"]
                          for n, p in zip(names, paths)}).astype(float)
        C = pd.DataFrame({n: pd.read_excel(p, sheet_name="Part C - sections").set_index("item_id")["GRADE"].str.strip().str.lower().eq("yes")
                          for n, p in zip(names, paths)})
    A = A.loc[key["pair_id"]]
    missing = int(A.isna().sum().sum())
    OUT.mkdir(exist_ok=True)
    rep = ["# Evaluation results: retrieved judgments for Kannada FIRs\n",
           f"Graders: {', '.join(names)}. {len(A)} FIR–judgment pairs over {key['fir_code'].nunique()} FIRs; "
           f"{missing} missing grades.\n"]

    # Grade distributions
    dist = pd.DataFrame({n: A[n].value_counts().reindex([0, 1, 2, 3], fill_value=0) for n in names}).T
    dist["Mean"] = A.mean()
    dist.index.name = "Grader"
    rep += ["## 1. How each grader used the scale\n", md(dist.astype({0: int, 1: int, 2: int, 3: int}), 2), ""]

    # Agreement
    pair_rows = []
    for a, b in itertools.combinations(names, 2):
        pair_rows.append({"Pair": f"{a} / {b}",
                          "Weighted kappa": cohen_kappa_score(A[a], A[b], weights="quadratic"),
                          "Spearman": spearmanr(A[a], A[b]).statistic,
                          "Exact agreement": (A[a] == A[b]).mean(),
                          "Relevant/not agreement": ((A[a] >= REL) == (A[b] >= REL)).mean()})
    agree = pd.DataFrame(pair_rows).set_index("Pair")
    rel_tab = np.stack([(A >= REL).sum(axis=1), (A < REL).sum(axis=1)], axis=1)
    fk = fleiss_kappa(rel_tab)
    rep += ["## 2. Agreement between graders\n", md(agree), "",
            f"Fleiss' kappa on relevant (2–3) versus not relevant (0–1), all graders: **{fk:.3f}**.\n"]

    # Per grader and consensus
    tables, pers = {}, {}
    for n in names:
        pers[n] = per_fir(key, A[n], A[n] >= REL)
        tables[n] = summary(pers[n])
    cons_grade = A.mean(axis=1)
    cons_rel = (A >= REL).any(axis=1) if RULE == "any" else (A >= REL).sum(axis=1) > len(names) / 2
    pers["Consensus"] = per_fir(key, cons_grade, cons_rel)
    tables["Consensus"] = summary(pers["Consensus"])
    rep += ["## 3. Results by variant\n",
            f"Each variant is scored on its own top {K}; nDCG@k and P@k use its top k. nDCG@k uses the best k graded "
            "judgments for the FIR as the ideal, so a variant loses credit for good judgments that another variant found. "
            "Relevant means grade 2 or 3. For the consensus, the grade is the mean of the graders and a "
            + ("judgment is relevant when any grader gave it 2 or more.\n" if RULE == "any"
               else "judgment is relevant when most graders gave it 2 or more.\n"),
            ("### All graders combined (relevant if any grader gave 2 or 3)\n" if RULE == "any"
             else "### Consensus of all graders\n"), md(tables["Consensus"]), ""]
    for n in names:
        rep += [f"### {n}\n", md(tables[n]), ""]
    for c in CUTS:
        best = pd.DataFrame({n: t[f"nDCG@{c}"] for n, t in tables.items()})
        best.index = list(VARIANTS)
        rep += [f"### nDCG@{c} at a glance\n", md(best), ""]

    # Significance
    rep.append(f"## 4. Statistical tests (consensus, per-FIR nDCG, n = {key['fir_code'].nunique()})\n")
    ref = "D" if "D" in VARIANTS else list(VARIANTS)[-1]
    for c in CUTS:
        metric = f"nDCG@{c}"
        rep.append(f"### {metric}\n")
        wide = pers["Consensus"].pivot(index="fir", columns="variant", values=metric)
        if len(VARIANTS) >= 3:
            fr = friedmanchisquare(*[wide[v] for v in VARIANTS])
            rep.append(f"Friedman test across the {len(VARIANTS)} variants: chi² = {fr.statistic:.2f}, p = {fr.pvalue:.4f}.\n")
        sig_rows = []
        for a, b in itertools.combinations(VARIANTS, 2):
            d = wide[b] - wide[a]
            p = wilcoxon(wide[a], wide[b]).pvalue if (d != 0).any() else 1.0
            sig_rows.append({"Comparison": f"{b} vs {a}", "Mean difference": d.mean(),
                             "FIRs where first is better": int((d > 0).sum()), "FIRs where second is better": int((d < 0).sum()),
                             "Ties": int((d == 0).sum()), "Wilcoxon p": p, "Holm-adjusted p": np.nan})
        sig = pd.DataFrame(sig_rows).set_index("Comparison")
        order = sig["Wilcoxon p"].sort_values().index
        m = len(order)
        running = 0.0
        for i, idx in enumerate(order):
            running = max(running, min(1.0, (m - i) * sig.loc[idx, "Wilcoxon p"]))
            sig.loc[idx, "Holm-adjusted p"] = running
        rep += [md(sig), ""]
        per_grader_p = []
        for n in names:
            w = pers[n].pivot(index="fir", columns="variant", values=metric)
            per_grader_p.append({"Grader": n, **{f"{ref} vs {v}": wilcoxon(w[ref], w[v]).pvalue if (w[ref] != w[v]).any() else 1.0
                                                 for v in VARIANTS if v != ref}})
        rep += [f"Per grader, Wilcoxon p on {metric} for {ref} ({VARIANTS[ref]}) against each other variant:\n",
                md(pd.DataFrame(per_grader_p).set_index("Grader")), ""]

    # By offence type
    for i, c in enumerate(CUTS):
        metric = f"nDCG@{c}"
        cat = pers["Consensus"].pivot_table(index="category", columns="variant", values=metric, aggfunc="mean")
        cat = cat[list(VARIANTS)]
        cat["Best"] = cat[list(VARIANTS)].idxmax(axis=1)
        cat["FIRs"] = pers["Consensus"].groupby("category")["fir"].nunique()
        cat.index.name = "Offence type"
        rep += [f"## 5. Consensus nDCG by offence type\n" if i == 0 else "", f"### {metric}\n", md(cat), ""]

    # Unique finds
    k2 = key.assign(cg=key["pair_id"].map(cons_grade), cr=key["pair_id"].map(cons_rel))
    uniq = []
    for v in VARIANTS:
        only = k2[k2["found_by"] == v]
        found = k2[k2[f"rank_{v}"].notna()]
        uniq.append({"Variant": f"{v}. {VARIANTS[v]}", "Judgments found": len(found),
                     "Relevant by consensus": int(found["cr"].sum()),
                     "Found only by this variant": len(only), "Of those, relevant": int(only["cr"].sum())})
    rep += ["## 6. What each variant found\n", md(pd.DataFrame(uniq).set_index("Variant")), ""]

    # Automated measure versus graders
    meta = pd.read_json(BRIDGE / "case_meta.json")
    jsecs = dict(zip(meta["doc_id"].astype(str), [{normalise_section(str(s)) for s in r} for r in meta["sections"]]))
    if "fir_sections" in key.columns:
        own = {f: set(str(s).split()) if pd.notna(s) else set() for f, s in zip(key["fir_id"], key["fir_sections"])}
    else:
        test = pd.read_csv(ROOT / "fir_retrieval" / "fir_retrieval" / "data" / "test.csv").set_index("fir_id")
        own = {f: parse_acts_and_sections(test.loc[f, "acts_and_sections"])[1] for f in key["fir_id"].unique()}
    jac = [len(own[f] & jsecs.get(str(d), set())) / max(len(own[f] | jsecs.get(str(d), set())), 1)
           for f, d in zip(key["fir_id"], key["doc_id"])]
    k2["jaccard"] = jac
    auto_rel = k2["jaccard"] >= 0.3
    rho = spearmanr(k2["jaccard"], k2["cg"]).statistic
    rep += ["## 7. The automated section-overlap measure against the graders\n",
            f"Section Jaccard between the FIR and the judgment against the consensus grade: Spearman {rho:.3f}. "
            f"Treating Jaccard ≥ 0.3 as relevant agrees with the consensus on {(auto_rel == k2['cr']).mean():.0%} of "
            f"pairs; of the pairs it calls relevant, {k2.loc[auto_rel, 'cr'].mean():.0%} are relevant by consensus, "
            f"and it finds {k2.loc[k2['cr'], 'jaccard'].ge(0.3).mean():.0%} of the consensus-relevant pairs.\n"]

    # Parts B and C
    if has_bc:
        rep += parts_bc_report(B, C, names, rnd)
    write_outputs(rep, pers, k2, A, names)


def parts_bc_report(B, C, names, rnd) -> list[str]:
    rep = []
    cb = B.mean(axis=1)
    bt = pd.DataFrame({n: [B[n].mean(), (B[n] >= 1).mean(), (B[n] == 2).mean()] for n in names},
                      index=["Mean grade (of 2)", "Related or better", "Same kind of incident"]).T
    bt.loc["Consensus"] = [cb.mean(), ((B >= 1).sum(axis=1) > len(names) / 2).mean(), ((B == 2).sum(axis=1) > len(names) / 2).mean()]
    bt.index.name = "Grader"
    keyb = pd.read_csv(rnd / "_reveal_key_similar_firs.csv").set_index("pair_id")
    by_rank = cb.groupby(keyb.loc[cb.index, "rank"]).mean()
    rep += ["## 8. Similar FIRs (Part B)\n", md(bt), "",
            "Consensus mean grade by similarity rank: " + ", ".join(f"rank {int(r)} {g:.2f}" for r, g in by_rank.items()) + ".\n"]
    ct = pd.DataFrame({"Judged worth considering": C.mean()})
    ct.loc["Majority of graders"] = (C.sum(axis=1) > len(names) / 2).mean()
    ct.index.name = "Grader"
    rep += ["## 9. Sections suggested from similar FIRs (Part C)\n", md(ct), "",
            f"All graders agree on {(C.nunique(axis=1) == 1).mean():.0%} of the {len(C)} suggestions.\n"]
    return rep


def write_outputs(rep, pers, k2, A, names):
    (OUT / "RESULTS.md").write_text("\n".join(rep))
    pd.concat({n: p for n, p in pers.items()}, names=["grader"]).to_csv(OUT / "per_fir_scores.csv")
    k2.assign(**{f"grade_{n}": k2["pair_id"].map(A[n]) for n in names}).to_csv(OUT / "per_pair_grades.csv", index=False)
    print("\n".join(rep))


if __name__ == "__main__":
    main()
