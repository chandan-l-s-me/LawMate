"""Feature extraction for the CJPE dump: statutory citations, criminal signal, text quality.

A section is only recorded when the citation names its Act ("Section 302 IPC",
"Sections 323, 324 r/w 34 of the Indian Penal Code", "u/s 20 NDPS Act"). Bare numbers
next to "Section" are ignored: in this corpus they are as often case numbers or
sub-sections of an unnamed Act as they are penal sections.
"""
from __future__ import annotations

import hashlib
import re
from collections import Counter

# ── Acts ─────────────────────────────────────────────────────────────────────
# Order matters: longer / more specific names first. CJPE drops some '/' and '.'
# characters ("u s" for "u/s", "S o" for "S/o"), so abbreviations allow gaps.
ACTS = [
    ("CrPC", r"(?:Code\s+of\s+Criminal\s+Procedure|Criminal\s+Procedure\s+Code|Cr\.?\s?P\.?\s?C\b\.?|Cr\.\s?P\.\s?Code)"),
    ("IPC", r"(?:Indian\s+Penal\s+Code|Penal\s+Code|I\.\s?P\.\s?C\b\.?|IPC\b)"),
    ("BNS", r"(?:Bharatiya\s+Nyaya\s+Sanhita|BNS\b)"),
    ("NDPS Act", r"(?:Narcotic\s+Drugs\s+(?:and|&)\s+Psychotropic\s+Substances\s+Act|N\.?\s?D\.?\s?P\.?\s?S\.?\s+Act|NDPS\b)"),
    ("NI Act", r"(?:Negotiable\s+Instruments?\s+Act|N\.\s?I\.?\s+Act|NI\s+Act)"),
    ("Motor Vehicles Act", r"(?:Motor\s+Vehicles?\s+Act|M\.\s?V\.?\s+Act|MV\s+Act)"),
    ("Arms Act", r"(?:Arms\s+Act)"),
    ("Dowry Prohibition Act", r"(?:Dowry\s+Prohibition\s+Act|D\.\s?P\.?\s+Act|DP\s+Act)"),
    ("PC Act", r"(?:Prevention\s+of\s+Corruption\s+Act|P\.\s?C\.?\s+Act|PC\s+Act)"),
    ("SC/ST Act", r"(?:Scheduled\s+Castes?\s+(?:and|&)\s+(?:the\s+)?Scheduled\s+Tribes?\s*\(?\s*Prevention\s+of\s+Atrocities\s*\)?\s+Act|S\.?\s?C\.?\s?(?:/|and|&)?\s?S\.?\s?T\.?\s*(?:\(\s*(?:Prevention\s+of\s+Atrocities|P\.?\s?O\.?\s?A\.?)\s*\)\s*)?(?:Amendment\s+)?Act|Atrocities\s+Act|SC\s*/?\s*ST\s+Act)"),
    ("POCSO Act", r"(?:Protection\s+of\s+Children\s+from\s+Sexual\s+Offences\s+Act|POCSO\b)"),
    ("IT Act", r"(?:Information\s+Technology\s+Act)"),                     # 'I.T. Act' is Income Tax here
    ("Evidence Act", r"(?:(?:Indian\s+)?Evidence\s+Act)"),
    ("Excise Act", r"(?:(?:Karnataka|Abkari|Bihar|Punjab|Bombay|Kerala|U\.?\s?P\.?|M\.?\s?P\.?|Rajasthan|Andhra\s+Pradesh|Tamil\s+Nadu|Madhya\s+Pradesh|Uttar\s+Pradesh|Haryana)?\s*Excise\s+Act|Abkari\s+Act)"),
    ("Karnataka Police Act", r"(?:Karnataka\s+Police\s+Act|K\.\s?P\.\s?Act|KP\s+Act)"),
    ("Explosive Substances Act", r"(?:Explosive\s+Substances\s+Act)"),
    ("Gambling Act", r"(?:(?:Public\s+)?Gambling\s+Act)"),
    ("Epidemic Diseases Act", r"(?:Epidemic\s+Diseases\s+Act)"),
    ("Disaster Management Act", r"(?:Disaster\s+Management\s+Act)"),
    ("MMDR Act", r"(?:Mines\s+and\s+Minerals\s*\(?\s*(?:Development\s+and\s+Regulation|Regulation\s+(?:and|of)\s+Development)\s*\)?\s+Act|MMDR\s+Act)"),
    ("Immoral Traffic Act", r"(?:Immoral\s+Traffic\s*\(?\s*Prevention\s*\)?\s+Act|I\.?\s?T\.?\s?P\.?\s+Act|ITPA\b)"),
    ("Domestic Violence Act", r"(?:Protection\s+of\s+Women\s+from\s+Domestic\s+Violence\s+Act|D\.?\s?V\.?\s+Act)"),
    ("Juvenile Justice Act", r"(?:Juvenile\s+Justice\s*\(?[^)]{0,40}\)?\s+Act|J\.?\s?J\.?\s+Act)"),
    ("Wildlife Act", r"(?:Wild\s*Life\s*\(?\s*Protection\s*\)?\s+Act)"),
    ("Forest Act", r"(?:(?:Indian|Karnataka)\s+Forest\s+Act)"),
    ("Essential Commodities Act", r"(?:Essential\s+Commodities\s+Act|E\.?\s?C\.?\s+Act)"),
    ("Cattle Act", r"(?:(?:Karnataka\s+)?Prevention\s+of\s+(?:Cow\s+)?Slaughter\s+(?:and\s+)?(?:Cattle\s+Preservation\s+)?Act)"),
]
_ACT_ALT = "|".join(f"(?P<a{i}>(?i:{p}))" for i, (_, p) in enumerate(ACTS))
_ACT_NAMES = [n for n, _ in ACTS]

