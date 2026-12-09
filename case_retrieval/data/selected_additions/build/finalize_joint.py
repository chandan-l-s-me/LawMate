"""Stage B (joint): CJPE candidates + AILA 2019 Supreme Court documents -> dedupe against the
current corpus, clean, title, final greedy cut, write outputs."""
import json, math, pickle, re, sys
from collections import Counter, defaultdict

import pandas as pd

S = "/private/tmp/claude-501/-Users-chandanls-Desktop-Capstone-new/64389e0a-ec95-4130-be14-b224018d0e16/scratchpad/"
sys.path.insert(0, S)
from common import GENERIC, CRIMINAL_ACTS
from selector import select, quality
from shingles import fingerprints

OUT_DIR = sys.argv[1]

# ── load ─────────────────────────────────────────────────────────────────────
p2 = pickle.load(open(S + "pass2.pkl", "rb"))
texts, rescued = p2["texts"], p2["rescued"]
pool = pd.read_pickle(S + "pool1.pkl")
pool = pool[pool.filename.isin(texts)].copy()
pool = pool[pool.gap_per_1k <= 12]


def merge(c, fn):
    c = dict(c)
    for (a, s), n in rescued.get(fn, {}).items():
        c[(a, s)] = c.get((a, s), 0) + n
    return c


def primary(c):
    c = {k: v for k, v in c.items() if k not in GENERIC}
    if not c:
        return set()
    top = max(c.values())
    return {k for k, v in c.items() if v >= 2 or v == top}


from cjpe_lib import citations


def nested(c):
    out = {}
    for (a, sec), n in c.items():
        out.setdefault(a, {})[sec] = n
    return out


# Re-extract from the full text with the final extractor (pass 1 ran on an earlier revision).
pool["cites"] = [nested(citations(texts[fn])) for fn in pool.filename]
pool["crim_cites"] = [{(a, sec): n for a, secs in c.items() if a in CRIMINAL_ACTS for sec, n in secs.items()} for c in pool.cites]
pool["crim_cites"] = [merge(c, fn) for c, fn in zip(pool.crim_cites, pool.filename)]


def real_year(fn, y):
    """Filenames like 'Rajasthan_HC_Jodhpur_2008_2020_2012_521' carry the scrape range first;
    the third number is the judgment year. '1800' is the source's placeholder for unknown."""
    m = re.search(r"_(\d{4})_(\d{4})_(\d{4})_\d+$", fn)
    if m:
        return int(m.group(3))
    return 0 if y == 1800 else y


pool["year"] = [real_year(fn, y) for fn, y in zip(pool.filename, pool.year)]

# State Excise Acts number their sections independently: Karnataka Excise Act s.34 is not
# Kerala Abkari Act s.34. Only a Karnataka excise judgment may match the FIRs' Excise sections.
_OTHER_STATE_EXCISE = re.compile(r"(?:Kerala|Abkari|Madhya\s+Pradesh|M\.\s?P\.|Bihar|Punjab|Bombay|Maharashtra|Gujarat|"
                                 r"Rajasthan|Uttar\s+Pradesh|U\.\s?P\.|Andhra|Tamil\s+Nadu|Haryana|Orissa|Odisha|Assam|Delhi)\s+Excise", re.I)
_KAR_EXCISE = re.compile(r"Karnataka\s+Excise|Excise\s+Act,?\s+1965|K\.\s?E\.?\s+Act|\bKE\s+Act", re.I)


def excise_scope(c, fn, court, nk):
    if not any(a == "Excise Act" for a, _ in c):
        return c
    t = texts[fn]
    kar = (court in ("karnataka_HC", "Bangalore_District_Court") or nk >= 3 or _KAR_EXCISE.search(t)) \
        and not _OTHER_STATE_EXCISE.search(t)
    return c if kar else {(("Other State Excise Act" if a == "Excise Act" else a), s): n for (a, s), n in c.items()}


pool["crim_cites"] = [excise_scope(c, fn, co, nk) for c, fn, co, nk in zip(pool.crim_cites, pool.filename, pool.court, pool.n_karnataka)]
print("excise judgments kept as Karnataka:", sum(any(a == "Excise Act" for a, _ in c) for c in pool.crim_cites),
      "| relabelled other-state:", sum(any(a == "Other State Excise Act" for a, _ in c) for c in pool.crim_cites))
pool["primary"] = pool.crim_cites.map(primary)
print("candidates with text:", len(pool), "| rescued by abbreviation:", sum(fn in rescued for fn in pool.filename))

