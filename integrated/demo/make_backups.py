"""Save fallback copies of what the demo shows live, in case a service fails on the day.

    .venv-eval/bin/python integrated/demo/make_backups.py

Needs the backend (and Ollama, for the model-written example). Writes to
integrated/demo/backup/:
  reports/<FIR>.pdf           the full case report for each demo FIR, at alpha = 0.6
  drafts/*.docx               facts-preserving drafts from the reviewed English facts
  drafts/*_model.txt          one model-written draft, to show what the experimental mode does
  results_alpha_0.6.json      top judgments, section weights and similar FIRs per demo FIR
"""
import json
import re

from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[2]
API = "http://127.0.0.1:8000"
OUT = ROOT / "integrated" / "demo" / "backup"
FACTS = ROOT / "integrated" / "demo" / "reviewed_facts"


def ipc_titles() -> dict:
    """The UI's IPC titles (src/ipc.js), sent with the report as the browser does."""
    src = (ROOT / "integrated/frontend/src/ipc.js").read_text(encoding="utf-8")
    return dict(re.findall(r'"([0-9]+[A-Z]?)":\s*"([^"]+)"', src))


CORRECTED_ACTS = {"SYN25": "[Indian Penal Code, 1860:{498A,304B,34}, DOWRY PROHIBITION ACT, 1961:{3,4}]"}


def slug(fir_id: str) -> str:
    return fir_id.replace("/", "-")


def main() -> None:
    (OUT / "reports").mkdir(parents=True, exist_ok=True)
    (OUT / "drafts").mkdir(parents=True, exist_ok=True)
    samples = requests.get(f"{API}/api/sample", timeout=10).json()
    titles = ipc_titles()
    summary = []
    for s in samples:
        res = requests.post(f"{API}/api/pipeline", timeout=120, json=dict(
            text=s["text"], acts_and_sections=s["acts_and_sections"], fir_k=5, case_k=10, alpha=0.6)).json()
        sections = {w["section"] for w in res["weighted_sections"]}
        sections |= {x for c in res["cases"] for x in c["matched_sections"]}
        r = requests.post(f"{API}/api/report", timeout=300, json=dict(
            origin="sample", text=s["text"], acts_and_sections=s["acts_and_sections"], sample=s,
            result=res, titles={k: v for k, v in titles.items() if k in sections}))
        r.raise_for_status()
        name = f"{s.get('syn_id') or 'REAL'}_{slug(s['fir_id'])}.pdf"
        (OUT / "reports" / name).write_bytes(r.content)
        summary.append(dict(
            label=s["label"], fir_id=s["fir_id"], eval_code=s.get("eval_code"),
            sections=res["extracted"]["sections"], section_source=res["extracted"]["section_source"],
            bns_translated=res["extracted"].get("bns_translated"),
            weighted_sections=[(w["section"], round(w["weight"], 2)) for w in res["weighted_sections"]],
            similar_firs=[(f["fir_id"], round(f["similarity"], 3), f["sections"]) for f in res["similar_firs"]],
            judgments=[dict(rank=c["rank"], doc_id=c["doc_id"], title=c.get("title"), score=c["score"],
                            matched=c["matched_sections"]) for c in res["cases"]],
            report=f"reports/{name}", report_pages=r.headers.get("X-Report-Pages")))
        print(f"report  {name}  ({r.headers.get('X-Report-Pages')} pages)")
    (OUT / "results_alpha_0.6.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))

    by_syn = {s.get("syn_id"): s for s in samples}
    jobs = [("SYN25", "criminal_complaint", "SYN25_dowry_death.txt", "SHANKRAPPA K", "VINOD G and others"),
            ("SYN13", "anticipatory_bail", "SYN13_land_sale_cheating.txt", "VENKATESH K", "")]
    for syn, doc_type, facts_file, party, accused in jobs:
        s = by_syn[syn]
        facts = (FACTS / facts_file).read_text(encoding="utf-8").strip()
        # SYN25 is filed under the wrong sections (354/509). The demo corrects them with
        # "Edit & re-run" before drafting, as an advocate would.
        acts = CORRECTED_ACTS.get(syn, s["acts_and_sections"])
        common = dict(text=s["text"], acts_and_sections=acts, doc_type=doc_type,
                      facts_en=facts, alpha=0.6, overrides=dict(
                          police_station=s["police_station"], district=s["district"], date=s["date"],
                          accused_age_sex=s["accused_age_sex"], victims_age_sex=s["victims_age_sex"]))
        d = requests.post(f"{API}/api/draft", timeout=300, json=dict(common, draft_mode="facts_only")).json()
        docx = requests.post(f"{API}/api/draft/docx", timeout=60, json=dict(
            doc_type=doc_type, draft=d["draft"], authorities=d["authorities"],
            police_station=s["police_station"], district=s["district"], date=s["date"],
            ipc_sections=", ".join(d["context"]["ipc_sections"]), complainant_name=party,
            accused_name=accused, crime_no=s["crime_no"]))
        docx.raise_for_status()
        name = f"{syn}_{doc_type}_facts_preserving.docx"
        (OUT / "drafts" / name).write_bytes(docx.content)
        print(f"draft   {name}")
        if syn == "SYN25":
            m = requests.post(f"{API}/api/draft", timeout=900, json=dict(common, draft_mode="model"))
            if m.ok:
                body = m.json()
                (OUT / "drafts" / f"{syn}_{doc_type}_model_written.txt").write_text(
                    body["draft"] + "\n\n" + body["authorities"], encoding="utf-8")
                print(f"draft   {syn}_{doc_type}_model_written.txt")
            else:
                print(f"model draft skipped: {m.status_code} {m.text[:120]}")


if __name__ == "__main__":
    main()