# ── citations ────────────────────────────────────────────────────────────────
_KW = r"(?i:\bSections?\b|\bSecs?\b\.?|\bSs\b\.?|\bS\.(?=\s*\d)|\bu\s?/?\s?ss?\b\.?(?=\s*\d)|\bunder\s+section\b)"
_SEC = r"\d{1,3}(?:\s?-?\s?[A-Z]{1,2}(?![A-Za-z]))?(?:\s?\(\s?[0-9A-Za-z]{1,3}(?:-[0-9A-Za-z]{1,2})?\s?\))*(?:[\s,-]*(?i:Part)[\s-]*I{1,2}\b)?"
# Atomic: once a separator is read it is never re-split. Without this, the optional
# whitespace on both sides of every comma lets the engine try 2^n splits of an
# n-item list that is not followed by an Act name (IPC s.40 quotes a 34-item list).
_SEP = (r"(?>(?i:\s*,\s*(?:(?:and|or|&|read\s+with|r\s?/?\s?w\.?)\s*)?|\s*/\s*|\s*&\s*|"
        r"\s+(?:and|or|read\s+with|r\s?/?\s?w\.?|with|to|along\s+with)\s+)"
        r"(?:(?:Sections?|Secs?\.?|Ss\.?|S\.)\s*)?)")
_CITE = re.compile(
    rf"{_KW}\s*(?P<list>{_SEC}(?:{_SEP}{_SEC})*)\s*,?\s*(?i:of\s+(?:the\s+)?|of\s+said\s+|,\s*)?(?:{_ACT_ALT})",
)
_SEC_TOKEN = re.compile(_SEC)


_NORM = re.compile(r"(\d{1,3})\s?-?\s?(?:\(\s?([A-Z]{1,2})\s?\)|([A-Z]{1,2})(?![a-z]))?")


