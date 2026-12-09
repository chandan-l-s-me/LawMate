"""Evaluate retrieval methods on the SEPARATE synthetic benchmark (research_runs/synthetic_benchmark).

Corpus: only the generated case summaries (never mixed with the 4,210 real judgments).
Queries: the generated Kannada FIRs. Relevance is fixed by construction: the 6 cases written for a
scenario carry grades 3,3,2,2,2,1; every other case is 0. Relevant = grade >= 2 (5 per query, so
P@5 = Recall@5). Neighbour section voting uses the REAL 1,725-FIR index, as in LawMate.
Methods use fixed settings; the weight sweep is reported in full as a development curve.

    .venv-eval/bin/python integrated/evaluation/eval_synthetic_benchmark.py
"""
import os, sys, json, re, math, random
os.environ.setdefault('TOKENIZERS_PARALLELISM', 'false')
from pathlib import Path
from collections import Counter
ROOT = Path(__file__).resolve().parents[2]
import numpy as np, pandas as pd, faiss
from sentence_transformers import SentenceTransformer

BENCH = ROOT / 'research_runs/synthetic_benchmark'
GENERIC = {"34", "149", "120B", "109", "114", "511", "201"}
ALIAS = [("IPC", r"penal|\bipc\b"), ("CrPC", r"crpc|criminal procedure"), ("Evidence Act", r"evidence"),
         ("Motor Vehicles Act", r"motor vehicles|\bm\.?v\.? ?act"), ("NDPS Act", r"ndps|narcotic"),
         ("Karnataka Excise Act", r"excise|\bk\.?e\.? ?act"), ("Dowry Prohibition Act", r"dowry|\bd\.?p\.? ?act"),
         ("POCSO Act", r"pocso|protection of children"), ("Arms Act", r"arms act")]
PROCEDURAL = {"CrPC", "Evidence Act"}
BLOCK = re.compile(r"([A-Za-z][^:\[\]{}]*?)\s*:\s*\{([^}]*)\}")


def norm(t):
    t = str(t).upper().strip(); t = re.sub(r"\(\s*\d+\s*\)", "", t)
    t = re.sub(r"\(\s*([A-Z])\s*\)", r"\1", t); return re.sub(r"[^0-9A-Z]", "", t)


def canon(a):
    for n, p in ALIAS:
        if re.search(p, a, re.I): return n
    return a.strip()


def keys_from_pairs(pairs, aware):
    out = set()
    for act, s in pairs:
        s = norm(s)
        if not s or not s[0].isdigit(): continue
        if aware:
            if act in PROCEDURAL: continue
            out.add(s if act == "IPC" else f"{act}:{s}")
        else:
            out.add(s)          # flat: bare numbers whatever the act (LawMate's graded behaviour)
    return out


def fir_pairs(blob):
    return [(canon(a.strip().strip(",[ ")), s) for a, secs in BLOCK.findall(str(blob)) for s in secs.split(",")]


def case_pairs(secs):
    out = []
    for part in re.split(r"[;|]", str(secs)):
        m = re.match(r"\s*(.*?)\s*(?:s\.|sec\.?|section)?\s*(\d+[A-Za-z]?(?:\(\w+\))?)\s*$", part.strip(), re.I)
        if m: out.append((canon(m.group(1) or "IPC"), m.group(2)))
    return out


def fir_flat_ipc(blob):     # what LawMate's parser keeps from an FIR field: IPC sections only
    return {norm(s) for a, s in fir_pairs(blob) if a == "IPC" and norm(s)}


def hide(pairs, sid):
    spec = sorted({norm(s) for a, s in pairs if a == "IPC" and norm(s) not in GENERIC})
    if not spec: return pairs
    gone = set(random.Random(f"2026-{sid}").sample(spec, math.ceil(len(spec) / 2)))
    return [(a, s) for a, s in pairs if not (a == "IPC" and norm(s) in gone)]


