"""Turn a corpus judgment into something a lawyer can read.

Two products from the same cleaned text:

- `excerpt()`  — a passage that starts where the case's substance starts (what the
  proceeding is and what happened), for the results list.
- `reading_view()` — the whole judgment as clean paragraphs, for the full reader.

Why this exists: the corpus's precomputed `facts_segment` was chosen by a scoring
heuristic that, for 412 of the 2,122 searchable judgments (19.4%), landed on a form
field, cause title or court header — e.g. "a) Date of commission of the offence :
18.07.2016" — and the app showed that as the excerpt. This reads the full text instead.

Source-text problems handled here, all measured on the corpus:
- page marks left in by PDF extraction ("2 of 7 [ENTITY] Vs. [ENTITY] FIR No. 284/16",
  "Page2of11", "- 3 -", "http: www.judis.nic.in");
- paragraphs broken at line ends (21% end mid-sentence) — rejoined;
- the anonymiser writing [CASE NUMBER] inside times and dates ("3[CASE NUMBER]30
  P[CASE NUMBER]M" for "3.30 P.M.") — the separator is restored.
Redaction placeholders ([ENTITY], [SECTION], [ACT], [PRECEDENT], [CASE NUMBER]) are
kept as-is; the frontend renders them as labelled tokens.
"""
from __future__ import annotations

import re
from functools import lru_cache

# ── page furniture ───────────────────────────────────────────────────────────
_PAGE_ONLY = re.compile(
    r"^\s*(?:-\s*)?(?:page\s*)?\d{1,4}\s*(?:of|/)\s*\d{1,4}\s*(?:-\s*)?$"   # "3 of 11", "Page2of11"
    r"|^\s*[-:#\s\d]{1,12}$"                                                  # "- : 5 : -", "- 3 -"
    r"|^.{0,120}-\s*Page\s*\d+\s*of\s*\d+\s*-?\s*$"                           # "X v. Y - Page 2 of 9 -"
    r"|^\s*https?:?\s*/*\s*www\.\S+\s*$",                                     # "http: www.judis.nic.in"
    re.IGNORECASE,
)
_PAGE_PREFIX = re.compile(r"^\s*(?:page\s*)?\d{1,4}\s*of\s*\d{1,4}\s+", re.IGNORECASE)
# The running title that follows a page mark: "[ENTITY] Vs. [ENTITY] FIR No. 284/16 ".
_RUNNING_TITLE = re.compile(
    r"^.{0,90}?\b(?:vs?\.?|versus)\s.{0,70}?\b(?:no\.?|fir|case)\s*[\w./-]*\d[\w./-]*\s+",
    re.IGNORECASE,
)
_JUNK = re.compile(r"^[\W_]{0,4}$|^(?:and|or|the|a)$", re.IGNORECASE)   # "'", ",", "and"
# A page mark spliced into a sentence where a page break fell mid-line: "quashed by the
# High 2 of 4 Court", "criminal 3 of 4 proceedings" (652 occurrences in the corpus).
_PAGE_INLINE = re.compile(r"(?<=\S) (\d{1,3}) of (\d{1,3})(?= )")
# Genuine "N of M" uses that must survive: "Section 2 of 3", "2 of 3 accused".
_INLINE_KEEP_BEFORE = re.compile(
    r"(?:section|sub-section|clause|rule|article|para|paragraph|item|serial|entry|no\.?|order|"
    r"schedule|sec\.?|s\.|u/s|chapter|part|annexure|exhibit|ex\.?|page)$",
    re.IGNORECASE,
)
_INLINE_KEEP_AFTER = re.compile(
    r"\s(?:accused|witness|witnesses|persons?|years?|months?|days?|them|these|those|such|the)\b",
    re.IGNORECASE,
)


def _drop_inline_page_marks(p: str) -> str:
    def repl(m: re.Match) -> str:
        a, b = int(m.group(1)), int(m.group(2))
        before = p[:m.start()].rsplit(" ", 1)[-1]
        if a > b or b > 99 or _INLINE_KEEP_BEFORE.search(before) or _INLINE_KEEP_AFTER.match(p, m.end()):
            return m.group(0)
        return ""
    return _PAGE_INLINE.sub(repl, p)

