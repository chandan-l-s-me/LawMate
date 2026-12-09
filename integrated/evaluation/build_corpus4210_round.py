"""Two blind lawyer packets for the 4,210-judgment corpus, on the 30 synthetic FIRs.

    python build_corpus4210_round.py          (from integrated/evaluation)

Part 1, methods. Three methods, each run on the full FIR and with some of its sections
hidden; each system's top 5 judgments are pooled:
  A   Sections only            the FIR's own sections, ranked over the whole corpus
  B   Facts only               similarity of the narrative to the judgment
  D   LawMate                  similar-FIR section weighting + facts, at 0.6 semantic / 0.4 sections
  AH, BH, DH                   the same three with about half of the FIR's specific sections
                               hidden (at random, fixed seed, at least one). BH equals B, since
                               facts-only search never reads the sections; it is computed and
                               kept so every method is reported in both conditions.
Part 2, ratios. LawMate, sections given, at semantic weight 0.0, 0.2, 0.4, 0.5 and 0.8.
  0.6 is D and 1.0 is B, both graded in Part 1. Part 2's packet holds only the pairs that
  Part 1 does not, so no pair is graded twice; the two sheets are merged before scoring
  (merge_sheets.py). Judgment codes are shared across both parts.

Writes corpus4210/: PROTOCOL.md, queries_input.csv, and per part a lawyer_packet/ folder
(booklet, full-text appendix, grading sheet), the reveal key, queries.csv and
analysis_config.json.
"""
from __future__ import annotations

import json
import math
import random
import re
from pathlib import Path

import pandas as pd

import build_lawyer_packet as bp
from build_lawyer_packet import FIR_K, SEED, HERE, rp
from pipeline import _ACT_BLOCK_RE, normalise_section  # noqa: E402  (path set by build_lawyer_packet)

ROUND = HERE / "corpus4210"
SYNTH = HERE.parent.parent / "Synthetic FIR"
OLD_ROUND = HERE / "synthetic_round" / "queries.csv"       # same 30 FIRs, same codes and ids

LAWMATE_ALPHA = 0.6
SWEEP = {"R00": 0.0, "R20": 0.2, "R40": 0.4, "R50": 0.5, "R80": 0.8}
DEPTH = bp.DEPTH
CASE_K = 40
GENERIC = bp.GENERIC

PART1 = {"A": "Sections only", "B": "Facts only", "D": "LawMate (0.6 semantic / 0.4 sections)",
         "AH": "Sections only, some sections hidden", "BH": "Facts only, some sections hidden",
         "DH": "LawMate, some sections hidden"}
SWEEP_ALL = ["R00", "R20", "R40", "R50", "D", "R80", "B"]     # semantic 0.0 ... 1.0

FIR_NOTE = "synthetic Karnataka FIRs, in Kannada"
EXTRA_RULES = [
    "The FIRs are synthetic: realistic, but every person and event is fictitious. Grade them as you "
    "would a real FIR.",
    "Judge the FIR by its facts. A few FIRs list sections that do not match what the narrative "
    "describes; grade the judgments against the offence the facts show.",
    "Some judgments come from a source that dropped occasional words from its text, so a sentence "
    "may read with a gap. Grade on the substance; do not mark a judgment down for this.",
]


# ─────────────────────────────────────────────────────────────────────────────
def act_block(field: str) -> str:
    """'IPC 1860 (U/s-302,504); DOWRY PROHIBITION ACT, 1961 (U/s-3,4)' -> the corpus's
    '[Indian Penal Code, 1860:{302,504}, DOWRY PROHIBITION ACT, 1961:{3,4}]'."""
    blocks = []
    for part in str(field).split(";"):
        m = re.match(r"\s*(.+?)\s*\(U/s-([^)]*)\)", part)
        if not m:
            continue
        act = "Indian Penal Code, 1860" if re.match(r"IPC\b", m.group(1)) else m.group(1).strip()
        blocks.append(f"{act}:{{{m.group(2).replace(' ', '')}}}")
    return "[" + ", ".join(blocks) + "]"


def queries() -> pd.DataFrame:
    s = pd.read_csv(SYNTH / "synthetic_firs.csv")
    key = pd.read_csv(SYNTH / "answer_key.csv").set_index("fir_id")
    old = pd.read_csv(OLD_ROUND)
    assert len(s) == len(old) == 30
    rows = []
    for i, r in s.iterrows():
        fid = old.loc[i, "fir_id"]
        # same FIR as the earlier round: its id carries the station and 90NN for SYN NN
        assert fid.endswith(f"9{int(r['fir_id'][3:]):03d}/{r['crime_no'][-4:]}"), (fid, r["fir_id"])
        rows.append({"fir_code": old.loc[i, "fir_code"], "syn_id": r["fir_id"], "fir_id": fid,
                     "police_station": r["police_station"], "district": r["district"], "date": r["fir_date"],
                     "crime_no": r["crime_no"], "act_section_in_fir": r["act_section"],
                     "acts_and_sections": act_block(r["act_section"]), "kannada_text": r["narrative_kn"],
                     "offence_type": key.loc[r["fir_id"], "offence_type"],
                     "section_status": key.loc[r["fir_id"], "section_status"]})
    return pd.DataFrame(rows)


