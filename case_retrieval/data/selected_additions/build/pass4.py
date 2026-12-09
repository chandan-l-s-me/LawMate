"""Pass 4: re-extract citations for every criminal candidate with the final extractor
(continuation lists, per-Act section ranges, SC/ST and hyphenated-clause fixes), and keep
the text of every candidate that could fill a needed section, so selection can be redone
from memory with no further reads of the 6.3 GB file."""
import csv, json, pickle, sys
from multiprocessing import Pool

csv.field_size_limit(sys.maxsize)
S = "/private/tmp/claude-501/-Users-chandanls-Desktop-Capstone-new/64389e0a-ec95-4130-be14-b224018d0e16/scratchpad/"
sys.path.insert(0, S)
import pandas as pd
from cjpe_lib import citations
from common import CRIMINAL_ACTS, GENERIC

pool1 = pd.read_pickle(S + "pool1.pkl")
crim = set(pool1.filename)
gap = dict(zip(pool1.filename, pool1.gap_per_1k))
need = {tuple(k.split("|")) for k in json.load(open(S + "need1.json"))}


def bases(k):
    import re
    a, s = k
    m = re.match(r"\d+", s)
    return {k, (a, m.group(0))} if m else {k}


need_any = set().union(*(bases(k) for k in need))


def work(batch):
    out = []
    for fn, text in batch:
        c = citations(text)
        cites = {}
        for (a, s), n in c.items():
            cites.setdefault(a, {})[s] = n
        crimc = {k: v for k, v in c.items() if k[0] in CRIMINAL_ACTS and k not in GENERIC}
        keep = gap[fn] <= 12 and any(k in need_any for k in crimc)
        out.append((fn, cites, text if keep else None))
    return out


def batches(n=100):
    with open("/Users/chandanls/Downloads/CJPE_ext_SCI_HCs_Tribunals_daily_orders_multi.csv",
              newline="", encoding="utf-8", errors="replace") as fh:
        r = csv.reader(fh); next(r); b = []
        for fn, text, _ in r:
            if fn in crim:
                b.append((fn, text))
                if len(b) == n:
                    yield b; b = []
        if b:
            yield b


if __name__ == "__main__":
    new_cites, texts = {}, {}
    with Pool(9) as p:
        for res in p.imap_unordered(work, batches(), chunksize=2):
            for fn, c, t in res:
                new_cites[fn] = c
                if t is not None:
                    texts[fn] = t
    p2 = pickle.load(open(S + "pass2.pkl", "rb"))
    texts.update({k: v for k, v in p2["texts"].items() if k not in texts})
    pickle.dump({"cites": new_cites}, open(S + "pass4_cites.pkl", "wb"))
    pickle.dump({"texts": texts, "rescued": p2["rescued"]}, open(S + "pass2.pkl", "wb"))
    print("DONE re-extracted", len(new_cites), "| texts kept", len(texts), flush=True)