# ── anonymiser repairs ───────────────────────────────────────────────────────
_CASENO_IN_DIGITS = re.compile(r"(?<=\d)\[CASE NUMBER\](?=\d)")
_CASENO_IN_ABBREV = re.compile(r"(?<=\b[A-Z])\[CASE NUMBER\](?=[A-Z]\b|\s|$)")

# ── encoding repairs ─────────────────────────────────────────────────────────
# Windows-1252 punctuation that lost its high bit and was then written out escaped:
# "person\x12s" is "person’s", "(\x13CAW\x14 for short)" is "(“CAW” for short)". The
# corpus also has escaped apostrophes ("[ENTITY]\'s", 1,311) and stray backslashes at
# line ends (2,648).
_CP1252 = {r"\x11": "‘", r"\x12": "’", r"\x13": "“", r"\x14": "”", r"\x16": "–", r"\x17": "—", r"\x05": " "}
_CP1252_ESCAPE = re.compile(r"\\x(?:1[1-4]|1[67]|05)")
_STRAY_BACKSLASH = re.compile(r"\\(?=['\s]|$)")
# An apostrophe lost to an escaped line break: "Hon\⏎⏎ble", "person\⏎⏎s" (about 300),
# or to a bare break, a space or a backtick in "Hon’ble" alone (about 160).
_APOSTROPHE_BREAK = re.compile(r"(?<=\w)\\\n\s*(?=(?:s|t|ble|ll|re|ve|d|m)\b)")
_HONBLE = re.compile(r"\bHon[\s`]+ble\b")

# ── structure ────────────────────────────────────────────────────────────────
_TERMINAL = re.compile(r"[.?!:;\"'”’)\]]\s*$")
_CONNECTOR_END = re.compile(
    r"\b(?:and|or|the|of|to|by|under|with|in|a|an|that|which|for|on|at|as|from|is|was|were|"
    r"has|had|his|her|their|its|said|this|these|vide|u/s|sec\.?|section|no\.?)\s*$",
    re.IGNORECASE,
)
# Splits the rule above misses: a break straight after an attached hyphen ("FIR (Ex.P-" /
# "1) was lodged", "(PW-" / "12)") and after an abbreviation that takes a number or a
# name ("a sum of Rs." / "25,000/-", "S/o Sh." / "[ENTITY]"). The next paragraph must
# open like a continuation, so statute lists ("then-" / "(a) the …") stay apart, and an
# abbreviation that opens a sentence ("detention ? No." / "6. Assuming …") is not one.
_HYPHEN_END = re.compile(r"(?<=[A-Za-z0-9.])-$")
_ABBREV_END = re.compile(
    r"(?<![?.!]\s)\b(?:Rs|Nos?|Ex|Exh|Exts?|Sh|Smt|Mr|Mrs|Ms|Dr|vs|v|u/s|Sec|Secs|Art|Cr|Crl|S|Hon'?ble)\.$"
)
_CONTINUATION = re.compile(r"^[\da-z\[]")