def normalise_section(token: str) -> str:
    """The section's identity: its number plus a capital-letter suffix written directly
    after it (304A, 304-A, 304(A), 498A). Same rule as integrated/backend/pipeline.py.

    Everything after that is a subdivision and is dropped: numeric sub-sections
    (376(1), 13(2)) and the clauses that follow them (25(1)(b), 20(b)(ii)(C), 3(1)(x)).
    Merging those letters would invent sections — 25(1)(b) is not section 25B.
    """
    m = _NORM.match(str(token).strip())
    if not m:
        return ""
    return m.group(1) + (m.group(2) or m.group(3) or "")


# Highest section number in each Act (approximate, generous). A number beyond it cannot be a
# section of that Act: it was carried into the list from a neighbouring citation whose Act name
# CJPE deleted ("Sections 307, 436 and 9B of the Explosives Act" -- 307/436 are IPC).
MAX_SECTION = {"IPC": 511, "CrPC": 484, "BNS": 358, "Evidence Act": 167, "NDPS Act": 83, "NI Act": 147,
               "Motor Vehicles Act": 217, "Arms Act": 46, "Dowry Prohibition Act": 10, "PC Act": 31, "SC/ST Act": 23,
               "POCSO Act": 46, "IT Act": 90, "Excise Act": 80, "Karnataka Police Act": 170, "Explosive Substances Act": 17,
               "Gambling Act": 18, "Epidemic Diseases Act": 4, "Disaster Management Act": 79, "MMDR Act": 33,
               "Immoral Traffic Act": 25, "Domestic Violence Act": 37, "Juvenile Justice Act": 112, "Wildlife Act": 66,
               "Forest Act": 90, "Essential Commodities Act": 16, "Cattle Act": 17}

# A second list straight after a complete citation, with no "Section" keyword of its own:
# "Sections 302 IPC and 25, 27 of the Arms Act".
_CONT = re.compile(
    rf"(?i:\s*(?:,\s*)?(?:and|&|,|r\s?/?\s?w\.?|read\s+with|with|along\s+with)\s*)(?:(?i:Sections?|Secs?\.?|Ss\.?|S\.)\s*)?"
    rf"(?P<list>{_SEC}(?:{_SEP}{_SEC})*)\s*,?\s*(?i:of\s+(?:the\s+)?|,\s*)?(?:{_ACT_ALT})"
)


def _act_of(m):
    return next(_ACT_NAMES[i] for i in range(len(ACTS)) if m.group(f"a{i}"))


def _add(out, act, listing):
    cap = MAX_SECTION.get(act, 999)
    for tok in _SEC_TOKEN.findall(listing):
        s = normalise_section(tok)
        if s and len(s) <= 5 and s[0] != "0" and int(re.match(r"\d+", s).group(0)) <= cap:
            out[(act, s)] += 1


def citations(text: str) -> Counter:
    """Counter of (act, section) -> number of citations in the text."""
    out: Counter = Counter()
    for m in _CITE.finditer(text):
        _add(out, _act_of(m), m.group("list"))
        pos = m.end()
        for _ in range(4):                      # chained continuations
            c = _CONT.match(text, pos)
            if not c:
                break
            _add(out, _act_of(c), c.group("list"))
            pos = c.end()
    return out


# ── criminal signal ──────────────────────────────────────────────────────────
_CRIM = re.compile(
    r"\b(?:accused|prosecution|prosecutrix|convict(?:ed|ion)?|acquit(?:ted|tal)?|F\.?\s?I\.?\s?R\b|"
    r"charge[\s-]?sheet|police\s+station|sessions\s+(?:judge|court|case)|bail|offen[cs]es?|"
    r"complainant|deceased|investigating\s+officer|injur(?:y|ies|ed)|witness(?:es)?|P\.\s?W\.?\s?\d)",
    re.I,
)
_FACT_CUE = re.compile(
    r"(?:case\s+of\s+the\s+prosecution|prosecution\s+case|brief\s+facts|facts\s+of\s+the\s+case|"
    r"lodged\s+(?:a\s+|an\s+)?(?:complaint|F\.?I\.?R|report)|registered\s+(?:a\s+)?(?:case|crime)|"
    r"on\s+the\s+(?:night|morning|evening|date)\s+of|at\s+about\s+\d)",
    re.I,
)
_BAIL = re.compile(r"\b(?:anticipatory\s+bail|section\s+438|regular\s+bail|section\s+439|grant\s+of\s+bail)\b", re.I)
_MACT = re.compile(r"\b(?:Motor\s+Accidents?\s+Claims?\s+Tribunal|M\.?\s?A\.?\s?C\.?\s?T\b|claim\s+petition)", re.I)
_QUASH = re.compile(r"\b(?:section\s+482|inherent\s+(?:powers?|jurisdiction))\b", re.I)

