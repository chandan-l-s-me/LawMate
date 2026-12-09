"""Pass 1: stream the 6.3 GB CSV once, write one JSON line of features per row (no text)."""
import csv, sys, json, time, signal
from multiprocessing import Pool
csv.field_size_limit(sys.maxsize)
sys.path.insert(0, "/private/tmp/claude-501/-Users-chandanls-Desktop-Capstone-new/64389e0a-ec95-4130-be14-b224018d0e16/scratchpad")
from cjpe_lib import features
SRC = "/Users/chandanls/Downloads/CJPE_ext_SCI_HCs_Tribunals_daily_orders_multi.csv"
OUT = sys.argv[1]

class Timeout(Exception):
    pass

def _alarm(*_):
    raise Timeout()

def work(batch):
    signal.signal(signal.SIGALRM, _alarm)
    out = []
    for idx, row in batch:
        if len(row) != 3:
            out.append({"row": idx, "bad_row": True, "ncols": len(row), "filename": row[0] if row else ""})
            continue
        signal.alarm(5)
        try:
            f = features(*row)
        except Timeout:
            f = {"filename": row[0], "timeout": True, "chars": len(row[1])}
        finally:
            signal.alarm(0)
        f["row"] = idx; out.append(f)
    return out

def batches(n=200):
    with open(SRC, newline="", encoding="utf-8", errors="replace") as fh:
        r = csv.reader(fh); next(r); b = []
        for i, row in enumerate(r):
            b.append((i, row))
            if len(b) == n: yield b; b = []
        if b: yield b

if __name__ == "__main__":
    t0 = time.time(); n = 0
    with Pool(9) as pool, open(OUT, "w") as out:
        for res in pool.imap_unordered(work, batches(), chunksize=2):
            for f in res: out.write(json.dumps(f) + "\n")
            n += len(res)
            if n % 20000 < 200: print(f"{n} rows  {time.time()-t0:.0f}s", flush=True)
    print(f"DONE {n} rows in {time.time()-t0:.0f}s", flush=True)
