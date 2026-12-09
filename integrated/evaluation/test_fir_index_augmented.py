"""Retrieval test: LawMate (D, DH at the declared weight 0.6) with the similar-FIR index augmented
by the synthetic complaints (Claude Haiku, written from real corpus judgments, type-weighted).

The judgment corpus is unchanged, so every returned judgment is real. The synthetic FIRs act only
as extra neighbours whose sections vote in stage 3. Nothing on disk is modified: the index and
metadata are extended in memory. Changed rankings can surface judgments nobody has graded; they are
counted as not relevant (lower bound) and as relevant (upper bound), and their number is reported.

    .venv-eval/bin/python integrated/evaluation/test_fir_index_augmented.py
"""
import os, sys, json, math
os.environ.setdefault('TOKENIZERS_PARALLELISM', 'false')
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'integrated/backend')); sys.path.insert(0, str(ROOT / 'integrated/evaluation'))
import numpy as np, pandas as pd, faiss
import build_lawyer_packet as bp
from pipeline import parse_acts_and_sections
from single_workbook_evaluation import load_source
from train_synthetic_augmented import load_generated, RUN

OUT = RUN / 'fir_index_test'; OUT.mkdir(exist_ok=True)
ALPHA = 0.6


def dcg(g): return sum((2 ** v - 1) / math.log2(i + 2) for i, v in enumerate(g))


def main():
    items, bad = load_generated()
    eng = bp.IntegratedPipeline(); var = bp.Variants(eng)
    q = pd.read_csv(ROOT / 'integrated/evaluation/corpus4210/queries_input.csv')
    masks = pd.read_csv(ROOT / 'integrated/evaluation/corpus4210/part1_methods/queries.csv').set_index('fir_code')

    def run_all(tag):
        out = {}
        for r in q.itertuples():
            for cond, acts in (('full', r.acts_and_sections), ('masked', masks.loc[r.fir_code, 'field_given_when_hidden'])):
                res = eng.run(str(r.kannada_text), str(acts), bp.FIR_K, 40, ALPHA)
                out[(r.fir_code, cond)] = dict(top=var._top(res['cases']),
                    syn_neighbours=sum(f['fir_id'].startswith('SYN-') for f in res['similar_firs']))
        print(tag, 'done', flush=True); return out

    before = run_all('original index')
    n0 = eng.fir_index.ntotal
    vecs = eng.embed([it['kn'][:2000] for it in items], 'query')
    idx = faiss.clone_index(eng.fir_index); idx.add_with_ids(vecs, np.arange(n0, n0 + len(items)).astype('int64'))
    extra = pd.DataFrame([dict(fir_id='SYN-' + it['id'], acts_and_sections=it['acts'], kannada_text=it['kn'],
                               district='', police_station='', date='') for it in items])
    extra['_penal'] = [parse_acts_and_sections(a)[1] for a in extra.acts_and_sections]
    eng.fir_index = idx; eng.fir_meta = pd.concat([eng.fir_meta, extra], ignore_index=True)
    assert len(eng.fir_meta) == eng.fir_index.ntotal
    after = run_all('augmented index')

    rows = []
    for col in ('GRADE', 'Rating'):
        gold, _ = load_source(col)
        G = {(r.fir_code, r.doc_id): r.grade for r in gold.itertuples()}
        for (fir, cond), b in before.items():
            if fir not in set(gold.fir_code): continue
            pool = sorted([v for (f, _), v in G.items() if f == fir], reverse=True)
            for tag, res in (('original', b), ('augmented', after[(fir, cond)])):
                top = res['top']; gs = [G.get((fir, d)) for d in top]; miss = sum(x is None for x in gs)
                rel = sum(1 for x in gs if x is not None and x >= 2)
                for k in (3, 5):
                    gk = gs[:k]; mk = sum(x is None for x in gk); rk = sum(1 for x in gk if x is not None and x >= 2)
                    rows.append(dict(labels=col, fir=fir, condition=cond, index=tag, k=k,
                                     P_lower=rk / k, P_upper=(rk + mk) / k, ungraded=mk,
                                     nDCG_lower=dcg([x or 0 for x in gk]) / dcg(pool[:k]),
                                     syn_neighbours=res['syn_neighbours']))
    per = pd.DataFrame(rows); per.to_csv(OUT / 'per_fir.csv', index=False)
    summ = per.groupby(['labels', 'condition', 'index', 'k']).agg(
        FIRs=('fir', 'nunique'), P_lower=('P_lower', 'mean'), P_upper=('P_upper', 'mean'),
        nDCG_lower=('nDCG_lower', 'mean'), ungraded_slots=('ungraded', 'sum'),
        mean_syn_neighbours=('syn_neighbours', 'mean')).round(3)
    changed = sum(before[k]['top'] != after[k]['top'] for k in before)
    (OUT / 'RESULTS.md').write_text(
        f"# Similar-FIR index augmented with {len(items)} synthetic complaints\n\n"
        f"LawMate D/DH at weight {ALPHA}. Judgment corpus unchanged. Rankings changed on {changed} of {len(before)} FIR-conditions.\n"
        f"Ungraded judgments count as not relevant in P_lower/nDCG_lower and as relevant in P_upper.\n\n" + summ.to_string() + "\n")
    print(f"synthetic FIRs added: {len(items)}; rankings changed on {changed}/{len(before)} FIR-conditions\n")
    print(summ.to_string())


if __name__ == '__main__':
    main()