# ── near-duplicates: against current corpus, then within the pool ────────────
ex = pickle.load(open(S + "existing_fp.pkl", "rb"))
owner = ex["owner"]
pool["fp"] = [fingerprints(texts[fn]) for fn in pool.filename]
ov = []
for fp in pool.fp:
    hits = Counter(owner[h] for h in fp if h in owner)
    best = hits.most_common(1)[0] if hits else (None, 0)
    ov.append((best[0], best[1] / max(1, len(fp))))
pool["dup_of"] = [o[0] for o in ov]
pool["dup_frac"] = [o[1] for o in ov]
dups = pool.dup_frac >= 0.30
print("near-duplicates of current corpus (>=30% shared 8-grams):", int(dups.sum()))
pool = pool[~dups]
pool["source"] = "CJPE"

# ── AILA 2019 case documents: clean full-text Supreme Court judgments ─────────
from cjpe_lib import _KARNATAKA
aila = pd.read_pickle(S + "aila.pkl")
aila = aila[(aila.crim_cites.map(len) > 0) & (aila.n_crim_terms >= 8) & aila.chars.between(2000, 150000)].copy()
for aid, body in zip(aila.aila_id, aila.body):
    texts[aid] = body
aila = pd.DataFrame({
    "filename": aila.aila_id, "court": "SupremeCourt", "year": aila.year, "label": None, "chars": aila.chars,
    "cites": [nested(c) for c in aila.cites], "crim_cites": aila.crim_cites, "n_fact_cues": aila.n_fact_cues,
    "n_crim_terms": aila.n_crim_terms, "is_bail": aila.is_bail, "is_mact": aila.is_mact, "is_quash": aila.is_quash,
    "gap_per_1k": aila.gap_per_1k, "n_karnataka": [len(_KARNATAKA.findall(t)) for t in aila.body],
    "aila_title": aila.title, "aila_case_no": aila.case_no, "source": "AILA",
})
aila["crim_cites"] = [excise_scope(c, fn, co, nk) for c, fn, co, nk in zip(aila.crim_cites, aila.filename, aila.court, aila.n_karnataka)]
aila["primary"] = aila.crim_cites.map(primary)
aila["fp"] = [fingerprints(texts[fn]) for fn in aila.filename]
ov = []
for fp in aila.fp:
    hits = Counter(owner[h] for h in fp if h in owner)
    best = hits.most_common(1)[0] if hits else (None, 0)
    ov.append((best[0], best[1] / max(1, len(fp))))
aila["dup_of"] = [o[0] for o in ov]
aila["dup_frac"] = [o[1] for o in ov]
print(f"AILA criminal candidates: {len(aila)} | near-duplicates of current corpus: {int((aila.dup_frac >= 0.30).sum())}")
aila = aila[aila.dup_frac < 0.30]
pool = pd.concat([pool, aila], ignore_index=True)

pool["q"] = [quality(r) for r in pool.itertuples()]
pool = pool.sort_values("q", ascending=False)
seen, keep = {}, []
for fn, fp in zip(pool.filename, pool.fp):
    hits = Counter(seen[h] for h in fp if h in seen)
    if hits and hits.most_common(1)[0][1] / max(1, len(fp)) >= 0.30:
        keep.append(False); continue
    for h in fp: seen.setdefault(h, fn)
    keep.append(True)
print("near-duplicates within pool:", keep.count(False))
pool = pool[keep].drop(columns=["fp"]).reset_index(drop=True)

# ── final greedy cut at the real (1x) targets ────────────────────────────────
need = {tuple(k.split("|")): v for k, v in json.load(open(S + "need1.json")).items()}

# State-law offences pooled by offence type. Karnataka Excise s.34 and Kerala Abkari s.34 are
# different provisions, so section numbers never cross states; but an illicit-liquor or gaming
# judgment from any state is a valid *factual* neighbour, and the service matches on IPC
# sections only, so these can never create a false section match. Targets: 6*sqrt(FIRs).
EXCISE_ANY, GAMING_ANY = ("Excise (any state)", "*"), ("Gaming (any state)", "*")
need[EXCISE_ANY] = 58        # 94 FIRs charge an Excise Act
need[GAMING_ANY] = 79        # 175 FIRs charge Karnataka Police Act 78/79/80/87


def pooled(p):
    p = set(p)
    if any(a in ("Excise Act", "Other State Excise Act") for a, _ in p):
        p.add(EXCISE_ANY)
    if any(a == "Gambling Act" or (a == "Karnataka Police Act" and s in ("78", "79", "80", "87")) for a, s in p):
        p.add(GAMING_ANY)
    return p


