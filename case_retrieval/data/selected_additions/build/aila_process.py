"""AILA 2019 case documents (2,914 Supreme Court judgments, clean full text): parse the
header, extract Act-bound citations with the same extractor used for CJPE, measure FIR
relevance, and find duplicates of judgments already in the corpus."""
import glob, json, os, pickle, re, sys
from collections import Counter

import pandas as pd

S = "/private/tmp/claude-501/-Users-chandanls-Desktop-Capstone-new/64389e0a-ec95-4130-be14-b224018d0e16/scratchpad/"
sys.path.insert(0, S)
from cjpe_lib import citations, _CRIM, _FACT_CUE, _GAP, _WORD, _BAIL, _QUASH, _MACT
from common import CRIMINAL_ACTS, GENERIC
from shingles import fingerprints

D = os.path.expanduser("~/Downloads/Object_casedocs")
_DATE = re.compile(r"^\d{1,2}\s+[A-Z][a-z]+\s+\d{4}$")
_JUDGE = re.compile(r"(?:Judgment|Order)\s+was\s+delivered\s+by\s*:?\s*(.+)$", re.I)
_CASENO = re.compile(r"(?:No|Nos)\.?\s*\d|Appeal|Petition|Writ|Case|Cr\.?\s?A|S\.?L\.?P", re.I)


def parse(path):
    text = open(path, encoding="utf-8").read()
    lines = [l.rstrip() for l in text.splitlines()]
    nz = [(i, l.strip()) for i, l in enumerate(lines) if l.strip()]
    title = nz[0][1]
    date = case_no = judge = None
    body_start = nz[1][0] + 1 if len(nz) > 1 else 1
    for i, l in nz[1:8]:
        if date is None and _DATE.match(l):
            date = l; body_start = i + 1
        elif judge is None and _JUDGE.search(l):
            judge = _JUDGE.search(l).group(1).strip(); body_start = i + 1
        elif case_no is None and date is not None and judge is None and _CASENO.search(l) and len(l) < 160:
            case_no = l; body_start = i + 1
    body = "\n".join(lines[body_start:]).strip()
    year = int(date.split()[-1]) if date else 0
    return {"aila_id": os.path.basename(path)[:-4], "title": title, "date": date, "year": year,
            "case_no": case_no, "judge": judge, "body": body}


rows = [parse(p) for p in sorted(glob.glob(D + "/C*.txt"), key=lambda p: int(re.search(r"C(\d+)", p).group(1)))]
df = pd.DataFrame(rows)
df["chars"] = df.body.str.len()
nw = df.body.map(lambda t: max(1, len(_WORD.findall(t))))
df["cites"] = df.body.map(lambda t: dict(citations(t)))
df["crim_cites"] = df.cites.map(lambda c: {k: v for k, v in c.items() if k[0] in CRIMINAL_ACTS})
df["n_crim_terms"] = df.body.map(lambda t: len(_CRIM.findall(t)))
df["n_fact_cues"] = df.body.map(lambda t: len(_FACT_CUE.findall(t)))
df["gap_per_1k"] = [round(1000 * len(_GAP.findall(t)) / n, 2) for t, n in zip(df.body, nw)]
df["is_bail"] = df.body.map(lambda t: bool(_BAIL.search(t)))
df["is_quash"] = df.body.map(lambda t: bool(_QUASH.search(t)))
df["is_mact"] = df.body.map(lambda t: bool(_MACT.search(t)))


def primary(c):
    c = {k: v for k, v in c.items() if k not in GENERIC}
    if not c:
        return set()
    top = max(c.values())
    return {k for k, v in c.items() if v >= 2 or v == top}


df["primary"] = df.crim_cites.map(primary)

# duplicates: current ILPCSR corpus, and the 587 CJPE judgments already selected
owner = pickle.load(open(S + "existing_fp.pkl", "rb"))["owner"]
sel = pd.read_pickle(S + "selected.pkl")
cj = {}
for fn, t in zip(sel.filename, sel.text):
    for h in fingerprints(t):
        cj.setdefault(h, fn)
dup_of, dup_frac = [], []
for t in df.body:
    fp = fingerprints(t)
    best, frac = None, 0.0
    for src in (owner, cj):
        hits = Counter(src[h] for h in fp if h in src)
        if hits:
            d, n = hits.most_common(1)[0]
            if n / max(1, len(fp)) > frac:
                best, frac = d, n / max(1, len(fp))
    dup_of.append(best); dup_frac.append(round(frac, 3))
df["dup_of"], df["dup_frac"] = dup_of, dup_frac
df.to_pickle(S + "aila.pkl")

demand = {tuple(k.split("|")): v for k, v in json.load(open(S + "demand_resolved.json")).items()}
need = {tuple(k.split("|")) for k in json.load(open(S + "need1.json"))}
crim = df[(df.crim_cites.map(len) > 0) & (df.n_crim_terms >= 8)]
rel = crim[crim.primary.map(lambda p: any(demand.get(k, 0) >= 1 for k in p))]
print(f"AILA docs {len(df)} | criminal {len(crim)} | primary section charged in >=1 FIR {len(rel)}"
      f" | ...in >=3 FIRs {crim.primary.map(lambda p: any(demand.get(k, 0) >= 3 for k in p)).sum()}")
print(f"  of the FIR-relevant: duplicates (>=30% shared) {int((rel.dup_frac >= 0.30).sum())}"
      f" [of current ILPCSR {int(((rel.dup_frac >= 0.30) & ~rel.dup_of.astype(str).str.contains('_HC|Supreme|Court', regex=True)).sum())}]"
      f" | fill an unmet gap {int(rel.primary.map(lambda p: bool(p & need)).sum())}")
print("  gap/1k median (clean text ~0):", rel.gap_per_1k.median(), "| years", rel.year.min(), "-", rel.year.max(),
      "| median chars", int(rel.chars.median()))
pc = Counter(k for p in rel.primary for k in p if demand.get(k, 0) >= 1)
print("  top FIR sections covered:", [(f"{a} {s}", n) for (a, s), n in pc.most_common(20)])
