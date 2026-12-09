"""Pass 2: one more stream of the CSV.

1. For every criminal candidate (pool1), re-scan for Act abbreviations that pass 1
   deliberately skipped because they are ambiguous across the whole dump but not inside
   criminal judgments: 'IT Act' / 'I.T. Act' (Information Technology, not Income Tax,
   when it carries 66/66A-F/67/67A/67B/43/72) and 'K.E. Act' (Karnataka Excise).
2. Keep the full text of the oversampled pool and of every rescued document.
"""
import csv, pickle, re, sys
from collections import Counter

import pandas as pd

csv.field_size_limit(sys.maxsize)
S = "/private/tmp/claude-501/-Users-chandanls-Desktop-Capstone-new/64389e0a-ec95-4130-be14-b224018d0e16/scratchpad/"
sys.path.insert(0, S)
from cjpe_lib import _KW, _SEC, _SEP, _SEC_TOKEN, normalise_section

SRC = "/Users/chandanls/Downloads/CJPE_ext_SCI_HCs_Tribunals_daily_orders_multi.csv"
RESCUE = {
    "IT Act": (re.compile(rf"{_KW}\s*(?P<list>{_SEC}(?:{_SEP}{_SEC})*)\s*,?\s*(?i:of\s+(?:the\s+)?)?(?i:I\.\s?T\.?\s+Act|IT\s+Act)"),
               {"66", "66A", "66B", "66C", "66D", "66E", "66F", "67", "67A", "67B", "43", "72", "72A"}),
    "Excise Act": (re.compile(rf"{_KW}\s*(?P<list>{_SEC}(?:{_SEP}{_SEC})*)\s*,?\s*(?i:of\s+(?:the\s+)?)?(?i:K\.\s?E\.?\s+Act|KE\s+Act)"),
                   None),
}

pool1 = pd.read_pickle(S + "pool1.pkl")
poolA = set(pd.read_pickle(S + "poolA.pkl").filename)
crim = set(pool1.filename)
texts, rescued = {}, {}
with open(SRC, newline="", encoding="utf-8", errors="replace") as fh:
    r = csv.reader(fh); next(r)
    for i, (fn, text, label) in enumerate(r):
        if fn not in crim:
            continue
        extra = Counter()
        for act, (rx, allowed) in RESCUE.items():
            for m in rx.finditer(text):
                for tok in _SEC_TOKEN.findall(m.group("list")):
                    s = normalise_section(tok)
                    if s and (allowed is None or s in allowed):
                        extra[(act, s)] += 1
        if extra:
            rescued[fn] = dict(extra)
        if fn in poolA or extra:
            texts[fn] = text
        if i % 100000 == 0:
            print(i, len(texts), len(rescued), flush=True)
pickle.dump({"texts": texts, "rescued": rescued}, open(S + "pass2.pkl", "wb"))
print("DONE texts", len(texts), "rescued", len(rescued), flush=True)
