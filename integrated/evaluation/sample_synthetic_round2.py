"""Round 2 (a judgment used in round 1 may get a second, different complaint when its type has too few unused ones) of synthetic-complaint sources: same type weighting as round 1, but (a) excerpts are
pre-filtered for incident facts to cut skipped generations, (b) no judgment already used in round 1,
(c) evaluation-pool judgments still excluded. Writes batches/batch_10.. onward."""
import sys, json, re, random
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sample_synthetic_training import ROOT, OUT, classify, weights
N, SEED = int(sys.argv[1]), 20261119
INCIDENT = re.compile(r"\b(assault|attack|stab|beat|injur|accident|collid|dash|rash|negligen|deceased|murder|killed|"
                      r"kill|died|death|stole|theft|stolen|robb|burgl|cheat|deceiv|induc|forg|misappropriat|dowry|harass|"
                      r"cruelty|kidnap|abduct|rape|outrag|molest|seiz|recover|ganja|liquor|arrack|narcotic|weapon|knife|"
                      r"sickle|axe|fire|threat|abuse|quarrel)", re.I)
PROCEDURAL = re.compile(r"^\W*(\d+\.\s*)?(this|the)\s+(petition|appeal|revision|application)\b|^\W*heard|quash|bail", re.I)
used = {json.loads(l)['doc_id'] for l in (OUT / 'sample.jsonl').read_text().splitlines()}
meta = pd.read_json(ROOT / 'integrated/artifacts/case_meta.json')
test_pool = set(pd.read_csv(ROOT / 'integrated/evaluation/corpus4210/part1_methods/_reveal_key_DO_NOT_SHARE.csv').doc_id)
pool = {}
for d, s, a, f in zip(meta.doc_id, meta.sections, meta.acts, meta.facts):
    d = str(d); f = re.sub(r"\s+", " ", str(f or "")).strip()[:450]
    if d in test_pool or len(f) < 200: continue
    if not INCIDENT.search(f) or PROCEDURAL.search(f[:120]): continue
    t = classify({str(x) for x in s}, " ".join(a))
    if t: pool.setdefault(t, []).append((d in used, d, f))
want = {t: round(w * N) for t, w in weights.items()}
got = {t: min(k, len(pool.get(t, []))) for t, k in want.items()}
short = sum(want.values()) - sum(got.values())
spare = {t: len(pool.get(t, [])) - got[t] for t in got}
while False:  # no redistribution: each type capped at its frequency-weighted share        # hand the shortfall to types with judgments left, by weight
    for t in sorted(spare, key=lambda t: -weights[t]):
        if short and spare[t]: got[t] += 1; spare[t] -= 1; short -= 1
rng = random.Random(SEED); items = []
for t, k in got.items():
    cand = pool.get(t, []); rng.shuffle(cand); cand.sort(key=lambda c: c[0])   # unused judgments first
    items += [dict(type=t, doc_id=d, facts=f, reused=u) for u, d, f in cand[:k]]
rng.shuffle(items)
for i, it in enumerate(items): it["id"] = f"T{i:05d}"
(OUT / 'sample_round2.jsonl').write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items))
for b in range(0, len(items), 100):
    (OUT / 'batches' / f'batch_{10 + b // 100:02d}.jsonl').write_text(
        "".join(json.dumps({"id": x["id"], "type": x["type"], "facts": x["facts"]}, ensure_ascii=False) + "\n" for x in items[b:b + 100]))
print("wanted:", want); print("available after filter:", {t: len(v) for t, v in pool.items()})
print("sampled:", pd.Series([x['type'] for x in items]).value_counts().to_dict(), "total", len(items))