_BOILERPLATE = re.compile(
    r"^\s*(?:"
    r"\(?[a-z]{1,3}\)\s.{0,140}?\s:\s"                       # form fields "a) Date of ... : ..."
    r"|in the (?:high |supreme |sessions |district )?court\b"
    r"|(?:the )?(?:high|supreme) court of\b"
    r"|before\b|coram\b|present\s*:|hon'?ble\b|the hon'?ble\b|justice\b"
    r"|(?:criminal|civil) (?:appellate|original|revisional|miscellaneous) jurisdiction"
    r"|(?:crl|cr|crm|cra|crr|crwp|wp|w\.p|bail|cc|sc|ss|cs|fir)[\s.\-/(]*(?:m\.?|a\.?|no\.?|appln|appl)?[\s.\-/]*\d"
    r"|(?:criminal|civil) (?:appeal|revision|petition|misc)\.?\s*(?:no|nos)\b"
    r"|date of (?:institution|decision|judgment|judgement|hearing|order|filing|commission|offence|arrest|reserving|pronouncement)"
    r"|(?:reserved|pronounced|decided|delivered|heard) on\b|judgment (?:reserved|pronounced|delivered)"
    r"|through\s*:|counsel for\b|for the (?:petitioner|respondent|appellant|state|complainant|accused)"
    r"|(?:\.{2,}|…)\s*(?:petitioner|respondent|appellant|complainant|accused)"
    r"|versus\b|vs\.?\s*$|v/s\b"
    r"|\[ENTITY\],?\s*j\.?\s*$|\[ENTITY\]\s*$"
    r"|(?:j\s*u\s*d\s*g\s*m\s*e\s*n\s*t|o\s*r\s*d\s*e\s*r|judgment|judgement|order|common order|oral judgment)\s*:?\s*$"
    r")",
    re.IGNORECASE,
)
_ADVOCATE = re.compile(r"\badvocates?\b|\bcounsel\b.*\bfor\b|\bA\.?P\.?P\b|\bAddl\.?\s*P\.?P\b", re.IGNORECASE)
# Courtroom procedure rather than case substance: "I heard learned counsel finally at
# the admission stage…", "Leave granted.", "Issue notice." A paragraph that opens this
# way and stays short is skipped when looking for where the substance starts.
_PROCEDURAL = re.compile(
    r"^\s*\d{0,3}\.?\s*(?:(?:i|we)\s+(?:have\s+)?heard|heard\s+(?:the\s+)?(?:learned|ld\.)|leave granted"
    r"|issue notice|admit\b|with the consent of|by consent of|list (?:the|this|after)|rule\b"
    r"|the (?:matter|case) (?:is|was) (?:taken up|heard|listed))",
    re.IGNORECASE,
)
# Reporter byline in front of the first sentence of a judgment.
_DELIVERED_BY = re.compile(
    r"^.{0,40}?(?:the\s+)?judgment of the court was delivered by\s+[^-–—:]{2,70}?[-–—:]+\s*", re.IGNORECASE
)

# Explicit openings of the factual narrative.
_FACTS_CUE = re.compile(
    r"\b(?:brief facts|facts of the (?:prosecution )?case|facts,? in (?:brief|short)|in brief,? the facts"
    r"|factual (?:matrix|background|aspects?)|case of the prosecution|prosecution case|prosecution story"
    r"|story of the prosecution|succinctly,? (?:stated|put)|briefly,? (?:stated|put|narrated)|stated briefly"
    r"|the facts (?:giving rise|leading|necessary|relevant|are|which|of)|relevant facts|facts are that"
    r"|as per the prosecution|according to the prosecution|it is alleged|it was alleged"
    r"|(?:as per|according to) the allegations|allegations (?:made )?in the (?:fir|complaint|first information report))",
    re.IGNORECASE,
)
# A bare "allegation" is not used as a cue: "Respondent No. 1 filed reply denying each
# and every allegation" would otherwise pull the excerpt five paragraphs past the facts.
FACTS_CUE_WINDOW = 4          # substantive paragraphs within which a facts cue may move the start
# Openings that say what the proceeding is — worth keeping in front of the facts.
_PROCEEDING_CUE = re.compile(
    r"\b(?:this|the present|instant) (?:criminal |regular |second )?(?:appeal|petition|revision|application|"
    r"bail application|case|complaint|writ)\b|\bfiled (?:under|for|against|by)\b|\bdirected against\b"
    r"|\bseeking\b|\bquash(?:ing)?\b|\bchalleng|\bassail",
    re.IGNORECASE,
)


