"""Word 8-gram fingerprints, robust to both corpora's damage: ILPCSR masks spans as
[ENTITY]/[SECTION], CJPE deletes words. Masks are dropped, so an 8-gram only survives
where both texts are intact -- enough for near-duplicate detection."""
import re, hashlib, numpy as np
_TOK = re.compile(r"[a-z]{3,}")
def tokens(text):
    text = re.sub(r"\[[A-Z ]+\]", " ", text).lower()
    return _TOK.findall(text)
def fingerprints(text, k=8, keep_mod=4):
    t = tokens(text); out = set()
    for i in range(len(t) - k + 1):
        h = int.from_bytes(hashlib.blake2b(" ".join(t[i:i+k]).encode(), digest_size=8).digest(), "little")
        if h % keep_mod == 0: out.add(h)    # 1-in-4 sample keeps memory small, unbiased
    return out

_DATE = re.compile(r"\b(\d{1,2})\s?[./-]\s?(\d{1,2})\s?[./-]\s?((?:19|20)?\d{2})\b")
_REFNO = re.compile(r"\bNo[s]?\.?\s*(\d{1,6})\s*(?:/\s*((?:19|20)?\d{2})\b|of\s+((?:19|20)\d{2}))", re.I)
_AMOUNT = re.compile(r"\bRs\.?\s*([\d,]{3,})", re.I)
def case_numbers(text):
    """What identifies a case rather than its template: full dates, numbered references
    with their year (FIR No.113/2017, Crime No.206 of 2007) and money amounts. Bare section
    numbers are excluded -- two unrelated s.482 orders both cite 482."""
    out = set()
    for d, m, y in _DATE.findall(text):
        out.add(f"d{int(d)}.{int(m)}.{y[-2:]}")
    for n, y1, y2 in _REFNO.findall(text):
        out.add(f"n{int(n)}/{(y1 or y2)[-2:]}")
    for a in _AMOUNT.findall(text):
        a = a.replace(",", "")
        if len(a) >= 3: out.add(f"r{int(a)}")
    return out
def same_case(fp_overlap, nums_a, nums_b):
    if fp_overlap >= 0.55:
        return True
    if fp_overlap < 0.15 or not nums_a or not nums_b:
        return False
    j = len(nums_a & nums_b) / max(1, min(len(nums_a), len(nums_b)))
    return j >= 0.35

def spread(text, shared_hashes, k=8, parts=10):
    """Fraction of the document's ten equal stretches that contain at least one shared 8-gram.
    The same judgment shares wording throughout; two orders built on one template share it
    only in their boilerplate paragraphs."""
    t = tokens(text); n = len(t) - k + 1
    if n <= 0: return 0.0
    hit = [False] * parts
    for i in range(n):
        h = int.from_bytes(hashlib.blake2b(" ".join(t[i:i+k]).encode(), digest_size=8).digest(), "little")
        if h in shared_hashes: hit[min(parts - 1, i * parts // n)] = True
    return sum(hit) / parts