pool["primary"] = pool.primary.map(pooled)
picked, rem = select(pool, need)
sel = pool.iloc[[i for i, _, _ in picked]].copy()
sel["fills"] = [[f"{a} {s}" for a, s in c] for _, _, c in picked]
sel["pick_score"] = [round(s, 4) for _, s, _ in picked]
print("selected:", len(sel), sel.source.value_counts().to_dict(), "| unmet slots:", sum(v for v in rem.values() if v > 0))

# ── cleaning (layout only; deleted words are not reconstructed) ──────────────
_FURN = [
    # Bombay/BomHC running header: "2 of 36 Uploaded on - 28/09/2018 Downloaded on - 020619 Apeal 753 - 2.doc"
    # (CJPE often strips the dates, leaving "Uploaded on - Downloaded on -").
    re.compile(r"\s*(?:\b\d{1,3}\s+of\s+\d{1,3}\s+)?(?::::\s*)?Uploaded\s+on\s*-\s*(?:[\d/.]+\s*)?(?::::\s*)?"
               r"(?:Downloaded\s+on\s*-\s*(?:[\d/:.]+(?:\s+\d{2}:\d{2}(?::\d{2})?)?\s*)?(?:\d{1,3}\s+)?(?::::\s*)?)?"
               r"(?:[\w .,&-]{0,60}?\.docx?\b\s*)?", re.I),
    re.compile(r"\s*(?:\b\d{1,3}\s+of\s+\d{1,3}\s+)?Downloaded\s+on\s*-\s*(?:[\d/:.]+\s*)?(?:\d{1,3}\s+)?(?:[\w .,&-]{0,60}?\.docx?\b\s*)?", re.I),
    re.compile(r"\s*::: (?:Uploaded|Downloaded) on[^:]{0,40}:::\s*", re.I),
    re.compile(r"\s*\(?Downloaded\s+on\s+(?:[A-Z][a-z]{2}\s+[A-Z][a-z]{2}\s+\d{1,2}\s+)?(?:at\s+)?\d{6}\s*(?:IST\s+\d{4}|[AP]M)?\)?\s*", re.I),
    re.compile(r"\s*\(\d{1,3}\s+of\s+\d{1,3}\)\s*"),
    re.compile(r"\s*\b(?:[a-z]{1,3}\s+\d{1,3}/\d{1,3}\s+)?(?:[\w.-]{1,20}\s+){0,3}[\w.-]{1,30}\.docx?\b\s*", re.I),
    re.compile(r"\s*\bPage\s+\d{1,3}\s+of\s+\d{1,3}\b\s*", re.I),
    re.compile(r"\s*http\S*(?:judis|indiankanoon)\S*\s*", re.I),
]
_GLUED = re.compile(r"(?<=[A-Za-z0-9\)\]])\.(?=[A-Z][a-z])")      # "court.The" -> "court. The"
_GLUED_Q = re.compile(r"(?<=[a-z])\?(?=[A-Z][a-z])")


def clean(t: str) -> str:
    for rx in _FURN:
        t = rx.sub(" ", t)
    t = _GLUED.sub(". ", t)
    t = _GLUED_Q.sub("? ", t)
    t = re.sub(r"[ \t]{2,}", " ", t)
    return t.strip()


# ── titles ───────────────────────────────────────────────────────────────────
_CASE_NO = re.compile(
    r"\b((?:Criminal|Crl\.?|Cr\.)\s*(?:Appeal|A\.|Revision(?:\s+Petition)?|R\.?P\.|Petition|P\.|Misc(?:ellaneous)?\.?"
    r"(?:\s+(?:Case|Petition|Application))?|M\.?P\.|M\.?C\.|Original\s+Petition|O\.?P\.)\s*(?:\([A-Za-z.]+\)\s*)?"
    r"No[s]?\.?\s*\d{1,6}\s*(?:of|/)\s*(?:19|20)\d\d"
    r"|(?:Anticipatory\s+)?Bail\s+(?:Application|Petition)\s+No\.?\s*\d{1,6}\s*(?:of|/)\s*(?:19|20)\d\d"
    r"|Sessions\s+(?:Case|Trial)\s+No\.?\s*\d{1,6}\s*(?:of|/)\s*(?:19|20)\d\d"
    r"|S\.\s?C\.\s*No\.?\s*\d{1,6}\s*(?:of|/)\s*(?:19|20)\d\d)",
    re.I,
)
COURT_NAME = {"SupremeCourt": "Supreme Court of India", "Supreme_Court_Daily_Orders": "Supreme Court of India (order)",
              "karnataka_HC": "Karnataka High Court", "Bangalore_District_Court": "Bengaluru District Court",
              "Delhi_District_Court": "Delhi District Court", "Punjab_Harayana_HC": "Punjab & Haryana High Court",
              "Gujarati_HC": "Gujarat High Court", "MP_HC": "Madhya Pradesh High Court", "Guahati_HC": "Gauhati High Court",
              "Chattisgarh_HC_ChattisHC": "Chhattisgarh High Court", "Chattisgarh_HC": "Chhattisgarh High Court",
              "Bombay_HC_BomHC": "Bombay High Court", "Calcutta_High_Court_Appellete_Side": "Calcutta High Court",
              "Kolkata_HC": "Calcutta High Court", "Rajasthan_HC_Jodhpur": "Rajasthan High Court (Jodhpur)",
              "Jammu_and_Kashmir_High_Court_Srinagar_Bench": "J&K High Court (Srinagar)", "Andhra_HC": "Andhra Pradesh High Court"}