# Old Supreme Court reports (127 documents) open with a reporter's block packed into
# one paragraph: "PETITIONER: X Vs. RESPONDENT: Y DATE OF JUDGMENT: … BENCH: …
# CITATION: … ACT: … HEADNOTE: …". The headnote is the reporter's own summary of the
# case, which makes it the best excerpt those judgments can have.
_REPORTER_LABEL = re.compile(
    r"\b(PETITIONER|RESPONDENT|BENCH|CITATION|CITATOR INFO|ACT|HEADNOTE|JUDGMENT)\s*:"
    r"|\b(DATE OF JUDGMENT)\s*:?"
)
# Some entries are bare statute text rather than judgments ("Punishment for dacoity.
# Whoever commits dacoity shall be punished …"); they are labelled, not dressed up.
_STATUTE = re.compile(
    r"^[A-Z][^.\n]{2,110}\.\s*(?:\(\d+\)\s*)?(?:Whoever|If|When|Where|Any|No|Nothing|Every|The|Notwithstanding|A |An )"
    r"|shall be punished with|Rep\. by|Subs\. by|Ins\. by",
)


def _parse_reporter(block: str) -> dict | None:
    if not block.lstrip().startswith("PETITIONER"):
        return None
    marks = [(m.group(1) or m.group(2), m.start(), m.end()) for m in _REPORTER_LABEL.finditer(block)]
    fields: dict[str, str] = {}
    for i, (label, _, end) in enumerate(marks):
        stop = marks[i + 1][1] if i + 1 < len(marks) else len(block)
        value = block[end:stop].strip(" .;,")
        key = label.lower().replace(" ", "_")
        if key == "petitioner":
            value = re.sub(r"\s*\bV(?:s|ersus)?\.?\s*$", "", value, flags=re.I).strip(" .")
        if key == "bench" and "bench" in fields:      # second BENCH lists the full bench
            fields["author"] = fields["bench"]
        if value:
            fields[key] = value
    return fields if "petitioner" in fields else None


def classify(text: str, title: str = "") -> str:
    """'reported' (Supreme Court report with a reporter's block), 'statute' (bare
    statutory text, not a judgment) or 'judgment'."""
    t = (text or "").lstrip()
    if t.startswith("PETITIONER"):
        return "reported"
    if len(t) < 1500 and (not title or title.strip() == "(untitled)") and _STATUTE.search(t[:600]):
        return "statute"
    return "judgment"


def _repair(p: str) -> str:
    p = _CP1252_ESCAPE.sub(lambda m: _CP1252[m.group(0)], p)
    p = _STRAY_BACKSLASH.sub("", p)
    p = _CASENO_IN_DIGITS.sub(".", p)
    p = _CASENO_IN_ABBREV.sub(".", p)
    p = _drop_inline_page_marks(p)
    return re.sub(r"[ \t]+", " ", p).strip()


def _strip_page_prefix(p: str) -> str:
    m = _PAGE_PREFIX.match(p)
    if not m:
        return p
    rest = p[m.end():]
    t = _RUNNING_TITLE.match(rest)
    return rest[t.end():] if t else rest


def clean_paragraphs(text: str) -> list[str]:
    """Paragraphs with page furniture removed and line-broken sentences rejoined."""
    if not isinstance(text, str) or not text.strip():
        return []
    text = _HONBLE.sub("Hon’ble", _APOSTROPHE_BREAK.sub("’", text))
    raw = [_strip_page_prefix(p.strip()) for p in re.split(r"\n\s*\n", text)]
    raw = [_repair(p) for p in raw]
    raw = [p for p in raw if p and not _PAGE_ONLY.match(p) and not _JUNK.match(p)]

    out: list[str] = []
    for p in raw:
        if out:
            prev = out[-1]
            if _CONTINUATION.match(p) and _HYPHEN_END.search(prev):
                out[-1] = prev + p
                continue
            if _CONTINUATION.match(p) and _ABBREV_END.search(prev):
                out[-1] = f"{prev} {p}"
                continue
            continues = (
                not _TERMINAL.search(prev)
                and (p[:1].islower() or _CONNECTOR_END.search(prev) or p[:1] in ",;)")
            )
            if continues:
                out[-1] = f"{prev} {p}"
                continue
        out.append(p)
    # Again after rejoining: a page break can fall exactly where a line was split.
    return [_drop_inline_page_marks(p) for p in out]


