"""Check every part of the LawMate demo against the running services.

    .venv-eval/bin/python integrated/demo/preflight.py           # ~40 s
    .venv-eval/bin/python integrated/demo/preflight.py --full    # + translation and draft timing

Needs the backend on :8000 (and Ollama for the drafting checks). Exits non-zero if any
check fails. start_demo.sh runs it after starting the services.
"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[2]
API = "http://127.0.0.1:8000"
FIRS = ROOT / "integrated" / "demo" / "firs"
results = []


def check(name, fn):
    t0 = time.time()
    try:
        detail = fn() or ""
        ok = True
    except Exception as exc:  # report every failure, keep going
        detail, ok = f"{type(exc).__name__}: {exc}", False
    results.append(ok)
    mark = "\033[32mPASS\033[0m" if ok else "\033[31mFAIL\033[0m"
    print(f"  {mark}  {name:<46} {time.time() - t0:5.1f}s  {detail}")


def binaries():
    missing = [b for b in ("tesseract", "pdftoppm", "pdftotext", "ollama") if not shutil.which(b)]
    assert not missing, f"missing {missing}"
    langs = subprocess.run(["tesseract", "--list-langs"], capture_output=True, text=True).stdout
    assert "kan" in langs.split(), "tesseract has no Kannada (kan) traineddata"
    return "tesseract (kan), poppler, ollama"


def health():
    h = requests.get(f"{API}/api/health", timeout=5).json()
    assert h.get("status") == "ready", h
    assert (h["fir_corpus"], h["case_corpus"]) == (1725, 4210), h
    return f"{h['fir_corpus']} FIRs, {h['case_corpus']} judgments on {h['device']}"


def draft_health():
    h = requests.get(f"{API}/api/draft/health", timeout=10).json()
    assert h.get("status") == "ready", h
    return f"{h['model']} via Ollama"


def samples():
    s = requests.get(f"{API}/api/sample", timeout=5).json()
    origins = [x.get("origin") for x in s]
    assert origins.count("evaluation") >= 1 and origins.count("held-out") >= 1, origins
    return f"{origins.count('evaluation')} evaluation + {origins.count('held-out')} held-out FIRs"


def reproduces(sample):
    def run():
        res = requests.post(f"{API}/api/pipeline", timeout=60, json=dict(
            text=sample["text"], acts_and_sections=sample["acts_and_sections"],
            fir_k=5, case_k=10, alpha=0.6)).json()
        top = [c["doc_id"] for c in res["cases"][:5]]
        expected = sample["expected_top5_alpha_0_6"]
        if top == expected:
            return "top 5 identical to the evaluated ranking"
        # SYN28: its nearest FIR is a BNS 331(3) case. The corrected BNS 331 -> IPC
        # 453-457 mapping (was 448) swaps ranks 3 and 4, both graded 2 by the
        # lawyer, so P@5 and nDCG@5 are unchanged.
        assert set(top) == set(expected), f"live {top} != evaluated {expected}"
        moved = [i + 1 for i, (a, b) in enumerate(zip(top, expected)) if a != b]
        return f"same 5 judgments; ranks {moved} reordered (BNS 331 fix)"
    return run


def upload(pdf, expect_source):
    def run():
        with open(pdf, "rb") as fh:
            doc = requests.post(f"{API}/api/upload", files={"file": fh}, timeout=120).json()
        src = doc["extraction"]["narrative_source"]
        assert src == expect_source, f"narrative read by {src}, expected {expect_source}"
        assert len(doc["narrative"]) > 300, "narrative too short"
        return f"{src}, {len(doc['narrative'])} chars, sections {doc['sections']}"
    return run


def report(sample):
    def run():
        res = requests.post(f"{API}/api/pipeline", timeout=60, json=dict(
            text=sample["text"], acts_and_sections=sample["acts_and_sections"], alpha=0.6)).json()
        r = requests.post(f"{API}/api/report", timeout=120, json=dict(
            origin="sample", text=sample["text"], acts_and_sections=sample["acts_and_sections"],
            sample=sample, result=res))
        assert r.status_code == 200 and r.content[:4] == b"%PDF", r.text[:200]
        return f"{r.headers.get('X-Report-Pages')} pages, {len(r.content) // 1024} KB"
    return run


FACTS = ("The complainant's daughter Kavya, aged 23, was married to accused No. 1 Vinod on "
         "18/02/2021. Rs. 3,00,000 in cash, 10 tola of gold and a motorcycle were given as dowry. "
         "The accused demanded a further Rs. 5,00,000 and harassed her. On 26/07/2023 she was "
         "found hanging in the house.")


def facts_draft(sample):
    def run():
        r = requests.post(f"{API}/api/draft", timeout=120, json=dict(
            text=sample["text"], acts_and_sections=sample["acts_and_sections"],
            doc_type="criminal_complaint", draft_mode="facts_only", facts_en=FACTS, alpha=0.6,
            overrides=dict(police_station=sample["police_station"], district=sample["district"],
                           date=sample["date"])))
        body = r.json()
        assert r.status_code == 200, body
        assert FACTS in body["draft"], "facts were not preserved verbatim"
        return f"facts preserved verbatim; {len(body['authorities'].splitlines())} authority lines"
    return run


def docx(sample):
    def run():
        r = requests.post(f"{API}/api/draft/docx", timeout=30, json=dict(
            doc_type="criminal_complaint", draft="1. Facts supplied for this draft:\n\n" + FACTS,
            police_station=sample["police_station"], district=sample["district"], date=sample["date"]))
        assert r.status_code == 200 and r.content[:2] == b"PK", r.text[:200]
        return f"{len(r.content) // 1024} KB .docx"
    return run


def translation(sample):
    def run():
        r = requests.post(f"{API}/api/translate", timeout=600, json=dict(text=sample["text"]))
        body = r.json()
        assert r.status_code == 200, body
        return f"{body['output_tokens']} tokens; warnings: {body['warnings'] or 'none'}"
    return run


def model_draft(sample):
    def run():
        r = requests.post(f"{API}/api/draft", timeout=900, json=dict(
            text=sample["text"], acts_and_sections=sample["acts_and_sections"],
            doc_type="anticipatory_bail", draft_mode="model", facts_en=FACTS, alpha=0.6,
            overrides=dict(police_station=sample["police_station"], district=sample["district"],
                           date=sample["date"])))
        body = r.json()
        assert r.status_code == 200, body
        return f"{len(body['draft'])} chars; warnings: {len(body['warnings'])}"
    return run


def main():
    full = "--full" in sys.argv
    print("\nLawMate demo preflight")
    check("Tools: OCR and PDF binaries", binaries)
    check("Retrieval backend", health)
    check("Drafting model", draft_health)
    check("Curated demo FIRs", samples)
    demo = requests.get(f"{API}/api/sample", timeout=5).json()
    evaluation = [s for s in demo if s.get("origin") == "evaluation"]
    for s in evaluation:
        check(f"Paper ranking reproduced: {s['eval_code']} ({s['syn_id']})", reproduces(s))
    synthetic_pdf = next(FIRS.glob("SYN25_*.pdf"))
    real_pdf = next(FIRS.glob("REAL_BengaluruCity_AdugodiPS*.pdf"))
    check("Upload synthetic PDF (text layer)", upload(synthetic_pdf, "text-layer"))
    check("Upload real KSP PDF (Kannada OCR)", upload(real_pdf, "ocr"))
    first = evaluation[0]
    check("Case report PDF", report(first))
    check("Facts-preserving draft", facts_draft(first))
    check("Word export", docx(first))
    if full:
        check("Translation (local model)", translation(first))
        check("Model-written draft (experimental)", model_draft(first))
    failed = results.count(False)
    print(f"\n{len(results) - failed}/{len(results)} checks passed" + ("" if full else
          "  (run with --full to time translation and model drafting)"))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