def to_md(df):
    df = df.reset_index()
    out = ["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)]
    out += ["| " + " | ".join(f"{v:.3f}" if isinstance(v, float) else str(v) for v in r) + " |" for r in df.itertuples(index=False)]
    return "\n".join(out)


def mm(v):
    lo, hi = v.min(), v.max(); return (v - lo) / (hi - lo) if hi - lo > 1e-12 else np.zeros_like(v)


def main():
    scen = [json.loads(l) for f in sorted((BENCH / 'outputs').glob('b*.jsonl')) for l in f.read_text().splitlines() if l.strip()]
    specs = {json.loads(l)['sid']: json.loads(l) for l in (BENCH / 'specs.jsonl').read_text().splitlines()}
    cases, queries, bad = [], [], Counter()
    for s in scen:
        cs = s.get('cases') or []
        if s.get('sid') not in specs or len(cs) != 6 or len(re.findall(r'[ಀ-೿]', str(s.get('fir', '')))) < 40 \
                or not BLOCK.search(str(s.get('fir_acts', ''))) or sorted(int(c.get('g', -1)) for c in cs) != [1, 2, 2, 2, 3, 3]:
            bad['invalid_scenario'] += 1; continue
        queries.append(dict(sid=s['sid'], type=specs[s['sid']]['type'], fir=s['fir'], acts=s['fir_acts']))
        for j, c in enumerate(cs):
            cases.append(dict(cid=f"{s['sid']}-{j}", sid=s['sid'], g=int(c['g']), title=str(c.get('title', '')),
                              text=str(c.get('text', '')), pairs=case_pairs(c.get('secs', ''))))
    print(f"scenarios valid {len(queries)}, cases {len(cases)}, rejected {dict(bad)}", flush=True)
    model = SentenceTransformer('intfloat/multilingual-e5-large')
    enc = lambda xs: model.encode(xs, normalize_embeddings=True, convert_to_numpy=True, batch_size=32, show_progress_bar=False).astype(np.float32)
    C = enc([f"passage: {c['title']}. {c['text']}" for c in cases])
    Q = enc([f"query: {q['fir'][:2000]}" for q in queries])
    fir_index = faiss.read_index(str(ROOT / 'fir_retrieval/fir_retrieval/model/train_faiss.index'))
    fm = pd.read_csv(ROOT / 'fir_retrieval/fir_retrieval/model/train_meta.csv')
    _, nbr_ids = fir_index.search(Q, 5)
    Jflat = [keys_from_pairs(c['pairs'], False) for c in cases]
    Jaw = [keys_from_pairs(c['pairs'], True) for c in cases]
    grade = {(c['sid'], i): c['g'] for i, c in enumerate(cases)}
    sid_of = np.array([c['sid'] for c in cases])
    type_of_sid = {q['sid']: q['type'] for q in queries}
    case_type = np.array([type_of_sid[c['sid']] for c in cases])
    case_g = np.array([c['g'] for c in cases])

    def rank(qi, q, method, alpha, hidden):
        pairs = fir_pairs(q['acts']); pairs = hide(pairs, q['sid']) if hidden else pairs
        sem = C @ Q[qi]
        if method == 'B': return np.argsort(-sem, kind='stable')[:5]
        aware = method.endswith('act')
        own = keys_from_pairs(pairs, True) if aware else {norm(s) for a, s in pairs if a == "IPC" and norm(s)}
        J = Jaw if aware else Jflat
        if method == 'A':
            if not own: return np.array([], int)
            sc = [(-len(own & J[i]) / len(own), -len(own & J[i]) / max(1, len(own | J[i])), i) for i in range(len(cases)) if own & J[i]]
            return np.array([i for *_, i in sorted(sc)[:5]], int)
        w = Counter()
        for r in nbr_ids[qi]:
            nb = fir_pairs(fm.acts_and_sections.iloc[int(r)])
            for k in (keys_from_pairs(nb, True) if aware else {norm(s) for a, s in nb if a == "IPC" and norm(s)}): w[k] += 1 / 5
        for k in own: w[k] = 1.0
        tot = sum(w.values()) or 1
        pool = np.argsort(-sem)[:200]
        sec = np.array([sum(w[k] for k in J[i] & w.keys()) / tot for i in pool])
        sc = alpha * mm(sem[pool]) + (1 - alpha) * mm(sec)
        return pool[np.argsort(-sc, kind='stable')][:5]

    def metrics(qi, q, top):
        g = [grade.get((q['sid'], int(i)), 0) if sid_of[i] == q['sid'] else 0 for i in top] + [0] * (5 - len(top))
        dcg = lambda x: sum((2 ** v - 1) / math.log2(i + 2) for i, v in enumerate(x))
        return {'P@5': sum(x >= 2 for x in g) / 5, 'P@3': sum(x >= 2 for x in g[:3]) / 3,
                'nDCG@5': dcg(g) / dcg([3, 3, 2, 2, 2]), 'MRR': next((1 / (i + 1) for i, x in enumerate(g) if x >= 2), 0.),
                'TypeP@5': sum(1 for i in top if case_type[i] == q['type'] and case_g[i] >= 2) / 5}

    runs = [('A', 'Sections only', 'A', None, False), ('B', 'Facts only', 'B', None, False),
            ('D', 'LawMate (0.6)', 'D', .6, False), ('D-act', 'LawMate act-aware (0.6)', 'D-act', .6, False),
            ('AH', 'Sections only, hidden', 'A', None, True), ('DH', 'LawMate, hidden', 'D', .6, True),
            ('DH-act', 'LawMate act-aware, hidden', 'D-act', .6, True)]
    runs += [(f'D@{a}', f'LawMate sweep {a}', 'D', a, False) for a in (0.0, .2, .4, .5, .8)]
    runs += [(f'D-act@{a}', f'Act-aware sweep {a}', 'D-act', a, False) for a in (0.0, .2, .4, .5, .8)]
    rows = []
    for code, label, m, a, h in runs:
        for qi, q in enumerate(queries):
            rows.append(dict(code=code, label=label, sid=q['sid'], type=q['type'], **metrics(qi, q, rank(qi, q, m, a, h))))
    per = pd.DataFrame(rows); per.to_csv(BENCH / 'per_query.csv', index=False)
    order = [r[0] for r in runs]
    tab = per.groupby('code')[['P@5', 'P@3', 'nDCG@5', 'MRR', 'TypeP@5']].mean().reindex(order).round(3)
    rng = np.random.default_rng(1)
    def ci(code):
        v = per[per.code == code]['P@5'].to_numpy(); m = rng.choice(v, (5000, len(v))).mean(1)
        return f"{np.quantile(m, .025):.3f}-{np.quantile(m, .975):.3f}"
    tab['P@5 95% CI'] = [ci(c) for c in tab.index]
    bytype = per[per.code.isin(['A', 'B', 'D', 'D-act'])].pivot_table(index='type', columns='code', values='TypeP@5').round(3)
    bytype['queries'] = per[per.code == 'D'].groupby('type').size()
    md = (f"# Synthetic benchmark results\n\nSEPARATE synthetic benchmark: {len(queries)} generated Kannada FIRs, "
          f"{len(cases)} generated case summaries (Claude Haiku), relevance fixed by construction (P@5/P@3/nDCG/MRR: only the scenario's own cases count). TypeP@5 = share of the top 5 that are grade>=2 cases of the SAME OFFENCE TYPE from any scenario (a looser, type-level relevance). Not comparable to, "
          f"and never mixed with, the lawyer-graded 30-FIR evaluation on real judgments.\n\n"
          + to_md(tab) + "\n\n## TypeP@5 by offence type\n\n" + to_md(bytype) + "\n")
    (BENCH / 'RESULTS.md').write_text(md); print(md)


if __name__ == '__main__':
    main()