def _is_boilerplate(p: str) -> bool:
    if len(p) < 60:
        return True
    if _BOILERPLATE.match(p):
        return True
    if len(p) < 220 and _ADVOCATE.search(p):
        return True
    letters = re.sub(r"[^A-Za-z]", "", p)
    return len(p) < 160 and letters.isupper()          # all-caps headings and cause titles


def _is_substantive(p: str) -> bool:
    """Reads like prose: long enough, contains a sentence, mostly lower-case words."""
    if _is_boilerplate(p) or len(p) < 140:
        return False
    if len(p) < 400 and _PROCEDURAL.match(p):
        return False
    words = re.findall(r"[A-Za-z]{3,}", p)
    lower = sum(1 for w in words if w.islower())
    return len(words) >= 18 and lower / max(len(words), 1) > 0.55


def substance_start(paras: list[str]) -> int:
    """Index of the paragraph where the case's substance begins."""
    substantive = [i for i, p in enumerate(paras) if _is_substantive(p)]
    if not substantive:
        long_ = [i for i, p in enumerate(paras) if len(p) >= 80]
        return long_[0] if long_ else 0

    first = substantive[0]
    # An explicit facts opening shortly after the first prose paragraph is the better
    # start — unless that first paragraph is a short statement of what the proceeding
    # is, which is worth keeping in front of the facts.
    for i in substantive[:FACTS_CUE_WINDOW]:
        if _FACTS_CUE.search(paras[i][:260]):
            if i == first:
                return i
            if len(paras[first]) <= 450 and _PROCEEDING_CUE.search(paras[first]):
                return first
            return i
    return first


def _cut(text: str, limit: int) -> tuple[str, bool]:
    if len(text) <= limit:
        return text, False
    window = text[:limit + 250]
    ends = [m.end() for m in re.finditer(r"[.?!][\"'”’)]?\s", window) if m.end() >= limit * 0.6]
    if ends:
        return window[:ends[0]].rstrip(), True
    return text[:limit].rsplit(" ", 1)[0].rstrip(" ,;:"), True


@lru_cache(maxsize=4096)
def excerpt(text: str, title: str = "", limit: int = 1100) -> str:
    """A passage from where the substance starts, ending on a sentence boundary. For a
    reported Supreme Court judgment, the reporter's headnote."""
    paras = clean_paragraphs(text)
    if not paras:
        return ""
    reporter = _parse_reporter(paras[0])
    if reporter and reporter.get("headnote"):
        body, cut = _cut(reporter["headnote"], limit)
        return body + (" …" if cut else "")
    if reporter:
        paras = paras[1:] or paras
    start = 0 if classify(text, title) == "statute" else substance_start(paras)
    parts, size = [], 0
    for p in paras[start:]:
        if not parts:
            p = _DELIVERED_BY.sub("", p, count=1) or p
        parts.append(p)
        size += len(p) + 2
        if size >= limit:
            break
    body, cut = _cut("\n\n".join(parts), limit)
    remaining = sum(len(p) for p in paras[start:]) > len(body) + 5
    return body + (" …" if cut or remaining else "")


def reading_view(text: str, title: str = "") -> dict:
    """The full judgment as clean paragraphs, plus where its substance begins so the
    reader can open there and set the cause title and court header apart. A reported
    judgment's packed reporter block comes back as structured fields instead."""
    paras = clean_paragraphs(text)
    kind = classify(text, title)
    reporter = _parse_reporter(paras[0]) if paras else None
    if reporter:
        body = paras[1:]
        lead = reporter.pop("judgment", "")
        if lead:
            body = [lead] + body
        keep = ("petitioner", "respondent", "date_of_judgment", "bench", "citation", "act", "headnote")
        return {
            "kind": "reported",
            "reporter": {k: reporter[k] for k in keep if reporter.get(k)},
            "paragraphs": body,
            "start": substance_start(body) if body else 0,
            "chars": sum(len(p) for p in paras),
        }
    return {
        "kind": kind,
        "reporter": None,
        "paragraphs": paras,
        "start": 0 if kind == "statute" or not paras else substance_start(paras),
        "chars": sum(len(p) for p in paras),
    }
