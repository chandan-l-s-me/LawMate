"""Rebuild paragraphs in CJPE text, which arrives as one unbroken block per judgment.

Sentences are split at '.', '?' or '!' followed by a capital or digit, except after legal
abbreviations and initials. A new paragraph starts where the source's own paragraph number
survives inline and is the next in sequence ("... respondent. 2 Rule made returnable"),
at a cue sentence that opens a new part of a judgment, or once a paragraph passes ~650
characters. No words are added, removed or reordered.
"""
import re

_ABBREV = {
    "no", "nos", "rs", "sec", "secs", "ss", "s", "j", "jj", "mr", "mrs", "ms", "dr", "sh", "shri", "smt", "kum",
    "vs", "v", "ex", "exh", "exs", "cr", "crl", "p", "w", "pw", "dw", "a", "m", "u", "r", "viz", "art", "arts",
    "hon", "honble", "addl", "spl", "st", "dist", "distt", "govt", "ltd", "co", "pvt", "inc", "para", "paras",
    "cl", "sub", "ch", "vol", "pp", "pg", "ors", "anr", "etc", "i.e", "e.g", "ie", "eg", "cf", "approx", "dt", "dtd",
    "ps", "fir", "sho", "si", "asi", "hc", "pc", "sc", "ipc", "crpc", "mp", "up", "ap", "hp", "jk", "ld", "sr",
    "jr", "fig", "nd", "th", "rd", "st", "km", "kms", "hrs", "am", "pm", "mts", "ft", "inst", "ult", "prox",
}
_BOUNDARY = re.compile(r"(?<=[.?!])[\"')\]]?\s+(?=[\"'(\[]?[A-Z0-9])")
_LAST_TOKEN = re.compile(r"([A-Za-z.]+)[.?!][\"')\]]?\s*$")
_PARA_NO = re.compile(r"^\(?(\d{1,2})[.)]?\s+(?=[A-Z\"'(])")
_CUE = re.compile(
    r"^(?:ORDER|JUDGMENT|ORAL\s+(?:JUDGMENT|ORDER)|COMMON\s+(?:JUDGMENT|ORDER)|Heard\b|Brief\s+facts|"
    r"(?:The\s+)?(?:brief\s+)?facts\s+(?:of|leading|giving)|The\s+(?:case\s+of\s+the\s+)?prosecution|"
    r"(?:The\s+)?[Ll]earned\s+(?:counsel|Public|Additional|senior|advocate|APP|PP)|In\s+the\s+result|Accordingly|"
    r"For\s+the\s+(?:foregoing|reasons)|Having\s+(?:heard|considered|regard)|We\s+have|I\s+have|Hence\b|Consequently|"
    r"In\s+view\s+of|Point\s+No|Points?\s+for\s+(?:consideration|determination)|Per\s+contra|On\s+the\s+other\s+hand|"
    r"Aggrieved|Being\s+aggrieved|Feeling\s+aggrieved)"
)
MAX_CHARS = 650
MIN_CHARS_FOR_CUE = 250


def sentences(text: str) -> list[str]:
    out, start = [], 0
    for m in _BOUNDARY.finditer(text):
        chunk = text[start:m.start()]
        last = _LAST_TOKEN.search(chunk)
        tok = last.group(1).lower().rstrip(".") if last else ""
        if tok in _ABBREV or (len(tok) == 1 and tok.isalpha()) or re.fullmatch(r"(?:[a-z]\.)+[a-z]?", tok or "#"):
            continue                                # "No. 5", "M.P. Kalra", "J. The" would be split wrongly
        out.append(chunk.strip()); start = m.end()
    tail = text[start:].strip()
    if tail:
        out.append(tail)
    return [s for s in out if s]


def paragraphize(text: str) -> str:
    if "\n\n" in text:                              # already has paragraphs
        return text
    paras, cur, cur_len, last_no = [], [], 0, 0
    for s in sentences(text):
        m = _PARA_NO.match(s)
        numbered = bool(m) and (int(m.group(1)) == last_no + 1 or (last_no == 0 and int(m.group(1)) <= 2))
        cue = bool(_CUE.match(s)) and cur_len >= MIN_CHARS_FOR_CUE
        if cur and (numbered or cue or cur_len >= MAX_CHARS):
            paras.append(" ".join(cur)); cur, cur_len = [], 0
        if numbered:
            last_no = int(m.group(1))
        cur.append(s); cur_len += len(s) + 1
    if cur:
        paras.append(" ".join(cur))
    return "\n\n".join(paras)


def aila_paragraphs(text: str) -> str:
    """AILA puts one paragraph per line."""
    return re.sub(r"[ \t]*\n[ \t\n]*", "\n\n", text.strip())
