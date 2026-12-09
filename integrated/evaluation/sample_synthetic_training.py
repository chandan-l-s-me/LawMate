"""Sample real judgments, weighted by how common each offence type is among the 1,725 corpus FIRs,
as sources for synthetic training complaints. Test-pool judgments of the 30 evaluation FIRs are
excluded so no evaluated judgment becomes a training positive. Writes generation batches."""
import sys, json, re, random
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'integrated/backend'))
from pipeline import parse_acts_and_sections
OUT = ROOT / 'research_runs/synthetic_training'
PER_BATCH, SEED = 100, 20261118
TYPES = [  # (name, IPC keys, act regex); order = priority
    ("Murder / attempt", {"302", "307", "304"}, None), ("Cruelty / dowry", {"498A", "304B", "306"}, r"dowry"),
    ("Sexual offences", {"376", "354", "509", "354A", "354D"}, r"pocso"), ("Kidnapping", {"363", "366", "364"}, None),
    ("Narcotics (NDPS)", set(), r"ndps|narcotic"), ("Excise / liquor", set(), r"excise"),
    ("Theft / burglary / robbery", {"379", "380", "392", "394", "395", "454", "457", "411"}, None),
    ("Cheating / breach of trust / forgery", {"420", "406", "409", "467", "468", "471"}, None),
    ("Road accident / negligence", {"279", "304A", "337", "338"}, r"motor vehicles"),
    ("Hurt / assault", {"323", "324", "325", "326", "341", "504", "506"}, None), ("Rioting", {"143", "147", "148"}, None)]
def classify(secs, acts):
    for name, keys, rx in TYPES:
        if secs & keys or (rx and re.search(rx, acts, re.I)): return name
    return None
fm = pd.read_csv(ROOT / 'fir_retrieval/fir_retrieval/model/train_meta.csv')
fir_types = pd.Series([classify(parse_acts_and_sections(b)[1], str(b)) for b in fm.acts_and_sections]).value_counts()
weights = (fir_types / fir_types.sum())


def main():
    N = int(sys.argv[1])
    meta = pd.read_json(ROOT / 'integrated/artifacts/case_meta.json')
    test_pool = set(pd.read_csv(ROOT / 'integrated/evaluation/corpus4210/part1_methods/_reveal_key_DO_NOT_SHARE.csv').doc_id)
    pool = {}
    for d, s, a, f in zip(meta.doc_id, meta.sections, meta.acts, meta.facts):
        f = re.sub(r"\s+", " ", str(f or "")).strip()
        if str(d) in test_pool or len(f) < 200: continue
        t = classify({str(x) for x in s}, " ".join(a))
        if t: pool.setdefault(t, []).append((str(d), f[:450]))
    rng = random.Random(SEED); items = []
    for t, w in weights.items():
        k = round(w * N); src = pool.get(t, [])
        if not src: continue
        picks = rng.sample(src, k) if k <= len(src) else src + rng.choices(src, k=k - len(src))
        items += [dict(id=f"S{len(items)+i:05d}", type=t, doc_id=d, facts=f) for i, (d, f) in enumerate(picks)]
    rng.shuffle(items)
    for i, it in enumerate(items): it["id"] = f"S{i:05d}"
    (OUT / 'sample.jsonl').write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in items))
    for b in range(0, len(items), PER_BATCH):
        (OUT / 'batches' / f'batch_{b // PER_BATCH:02d}.jsonl').write_text(
            "".join(json.dumps({"id": x["id"], "type": x["type"], "facts": x["facts"]}, ensure_ascii=False) + "\n" for x in items[b:b + PER_BATCH]))
    print("FIR type weights:", weights.round(3).to_dict())
    print("judgments available per type:", {t: len(v) for t, v in pool.items()})
    print("sampled:", pd.Series([x["type"] for x in items]).value_counts().to_dict(), "total", len(items))


if __name__ == '__main__':
    main()