def court_name(c):
    if c in COURT_NAME:
        return COURT_NAME[c]
    c2 = re.sub(r"_Orders$", "", c)
    base = re.sub(r"_HC$", "", c2).replace("_", " ")
    return f"{base} High Court" + (" (order)" if c.endswith("_Orders") else "") if c2.endswith("_HC") else c.replace("_", " ")


def title(fn, court, year, text):
    m = _CASE_NO.search(text[:6000])
    where = f"{court_name(court)}, {year}" if year else court_name(court)
    if m:
        no = re.sub(r"\s+", " ", m.group(1)).strip()
        no = re.sub(r"No[s]?\.?\s*", "No. ", no, flags=re.I)
        return f"{no} ({where})"
    return f"{kind(text)} · {where}"


_KINDS = [
    (re.compile(r"Motor\s+Accidents?\s+Claims?\s+Tribunal|claim\s+petition|M\.?\s?A\.?\s?C\.?\s?T\b", re.I), "Motor accident claim"),
    (re.compile(r"anticipatory\s+bail|section\s+438", re.I), "Anticipatory bail application"),
    (re.compile(r"\bbail\b.{0,80}(?:section\s+439|regular)|section\s+439", re.I), "Bail application"),
    (re.compile(r"section\s+482|quash(?:ing)?\s+(?:of\s+)?(?:the\s+)?(?:FIR|proceedings|complaint|charge)", re.I), "Petition to quash proceedings"),
    (re.compile(r"\brevision\b", re.I), "Criminal revision"),
    (re.compile(r"\bappeal\b", re.I), "Criminal appeal"),
    (re.compile(r"\bSessions\s+(?:Case|Trial)\b|\bthe\s+accused\s+(?:is|was|stands)\s+charged", re.I), "Criminal trial"),
]


def kind(text):
    head = text[:2500]
    for rx, label in _KINDS:
        if rx.search(head):
            return label
    return "Criminal case"


# ── acts_sections in the ILPCSR format the case notebooks parse ──────────────
ACT_FULL = {"IPC": "The Indian Penal Code, 1860", "CrPC": "The Code of Criminal Procedure, 1973",
            "Evidence Act": "The Indian Evidence Act, 1872", "NDPS Act": "The Narcotic Drugs and Psychotropic Substances Act, 1985",
            "Arms Act": "The Arms Act, 1959", "Motor Vehicles Act": "The Motor Vehicles Act, 1988",
            "Dowry Prohibition Act": "The Dowry Prohibition Act, 1961", "PC Act": "The Prevention of Corruption Act, 1988",
            "SC/ST Act": "The Scheduled Castes and the Scheduled Tribes (Prevention of Atrocities) Act, 1989",
            "POCSO Act": "The Protection of Children from Sexual Offences Act, 2012", "IT Act": "The Information Technology Act, 2000",
            "NI Act": "The Negotiable Instruments Act, 1881", "Karnataka Police Act": "The Karnataka Police Act, 1963",
            "Explosive Substances Act": "The Explosive Substances Act, 1908", "Gambling Act": "Gambling Act",   # central 1867 Act or a state Act; the text often does not say which
            "Essential Commodities Act": "The Essential Commodities Act, 1955",
            "MMDR Act": "The Mines and Minerals (Development and Regulation) Act, 1957",
            "Immoral Traffic Act": "The Immoral Traffic (Prevention) Act, 1956",
            "Domestic Violence Act": "The Protection of Women from Domestic Violence Act, 2005",
            "Juvenile Justice Act": "The Juvenile Justice (Care and Protection of Children) Act",
            "Wildlife Act": "The Wild Life (Protection) Act, 1972", "Forest Act": "Forest Act",
            "Cattle Act": "The Karnataka Prevention of Cow Slaughter and Cattle Preservation Act, 1964",
            "Epidemic Diseases Act": "The Epidemic Diseases Act, 1897", "Disaster Management Act": "The Disaster Management Act, 2005"}


