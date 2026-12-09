"""Build the judgment corpus the integrated service searches: the case module's searchable
split (ILPCSR train, 2,122 judgments) plus the judgments selected for the FIRs' gaps from
CJPE and AILA 2019 (case_retrieval/data/selected_additions).

The added rows are processed with the case module's own notebook utilities (cells 4 and 6
of 01_data_pipeline.ipynb are executed, not copied), so their section sets, Act tokens and
facts segments are derived exactly as the ILPCSR rows' were. The case module's own files
are not modified: its train.pkl, BGE index and benchmark stay as they were.

Writes integrated/artifacts/case_corpus.pkl. Run build_bridge_index.py afterwards.
"""
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CASE = ROOT / "case_retrieval"
NOTEBOOK = CASE / "01_data_pipeline.ipynb"
TRAIN = CASE / "data" / "processed" / "train.pkl"
SELECTED = CASE / "data" / "selected_additions" / "ADDITIONS.csv"
SELECTED_META = CASE / "data" / "selected_additions" / "ADDITIONS_meta.csv"
OUT = ROOT / "integrated" / "artifacts" / "case_corpus.pkl"

# Acts the added rows cite that the notebook's alias table does not know. Without them these
# sections parse with no Act attached. The notebook looks for the Act name only in the 60
# characters after the section number, so each alias matches the *start* of the long name.
# Applied to the added rows only; ILPCSR rows are reused exactly as the case module produced them.
EXTRA_ALIASES = {
    "Karnataka Excise Act": ["karnataka excise act"],
    "State Excise Act": ["state excise act (not karnataka)"],
    "Karnataka Police Act": ["karnataka police act"],
    "SC/ST Act": ["scheduled castes and the scheduled tribes", "prevention of atrocities"],
    "NI Act": ["negotiable instruments act"],
    "Explosives Act": ["explosives act", "explosive substances act"],
    "MMDR Act": ["mines and minerals"],
    "ITP Act": ["immoral traffic"],
    "Cattle Act": ["karnataka prevention of cow slaughter"],
    "Wildlife Act": ["wild life (protection) act"],
    "Juvenile Justice Act": ["juvenile justice"],
    "Domestic Violence Act": ["protection of women from domestic violence"],
    "Gambling Act": ["gambling act"],
}


def notebook_utilities() -> dict:
    nb = json.loads(NOTEBOOK.read_text())
    code = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
    ns: dict = {"__name__": "case_notebook"}
    for src in code:
        if "_resolve_base_dir" in src or "def extract_sections" in src:
            exec(src, ns)
    for name in ("extract_sections", "extract_act_tokens", "link_sections_to_acts", "section_family",
                 "extract_facts_segment", "mask_citations", "parse_text_blob", "SECTION_HEAD_RE"):
        assert name in ns, f"notebook no longer defines {name}"
    aliases = ns["CANONICAL_ACT_ALIASES"]
    for canon, al in EXTRA_ALIASES.items():
        aliases.setdefault(canon, [])
        aliases[canon] += [a for a in al if a not in aliases[canon]]
    ns["_ACT_ALIAS_LOOKUP"] = {a: c for c, als in aliases.items() for a in als}
    ns["_ACT_ALIAS_RE"] = re.compile(
        "|".join(re.escape(a) for a in sorted(ns["_ACT_ALIAS_LOOKUP"], key=len, reverse=True)), re.IGNORECASE)
    return ns


def main() -> None:
    nb = notebook_utilities()
    train = pd.read_pickle(TRAIN)
    train["source"] = "ILPCSR"

    sel = pd.read_csv(SELECTED)
    meta = pd.read_csv(SELECTED_META)
    assert len(meta) == len(sel) and (meta["title"].fillna("") == sel["title"].fillna("")).all()
    sel["title"] = sel["title"].fillna("(untitled)")
    sel["text"] = sel["text"].astype(str).map(nb["parse_text_blob"])
    sel["section_set"] = sel["acts_sections"].map(nb["extract_sections"])
    sel["act_tokens"] = sel["acts_sections"].map(nb["extract_act_tokens"])
    sel["section_act_map"] = sel["acts_sections"].map(nb["link_sections_to_acts"])
    sel["section_families"] = [
        {nb["section_family"](s, m.get(s)) for s in secs} for secs, m in zip(sel["section_set"], sel["section_act_map"])
    ]
    facts = sel["text"].map(nb["extract_facts_segment"])
    sel["facts_segment"] = facts.map(lambda x: x["facts_text"])
    sel["facts_used_heading"] = facts.map(lambda x: x["used_heading"])
    sel["facts_had_citation"] = sel["facts_segment"].map(lambda t: bool(nb["SECTION_HEAD_RE"].search(t)))
    sel["facts_segment_masked"] = sel["facts_segment"].map(nb["mask_citations"])
    sel["source"] = meta["source"].values                       # CJPE | AILA
    sel["strat_label"] = sel["source"].str.lower()
    # Stable ids: the source's own document id, so a result can be traced back to its file.
    sel["doc_id"] = [f"{src.lower()}_{sid}" for src, sid in zip(meta["source"], meta["source_id"])]

    unlinked = sum(v is None for m in sel["section_act_map"] for v in m.values())
    print(f"Added rows: {len(sel)} {sel.source.value_counts().to_dict()} | with >=1 section: {(sel.section_set.map(len) > 0).sum()} | "
          f"sections with no Act: {unlinked} | empty facts: {(sel.facts_segment.str.len() == 0).sum()}")

    corpus = pd.concat([train, sel[train.columns]], ignore_index=True)
    assert corpus["doc_id"].is_unique
    corpus.to_pickle(OUT)
    print(f"Wrote -> {OUT}  ({len(train)} ILPCSR + {len(sel)} added = {len(corpus)} judgments)")


if __name__ == "__main__":
    main()