def hide(acts: str, sections: list[str], fir_id: str) -> tuple[str, list[str]]:
    """Hide ceil(n/2) of the FIR's specific sections (never the generic ones), at random
    with a seed fixed per FIR. Returns the reduced field and what was hidden."""
    specific = sorted(s for s in sections if s not in GENERIC)
    if not specific:
        return acts, []
    rng = random.Random(f"{SEED}-{fir_id}")
    hidden = sorted(rng.sample(specific, math.ceil(len(specific) / 2)))
    out = []
    for act, secs in _ACT_BLOCK_RE.findall(acts):
        keep = [x for x in secs.split(",") if not ("Penal Code" in act and normalise_section(x) in hidden)]
        if keep:
            out.append(f"{act.strip().strip(',[ ')}:{{{','.join(keep)}}}")
    return "[" + ", ".join(out) + "]", hidden


# ─────────────────────────────────────────────────────────────────────────────
def main():
    ROUND.mkdir(exist_ok=True)
    q = queries()
    q.to_csv(ROUND / "queries_input.csv", index=False)

    eng = bp.IntegratedPipeline()
    var = bp.Variants(eng)
    top = var._top
    titles = dict(re.findall(r'"(\w+)":\s*"([^"]+)"', (HERE.parent / "frontend" / "src" / "ipc.js").read_text()))

    firs = []
    for _, r in q.iterrows():
        text, acts = str(r["kannada_text"]), str(r["acts_and_sections"])
        base = var.run(text, acts)                               # A and B as in earlier rounds
        ranked = {"A": base["A"], "B": base["B"]}
        full = eng.run(text, acts, FIR_K, CASE_K, LAWMATE_ALPHA)
        ranked["D"] = top(full["cases"])
        acts_h, hidden = hide(acts, base["own"], r["fir_id"])
        base_h = var.run(text, acts_h)                           # A and B on the reduced field
        ranked["AH"], ranked["BH"] = base_h["A"], base_h["B"]
        ranked["DH"] = top(eng.run(text, acts_h, FIR_K, CASE_K, LAWMATE_ALPHA)["cases"])
        for code, a in SWEEP.items():
            ranked[code] = top(eng.run(text, acts, FIR_K, CASE_K, a)["cases"])
        recovered = sorted(set(hidden) & {w["section"] for w in eng.run(text, acts_h, FIR_K, CASE_K, LAWMATE_ALPHA)["weighted_sections"]})
        firs.append({"code": r["fir_code"], "fir_id": r["fir_id"], "syn_id": r["syn_id"],
                     "category": f"Crime No. {r['crime_no']}", "offence_type": r["offence_type"],
                     "section_status": r["section_status"], "own": base["own"], "hidden": hidden,
                     "recovered": recovered, "acts_hidden": acts_h,
                     "station": r["police_station"], "district": r["district"], "date": r["date"],
                     "acts_text": acts, "narrative": text, "ranked": ranked, "similar": [], "suggested": []})
        p1 = {d for v in PART1 for d in ranked[v]}
        p2 = {d for v in SWEEP for d in ranked[v]} - p1
        print(f"  {r['fir_code']} {r['syn_id']} {' '.join(base['own']) or '-':<34} hidden {' '.join(hidden) or '-':<16}"
              f" part1 {len(p1):2}  part2 +{len(p2):2}")

    rng = random.Random(SEED)
    docs = sorted({d for f in firs for v in f["ranked"] for d in f["ranked"][v]})
    rng.shuffle(docs)
    code_of = {d: f"J-{i + 1:03d}" for i, d in enumerate(docs)}

    def cand_for(doc_ids):
        out = {}
        for d in doc_ids:
            full = eng.case_text.get(d, "")
            m = eng.case_meta.iloc[eng._case_pos[d]]
            kind = bp.classify(full, str(m["title"]))
            passage = bp.excerpt(full, str(m["title"]), limit=1600)
            out[code_of[d]] = {
                "title": rp.display_title({"title": str(m["title"]), "kind": kind, "excerpt": passage}),
                "kind_label": {"reported": "Reported judgment"}.get(kind, "Judgment"),
                "sections": ", ".join(map(str, list(m["sections"])[:14])) + (" …" if len(m["sections"]) > 14 else ""),
                "acts": "; ".join(list(m["acts"])[:4]),
                "passage": passage,
            }
        return out

    all_ranked = list(PART1) + list(SWEEP)
    packets = {}
    for part, pool_of in (("part1_methods", lambda f: {d for v in PART1 for d in f["ranked"][v]}),
                          ("part2_ratios", lambda f: {d for v in SWEEP for d in f["ranked"][v]}
                           - {d for v in PART1 for d in f["ranked"][v]})):
        out = ROUND / part
        (out / "lawyer_packet").mkdir(parents=True, exist_ok=True)
        pools = {f["code"]: sorted(pool_of(f)) for f in firs}
        part_docs = sorted({d for p in pools.values() for d in p})
        codes = sorted((code_of[d], d) for d in part_docs)
        cand = cand_for(part_docs)
        key_rows = []
        for f in firs:
            pool = list(pools[f["code"]])
            rng.shuffle(pool)
            f["candidates"] = [code_of[d] for d in pool]
            for d in pool:
                key_rows.append({"pair_id": f"{f['code']}-{code_of[d]}", "fir_code": f["code"], "fir_id": f["fir_id"],
                                 "category": f["offence_type"], "fir_sections": " ".join(f["own"]),
                                 "judgment_code": code_of[d], "doc_id": d})
        packets[part] = key_rows
        print(f"building {part}: {len(key_rows)} pairs, {len(codes)} judgments …")
        appendix, pages = bp.build_appendix(codes, eng, titles)
        (out / "lawyer_packet" / "LawMate_Judgments_Full_Text.pdf").write_bytes(appendix)
        a_rows = [[k["pair_id"], k["fir_code"], k["judgment_code"], cand[k["judgment_code"]]["title"],
                   pages[k["judgment_code"]], None, None] for k in key_rows]
        intro = None
        if part == "part2_ratios":
            intro = ("This is the second booklet for the same 30 FIRs. It holds only judgments that the first "
                     "booklet did not, so nothing is graded twice. Grade them exactly as before: purely on "
                     "whether each would help an advocate with its FIR. You are not told which method found them.")
        (out / "lawyer_packet" / "LawMate_Evaluation_Booklet.pdf").write_bytes(
            bp.build_booklet([f for f in firs if f["candidates"]], cand, pages, titles, len(a_rows), 0, 0, fir_note=FIR_NOTE,
                             extra_rules=EXTRA_RULES, intro=intro))
        bp.write_sheet(out / "lawyer_packet" / "LawMate_Grading_Sheet.xlsx", a_rows, [], [])

    # Reveal keys. Part 1 scores A, B, D, H on its own pairs. Part 2 scores the whole ratio sweep
    # (0.0 ... 1.0) over the pairs of both parts, so it needs both sheets merged.
    def ranks(f, d, variants):
        return {f"rank_{v}": (f["ranked"][v].index(d) + 1 if d in f["ranked"][v] else "") for v in variants}

    by_code = {f["code"]: f for f in firs}
    k1 = [dict(k, **ranks(by_code[k["fir_code"]], k["doc_id"], PART1),
               found_by="|".join(v for v in PART1 if k["doc_id"] in by_code[k["fir_code"]]["ranked"][v]))
          for k in packets["part1_methods"]]
    pd.DataFrame(k1).to_csv(ROUND / "part1_methods" / "_reveal_key_DO_NOT_SHARE.csv", index=False)
    both = [dict(k, packet=p) for p in packets for k in packets[p]]
    k2 = []
    for k in both:
        f = by_code[k["fir_code"]]
        r = ranks(f, k["doc_id"], SWEEP_ALL)
        if any(v != "" for v in r.values()):
            k2.append(dict(k, **r, found_by="|".join(v for v in SWEEP_ALL if k["doc_id"] in f["ranked"][v])))
    pd.DataFrame(k2).to_csv(ROUND / "part2_ratios" / "_reveal_key_DO_NOT_SHARE.csv", index=False)

    qrows = [{"fir_code": f["code"], "syn_id": f["syn_id"], "fir_id": f["fir_id"], "offence_type": f["offence_type"],
              "section_status": f["section_status"], "stated_sections": " ".join(f["own"]),
              "hidden_sections": " ".join(f["hidden"]), "hidden_recovered_from_similar_firs": " ".join(f["recovered"]),
              "field_given_when_hidden": f["acts_hidden"]} for f in firs]
    for part in packets:
        pd.DataFrame(qrows).to_csv(ROUND / part / "queries.csv", index=False)
        (ROUND / part / "analysis_config.json").write_text(json.dumps(
            {"k": DEPTH, "relevance": "any", "declared": "2026-10-16, before any grades for this round were returned"}, indent=2))

    n1, n2 = len(packets["part1_methods"]), len(packets["part2_ratios"])
    hid = sum(bool(f["hidden"]) for f in firs)
    rec = sum(len(f["recovered"]) for f in firs), sum(len(f["hidden"]) for f in firs)
    same_b = sum(f["ranked"]["B"] == f["ranked"]["BH"] for f in firs)
    print(f"BH identical to B on {same_b}/30 FIRs")
    print(f"done: part 1 {n1} pairs, part 2 {n2} pairs; sections hidden in {hid}/30 FIRs, "
          f"{rec[0]}/{rec[1]} hidden sections reappear among the similar FIRs' weighted sections")
    json.dump({"part1_pairs": n1, "part2_pairs": n2, "fir_with_hidden": hid, "hidden_recovered": rec[0],
               "hidden_total": rec[1], "distinct_judgments": len(docs)}, open(ROUND / "build_summary.json", "w"), indent=2)


if __name__ == "__main__":
    main()
