"""Build a blind evaluation packet for a given set of FIRs, using the same format as
build_lawyer_packet.py.

    python build_query_packet.py queries.csv out_dir [--fir-note "..."]

Unlike build_lawyer_packet.py, it does not select FIRs: every row of queries.csv (which
needs fir_id, kannada_text and acts_and_sections; police_station, district, date and
crime_no are shown when present) becomes a query. It also pools a fifth variant:

  E  LawMate with the FIR's sections withheld: only sections inferred from the similar
     FIRs, plus the narrative

so that the sections-withheld setting is graded directly. Writes into out_dir:

  lawyer_packet/                     the booklet, the full-text appendix, the grading sheet
  _reveal_key_DO_NOT_SHARE.csv       which variant found which candidate
  _reveal_key_similar_firs.csv       which FIR each Part B row is
  queries.csv                        the queries with their codes and stated sections
"""
from __future__ import annotations

import argparse
import random
import re
from pathlib import Path

import pandas as pd

import build_lawyer_packet as bp
from build_lawyer_packet import ALPHA, DEPTH, FIR_K, SEED, HERE, rp

VARIANTS = dict(bp.VARIANTS, E="LawMate with the FIR's sections withheld")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("queries")
    ap.add_argument("out_dir")
    ap.add_argument("--fir-note", default="Kannada FIRs")
    ap.add_argument("--variants", default="ABCDE", help="which variants to pool, e.g. BE")
    ap.add_argument("--part-a-only", action="store_true", help="judgments only: no similar-FIR or section tasks")
    args = ap.parse_args()
    out = Path(args.out_dir).resolve()
    variants_used = {v: VARIANTS[v] for v in args.variants}
    packet = out / "lawyer_packet"
    packet.mkdir(parents=True, exist_ok=True)

    q = pd.read_csv(args.queries).fillna("")
    eng = bp.IntegratedPipeline()
    variants = bp.Variants(eng)
    titles = dict(re.findall(r'"(\w+)":\s*"([^"]+)"', (HERE.parent / "frontend" / "src" / "ipc.js").read_text()))

    firs = []
    for i, r in q.iterrows():
        text, acts = str(r["kannada_text"]), str(r["acts_and_sections"])
        res = variants.run(text, acts)
        inferred = eng.weight_sections(eng.similar_firs(text, FIR_K))
        res["E"] = variants._top(eng.similar_cases(inferred, text, 40, ALPHA))
        own = set(res["own"])
        suggested = [w["section"] for w in res["weighted"]
                     if w["section"] not in own and len([x for x in w["from_firs"] if x != "query FIR"]) >= 2]
        similar = [{"fir_id": s["fir_id"], "sections": s["sections"],
                    "narrative": str(eng.fir_meta.iloc[s["row"]]["kannada_text"])} for s in res["similar_firs"]]
        crime = str(r.get("crime_no", "")) or str(r["fir_id"]).rsplit("PS", 1)[-1]
        firs.append({"code": f"F{i + 1:02d}", "fir_id": r["fir_id"], "category": f"Crime No. {crime}",
                     "offence_type": bp.category(own) or "Other / none stated", "own": res["own"],
                     "station": str(r.get("police_station", "")), "district": str(r.get("district", "")),
                     "date": str(r.get("date", "")), "acts_text": acts, "narrative": text,
                     "ranked": {v: res[v] for v in variants_used}, "similar": similar, "suggested": suggested})
        pool = {d for v in variants_used for d in res[v]}
        print(f"  {firs[-1]['code']} {r['fir_id']:<42} sections {' '.join(res['own']) or '-':<28} pool {len(pool)}")

    rng = random.Random(SEED)
    docs = sorted({d for f in firs for v in variants_used for d in f["ranked"][v]})
    rng.shuffle(docs)
    code_of = {d: f"J-{i + 1:03d}" for i, d in enumerate(docs)}
    codes = sorted((c, d) for d, c in code_of.items())

    cand = {}
    for code, doc_id in codes:
        full = eng.case_text.get(doc_id, "")
        m = eng.case_meta.iloc[eng._case_pos[doc_id]]
        kind = bp.classify(full, str(m["title"]))
        passage = bp.excerpt(full, str(m["title"]), limit=1600)
        cand[code] = {
            "title": rp.display_title({"title": str(m["title"]), "kind": kind, "excerpt": passage}),
            "kind_label": {"reported": "Reported judgment"}.get(kind, "Judgment"),
            "sections": ", ".join(map(str, list(m["sections"])[:14])) + (" …" if len(m["sections"]) > 14 else ""),
            "acts": "; ".join(list(m["acts"])[:4]),
            "passage": passage,
        }

    key_rows = []
    for f in firs:
        pool = sorted({d for v in variants_used for d in f["ranked"][v]})
        rng.shuffle(pool)
        f["candidates"] = [code_of[d] for d in pool]
        for d in pool:
            ranks = {v: (f["ranked"][v].index(d) + 1 if d in f["ranked"][v] else "") for v in variants_used}
            key_rows.append({"pair_id": f"{f['code']}-{code_of[d]}", "fir_code": f["code"], "fir_id": f["fir_id"],
                             "category": f["offence_type"], "fir_sections": " ".join(f["own"]),
                             "judgment_code": code_of[d], "doc_id": d,
                             **{f"rank_{v}": ranks[v] for v in variants_used},
                             "found_by": "|".join(v for v in variants_used if ranks[v] != "")})

    print("building full-text appendix …")
    appendix, pages = bp.build_appendix(codes, eng, titles)
    (packet / "LawMate_Judgments_Full_Text.pdf").write_bytes(appendix)
    a_rows = [[k["pair_id"], k["fir_code"], k["judgment_code"], cand[k["judgment_code"]]["title"],
               pages[k["judgment_code"]], None, None] for k in key_rows]
    b_rows = [[f"{f['code']}-S{j}", f["code"], s["fir_id"], ", ".join(s["sections"]), None, None]
              for f in firs for j, s in enumerate(f["similar"], 1)]
    c_rows = [[f"{f['code']}-C{j}", f["code"], s, titles.get(s, ""), None, None]
              for f in firs for j, s in enumerate(f["suggested"], 1)]
    if args.part_a_only:
        b_rows, c_rows = [], []
    print("building booklet …")
    (packet / "LawMate_Evaluation_Booklet.pdf").write_bytes(
        bp.build_booklet(firs, cand, pages, titles, len(a_rows), len(b_rows), len(c_rows), fir_note=args.fir_note))
    bp.write_sheet(packet / "LawMate_Grading_Sheet.xlsx", a_rows, b_rows, c_rows)

    pd.DataFrame(key_rows).to_csv(out / "_reveal_key_DO_NOT_SHARE.csv", index=False)
    if b_rows:
        pd.DataFrame([{"pair_id": f"{f['code']}-S{j}", "fir_code": f["code"], "similar_fir_id": s["fir_id"], "rank": j}
                      for f in firs for j, s in enumerate(f["similar"], 1)]).to_csv(out / "_reveal_key_similar_firs.csv", index=False)
    pd.DataFrame([{"fir_code": f["code"], "fir_id": f["fir_id"], "stated_sections": " ".join(f["own"]),
                   "offence_type_by_stated_sections": f["offence_type"], "suggested_sections": " ".join(f["suggested"])}
                  for f in firs]).to_csv(out / "queries.csv", index=False)
    found = pd.DataFrame(key_rows)
    print(f"done: {len(firs)} FIRs, {len(a_rows)} judgment grades, {len(b_rows)} similar-FIR grades, "
          f"{len(c_rows)} section checks, {len(codes)} distinct judgments")
    print("judgments per variant:", {v: int((found[f'rank_{v}'] != '').sum()) for v in variants_used})


if __name__ == "__main__":
    main()