# ── text quality ─────────────────────────────────────────────────────────────
# CJPE deleted words from the source text ("the judgment and of the trial court",
# "Article 227 of the of India"). A determiner directly followed by a preposition,
# conjunction or auxiliary is the clearest trace of a deletion in English prose.
_GAP = re.compile(
    r"\b(?:the|a|an)\s+(?:of|to|in|by|and|or|is|was|were|are|has|have|had|with|for|on|at|as|from|"
    r"that|which|be|been|under|dated|the|a|an|this|his|her|their|it|not|no)\b"
    r"|\b(?:of|to|by|with|from)\s+(?:of|to|by|with|from|is|was|were|are)\b",
    re.I,
)
_WORD = re.compile(r"[A-Za-z]+")
_KARNATAKA = re.compile(
    r"\b(?:Karnataka|Bengaluru|Bangalore|Mysuru|Mysore|Belagavi|Belgaum|Dharwad|Hubballi|Hubli|Mangaluru|Mangalore|"
    r"Kalaburagi|Gulbarga|Ballari|Bellary|Vijayapura|Bijapur|Shivamogga|Shimoga|Tumakuru|Tumkur|Davanagere|Udupi|"
    r"Hassan|Mandya|Chikkamagaluru|Raichur|Bidar|Bagalkot|Gadag|Haveri|Kolar|Chitradurga|Dakshina\s+Kannada|Kodagu)\b"
)
_PAGE_FURNITURE = re.compile(r"Uploaded\s+on\s*-|Downloaded\s+on\s*-|Page\s+\d+\s+of\s+\d+|http\S*judis", re.I)


def features(filename: str, text: str, label: str) -> dict:
    words = _WORD.findall(text)
    nw = max(1, len(words))
    cites = citations(text)
    by_act: dict[str, Counter] = {}
    for (a, s), n in cites.items():
        by_act.setdefault(a, Counter())[s] += n
    m = re.match(r"(.+?)_((?:1[89]|20)\d\d)(?:_|$)", filename)
    court = m.group(1) if m else filename.rsplit("_", 1)[0]
    year = int(m.group(2)) if m else 0
    head = re.sub(r"\W+", " ", text[:3000].lower()).strip()
    return {
        "filename": filename,
        "court": court,
        "year": year,
        "label": label,
        "chars": len(text),
        "words": nw,
        "cites": {a: dict(c) for a, c in by_act.items()},
        "n_ipc": sum(by_act.get("IPC", {}).values()),
        "n_crim_terms": len(_CRIM.findall(text)),
        "n_fact_cues": len(_FACT_CUE.findall(text)),
        "is_bail": bool(_BAIL.search(text)),
        "is_mact": bool(_MACT.search(text)),
        "is_quash": bool(_QUASH.search(text)),
        "gap_per_1k": round(1000 * len(_GAP.findall(text)) / nw, 2),
        "furniture": len(_PAGE_FURNITURE.findall(text)),
        "n_karnataka": len(_KARNATAKA.findall(text)),
        "ascii_ratio": round(sum(c.isascii() for c in text[:20000]) / max(1, min(len(text), 20000)), 4),
        "head_hash": hashlib.md5(head.encode()).hexdigest()[:16],
        "full_hash": hashlib.md5(re.sub(r"\W+", "", text.lower()).encode()).hexdigest()[:16],
    }