def act_full(a, court, nk):
    if a == "Excise Act":
        return "The Karnataka Excise Act, 1965"
    if a == "Other State Excise Act":
        return "State Excise Act (not Karnataka)"
    if a == "Explosive Substances Act":
        return None          # resolved per section in acts_sections()
    return ACT_FULL.get(a, a)


def sec_key(s):
    m = re.match(r"(\d+)(.*)", s)
    return (int(m.group(1)), m.group(2)) if m else (10**6, s)


def acts_sections(cites, rescued_c, court, nk):
    allc = Counter()
    for a, secs in cites.items():
        for s, n in secs.items():
            allc[(a, s)] += n
    for (a, s), n in rescued_c.items():
        allc[(a, s)] += n
    def name(a, s):
        if a == "Explosive Substances Act":   # judgments and FIRs both blur the 1884 and 1908 Acts
            return "The Explosive Substances Act, 1908" if s in {"3", "4", "5", "6"} else "The Explosives Act, 1884"
        return act_full(a, court, nk)
    parts = [f"Section {s} of {name(a, s)}" for (a, s) in sorted(allc, key=lambda k: (k[0] != "IPC", k[0], sec_key(k[1])))]
    return " | ".join(parts)


from paragraphs import paragraphize, aila_paragraphs
sel["text"] = [aila_paragraphs(clean(texts[fn])) if src == "AILA" else paragraphize(clean(texts[fn]))
               for fn, src in zip(sel.filename, sel.source)]
sel["title"] = [f"{at} (Supreme Court of India, {y})" if src == "AILA" and y else (f"{at} (Supreme Court of India)" if src == "AILA" else title(fn, c, y, t))
                for fn, c, y, t, src, at in zip(sel.filename, sel.court, sel.year, sel.text, sel.source, sel.get("aila_title", pd.Series([None]*len(sel), index=sel.index)))]
def scoped_all(cites, crim):
    """All Act-bound citations (CrPC, Evidence included), with excise relabelled as scoped above."""
    other = any(a == "Other State Excise Act" for a, _ in crim)
    out = {}
    for a, secs in cites.items():
        a2 = "Other State Excise Act" if (a == "Excise Act" and other) else a
        out.setdefault(a2, {}).update(secs)
    return out


sel["acts_sections"] = [acts_sections(scoped_all(c, cc), rescued.get(fn, {}), co, nk)
                        for c, cc, fn, co, nk in zip(sel.cites, sel.crim_cites, sel.filename, sel.court, sel.n_karnataka)]
sel["primary_sections"] = [" | ".join(f"{a} {s}" for a, s in sorted(p)) for p in sel.primary]
sel["outcome"] = sel.label.map({"1": "accepted", "0": "rejected"}).fillna("")
sel["karnataka"] = sel.court.isin(["karnataka_HC", "Bangalore_District_Court"]) | (sel.n_karnataka >= 3)
sel["doc_type"] = ["MACT claim" if m else "bail" if b and ch < 8000 else "quashing (s.482)" if q and ch < 8000 else "judgment"
                   for m, b, q, ch in zip(sel.is_mact, sel.is_bail, sel.is_quash, sel.chars)]

import os
os.makedirs(OUT_DIR, exist_ok=True)
sel[["title", "text", "acts_sections"]].to_csv(f"{OUT_DIR}/ADDITIONS.csv", index=False)
meta = sel[["source", "filename", "title", "court", "year", "outcome", "doc_type", "karnataka", "primary_sections", "fills",
            "gap_per_1k", "n_fact_cues", "chars", "q", "pick_score", "dup_frac", "dup_of"]].rename(
    columns={"filename": "source_id", "gap_per_1k": "missing_word_traces_per_1k", "q": "quality"})
meta["fills"] = meta.fills.map(" | ".join)
meta.to_csv(f"{OUT_DIR}/ADDITIONS_meta.csv", index=False)
json.dump({f"{a}|{s}": {"need": need[(a, s)], "filled": need[(a, s)] - max(0, rem[(a, s)])} for (a, s) in need},
          open(f"{OUT_DIR}/coverage.json", "w"), indent=1)
sel.to_pickle(S + "selected.pkl")
print("wrote", OUT_DIR)
