"""Build the curated demo FIRs that /api/sample serves, and copy their PDFs for upload.

    .venv-eval/bin/python integrated/demo/build_demo_samples.py

Two kinds of FIR, neither of which is in the 1,725-FIR index (an indexed FIR would
retrieve itself as its own nearest neighbour):

- evaluation FIRs: the synthetic Kannada FIRs used in the paper's 30-FIR evaluation,
  read from their PDFs exactly as an upload would read them;
- held-out FIRs: real Karnataka Police FIRs from the 430 held out of the index.

Writes integrated/data/demo_samples.json and copies each PDF into integrated/demo/firs/.
"""
import json
import shutil
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "integrated" / "backend"))
from fir_pdf import extract_fir_pdf  # noqa: E402

OUT = ROOT / "integrated" / "data" / "demo_samples.json"
FIRS = ROOT / "integrated" / "demo" / "firs"

# (synthetic id, short label, what it demonstrates)
EVALUATION = [
    ("SYN25", "Dowry death filed under the wrong sections",
     "Filed under 354/509 (modesty offences), but the facts describe a dowry death. Similar FIRs add "
     "498A (cruelty), and the facts pull in dowry-death judgments."),
    ("SYN01", "Murder of a wife",
     "IPC 302, one accused. A clean case for walking through every stage."),
    ("SYN23", "Cheque dishonour (NI Act 138)",
     "A special-Act offence; the judgments are cheque-bounce cases."),
    ("SYN13", "Land-sale cheating and forgery",
     "Seven IPC sections, from breach of trust to forgery and conspiracy."),
    ("SYN28", "House-breaking theft filed as cheating",
     "Filed under 420 (cheating), but the facts are a night-time house-breaking theft. Four of the "
     "five similar FIRs cite 380, 454 and 457."),
]
# (fir_id in the held-out split, short label, what it demonstrates)
HELD_OUT = [
    ("BengaluruCity_AdugodiPS0074/2025", "House-breaking theft under BNS",
     "Charged under BNS 305 and 331(3); matched to IPC 380 and 453-457 judgments."),
    ("Gadag_GajendragadPS0006/2026", "Rioting and assault under BNS",
     "Nine BNS sections translated to their IPC equivalents."),
    ("DakshinaKannada_BellarePS0003/2026", "Fatal road accident under BNS",
     "BNS 106, 125(a) and 281: death by negligence and rash driving."),
]


def age_sex(rows) -> str:
    return json.dumps([{"age": str(r.get("age", "")), "sex": str(r.get("sex", ""))} for r in rows or []])


def main() -> None:
    FIRS.mkdir(parents=True, exist_ok=True)
    samples = []

    pdfs = {p.name.split("_")[0]: p for p in (ROOT / "Synthetic FIR" / "pdf").glob("SYN*.pdf")}
    queries = pd.read_csv(ROOT / "integrated/evaluation/corpus4210/queries_input.csv").set_index("syn_id")
    # Base LawMate's top 5 for each FIR as ranked in the evaluation (method D, alpha 0.6),
    # so preflight.py can confirm the live system still returns exactly those.
    key = pd.read_csv(ROOT / "integrated/evaluation/corpus4210/part1_methods/_reveal_key_DO_NOT_SHARE.csv")
    key = key[key.rank_D.notna() & (key.rank_D <= 5)].sort_values("rank_D")
    expected = key.groupby("fir_code").doc_id.apply(list).to_dict()
    for syn, label, note in EVALUATION:
        doc = extract_fir_pdf(pdfs[syn])
        if doc["extraction"]["narrative_source"] != "text-layer":
            raise SystemExit(f"{syn}: expected the clean text layer, got {doc['extraction']}")
        target = FIRS / f"{syn}_{label.replace(' ', '-').replace('(', '').replace(')', '')}.pdf"
        shutil.copy2(pdfs[syn], target)
        samples.append({
            "fir_id": doc["fir_id"], "district": doc["district"],
            "police_station": doc["police_station"],
            "acts_and_sections": doc["acts_and_sections"], "text": doc["narrative"],
            "date": doc["occurrence_date"], "crime_no": doc["crime_no"],
            "accused_age_sex": age_sex(doc["accused"]), "victims_age_sex": age_sex(doc["victims"]),
            "origin": "evaluation", "eval_code": queries.loc[syn, "fir_code"], "syn_id": syn,
            "label": label, "note": note, "pdf": target.name,
            "expected_top5_alpha_0_6": expected[queries.loc[syn, "fir_code"]],
        })

    test = pd.read_csv(ROOT / "fir_retrieval/fir_retrieval/data/test.csv").set_index("fir_id")
    indexed = set(pd.read_csv(ROOT / "fir_retrieval/fir_retrieval/model/train_meta.csv").fir_id)
    by_name = {p.name: p for p in (ROOT / "YEARWISE-FIR").glob("FIRS-20*/*.pdf")}
    for fir_id, label, note in HELD_OUT:
        if fir_id in indexed:
            raise SystemExit(f"{fir_id} is in the index; pick a held-out FIR")
        r = test.loc[fir_id]
        target = FIRS / f"REAL_{fir_id.replace('/', '-')}.pdf"
        shutil.copy2(by_name[r.pdf], target)
        samples.append({
            "fir_id": fir_id, "district": str(r.district), "police_station": str(r.police_station),
            "acts_and_sections": str(r.acts_and_sections), "text": str(r.kannada_text),
            "date": str(r.date), "crime_no": str(r.crime_no),
            "accused_age_sex": str(r.accused_age_sex), "victims_age_sex": str(r.victims_age_sex),
            "origin": "held-out", "label": label, "note": note, "pdf": target.name,
        })

    OUT.write_text(json.dumps(samples, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(samples)} demo FIRs -> {OUT.relative_to(ROOT)}; PDFs in {FIRS.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
