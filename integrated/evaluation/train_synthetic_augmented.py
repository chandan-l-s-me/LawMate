"""Reranker training augmented with synthetic FIR complaints (exploratory).

Training data only. Each synthetic complaint was written by Claude (Haiku) from a REAL judgment
sampled in proportion to offence-type frequency in the 1,725-FIR corpus; judgments in the 30
evaluation FIRs' pools were excluded from sampling. The retrieval corpus is unchanged (4,210 real
judgments), and evaluation uses only the real Lawyergrading.xlsx::GRADE labels (Rating F01-F10 as a
secondary check), never synthetic labels.

  build   run A/B/D retrieval for each synthetic complaint, build the same 20 features as the
          evaluation rows, attach weak labels (source judgment = 3; 'silver': other candidates that
          share the source judgment's rarest substantive section = 2, else 0)
  train   nested FIR-level CV exactly as train_single_workbook.py; the inner folds choose among
          {no synthetic, synthetic source-only labels, synthetic silver labels} x synthetic weight x
          model x real feature set. Synthetic rows are added to every training fit and never scored.

    .venv-eval/bin/python integrated/evaluation/train_synthetic_augmented.py build
    .venv-eval/bin/python integrated/evaluation/train_synthetic_augmented.py train
"""
import os
os.environ.setdefault('TOKENIZERS_PARALLELISM', 'false')
from pathlib import Path
import sys, json, math, hashlib, re
from collections import Counter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'integrated/backend')); sys.path.insert(0, str(ROOT / 'integrated/evaluation'))
import numpy as np
import pandas as pd

RUN = ROOT / 'research_runs/synthetic_training'
POLICIES = (('precision_at3', 'precision', 3), ('ndcg_at3', 'ndcg', 3),
            ('precision_at5', 'precision', 5), ('ndcg_at5', 'ndcg', 5))
NEAR_DUP = 0.92   # drop a synthetic complaint this similar to any evaluation FIR


def load_generated():
    sample = {}
    for name in ('sample.jsonl', 'sample_round2.jsonl'):   # round 1 (S ids) + round 2 (T ids)
        if (RUN / name).exists():
            sample.update({json.loads(l)['id']: json.loads(l) for l in (RUN / name).read_text().splitlines()})
    out, bad = [], Counter()
    for f in sorted((RUN / 'outputs').glob('batch_*.jsonl')):
        for line in f.read_text().splitlines():
            line = line.strip()
            if not line: continue
            try: r = json.loads(line)
            except json.JSONDecodeError: bad['json'] += 1; continue
            if r.get('skip'): bad['skip'] += 1; continue
            kn, acts = str(r.get('kn', '')), str(r.get('acts', ''))
            if r.get('id') not in sample: bad['id'] += 1; continue
            if len(re.findall(r'[ಀ-೿]', kn)) < 40: bad['not_kannada'] += 1; continue
            if not re.search(r':\s*\{[^}]+\}', acts): bad['acts'] += 1; continue
            out.append(dict(sample[r['id']], kn=kn, acts=acts))
    return out, bad


def build():
    from pipeline import IntegratedPipeline
    import build_lawyer_packet as bp
    from build_corpus4210_round import hide
    from learned_reranker import features, query_hash
    items, bad = load_generated()
    eng = bp.IntegratedPipeline(); var = bp.Variants(eng)
    q = pd.read_csv(ROOT / 'integrated/evaluation/corpus4210/queries_input.csv')
    key = pd.read_csv(ROOT / 'integrated/evaluation/corpus4210/part1_methods/_reveal_key_DO_NOT_SHARE.csv')
    # sanity: recomputed A/B/D must match the graded rankings for the evaluation FIRs
    same = Counter()
    for r in q.itertuples():
        v = var.run(str(r.kannada_text), str(r.acts_and_sections))
        d = var._top(eng.run(str(r.kannada_text), str(r.acts_and_sections), bp.FIR_K, 40, 0.6)['cases'])
        g = key[key.fir_code == r.fir_code]
        for m, top in (('A', v['A']), ('B', v['B']), ('D', d)):
            same[m] += top == list(g[g[f'rank_{m}'].notna()].sort_values(f'rank_{m}').doc_id)
    print('recomputed rankings identical to graded ones (of 30):', dict(same), flush=True)
    test_vec = eng.embed([str(t)[:2000] for t in q.kannada_text], 'query')
    meta = eng.case_meta
    df = Counter(p for ps in eng.case_provisions for p in ps); N = len(eng.case_provisions)
    rows, dropped_dup, maxsim = [], 0, []
    for it in items:
        text, acts = it['kn'], it['acts']
        vec = eng.embed([text[:2000]], 'query')[0]
        s = float((test_vec @ vec).max()); maxsim.append(s)
        if s >= NEAR_DUP: dropped_dup += 1; continue
        sims = eng.case_matrix @ vec
        inferred = eng.weight_sections(eng.similar_firs(text, 5))
        src = it['doc_id']; src_prov = eng.case_provisions[eng._case_pos[src]]
        subst = [p for p in src_prov if not p.startswith(('CrPC:', 'Evidence Act:'))]
        primary = min(subst, key=lambda p: df.get(p, 1)) if subst else None
        for condition in ('full', 'masked'):
            if condition == 'full': visible = acts
            else:
                own0 = sorted(eng.extract(text, acts).sections)
                visible, _ = hide(acts, own0, it['id'])
            v = var.run(text, visible)
            d = var._top(eng.run(text, visible, bp.FIR_K, 40, 0.6)['cases'])
            lists = [v['A'], v['B'], d]
            extracted = eng.extract(text, visible)
            own = {f'IPC:{x}' for x in extracted.sections}
            for act, secs in extracted.acts.items():
                if act not in ('IPC', 'BNS'): own.update(f'{act}:{x}' for x in secs)
            weighted = {f'IPC:{w.section}': w.weight for w in inferred}; weighted.update({x: 1. for x in own})
            for doc in sorted({x for l in lists for x in l}):
                ranks = [l.index(doc) + 1 if doc in l else None for l in lists]
                pos = eng._case_pos[doc]; prov = eng.case_provisions[pos]
                silver = 3 if doc == src else (2 if primary and primary in prov else 0)
                rows.append(dict(fir_code='SYN-' + it['id'], condition=condition, doc_id=doc, type=it['type'],
                                 query_hash=query_hash(text), ranks=ranks,
                                 features=features(ranks, sims[pos], prov, own, weighted, doc),
                                 y_source=3 if doc == src else 0, y_silver=silver))
    (RUN / 'synthetic_features.json').write_text(json.dumps(rows))
    summary = dict(generated_valid=len(items), rejected=dict(bad), near_duplicates_dropped=dropped_dup,
                   max_similarity_to_eval_firs=dict(mean=float(np.mean(maxsim)), max=float(np.max(maxsim))),
                   synthetic_queries=len({r['fir_code'] for r in rows}), rows=len(rows),
                   source_retrieved_share=float(np.mean([any(r['y_source'] == 3 for r in rows
                       if r['fir_code'] == f and r['condition'] == 'full') for f in {r['fir_code'] for r in rows}])),
                   recomputed_ranking_match=dict(same))
    (RUN / 'build_summary.json').write_text(json.dumps(summary, indent=2)); print(json.dumps(summary, indent=2))


def make_model(name):
    from sklearn.ensemble import ExtraTreesRegressor, GradientBoostingRegressor
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.linear_model import Ridge
    from precision_reranker import make_classifier
    if name == 'grade_ridge': return make_pipeline(StandardScaler(), Ridge(alpha=40.)), 'reg'
    if name == 'grade_extra_trees':
        return ExtraTreesRegressor(n_estimators=160, max_depth=6, min_samples_leaf=5, max_features=.85,
                                   random_state=20261118, n_jobs=1), 'reg'
    if name == 'grade_gradient_boosting':
        return GradientBoostingRegressor(n_estimators=100, learning_rate=.04, max_depth=2, min_samples_leaf=8,
                                         subsample=.85, random_state=20261118), 'reg'
    return make_classifier(name), 'clf'


class Model:
    def __init__(self, name): self.name = name

    def fit(self, x, y, groups, syn_mask, syn_scale):
        # each query (real FIR or synthetic complaint) gets equal total weight; then the synthetic block
        # as a whole is scaled to syn_scale x the real block
        _, inv, cnt = np.unique(groups, return_inverse=True, return_counts=True)
        w = 1 / cnt[inv]
        if syn_mask.any():
            w[syn_mask] *= syn_scale * w[~syn_mask].sum() / w[syn_mask].sum()
        w *= len(w) / w.sum()
        self.m, self.kind = make_model(self.name)
        target = y if self.kind == 'reg' else (y >= 2).astype(int)
        kw = {'logisticregression__sample_weight': w} if self.name.startswith('logistic_') else \
             ({'ridge__sample_weight': w} if self.name == 'grade_ridge' else {'sample_weight': w})
        self.m.fit(x, target, **kw); return self

    def predict(self, x):
        if self.kind == 'reg': return self.m.predict(x)
        cl = list(self.m.classes_); return self.m.predict_proba(x)[:, cl.index(1)] if 1 in cl else np.zeros(len(x))


def train():
    from sklearn.model_selection import GroupKFold
    from single_source_ranker import CONFIGS
    from precision_reranker import cross_features
    from single_workbook_evaluation import WORKBOOK, load_source, score_rankings, original_rankings, summaries
    out = RUN / 'nested_results'; out.mkdir(exist_ok=False)
    digest = hashlib.sha256(WORKBOOK.read_bytes()).hexdigest()
    real = json.loads((ROOT / 'research_runs/ranker_development/features_private.json').read_text())
    ce = {(r['fir_code'], r['doc_id']): r['cross_score'] for r in
          json.loads((ROOT / 'research_runs/reasoning_experiment/predictions_private.json').read_text())}
    syn = json.loads((RUN / 'synthetic_features.json').read_text())
    rating_gold, _ = load_source('Rating')
    AUG = [('none', None, 0.), ('source', 'y_source', .5), ('source', 'y_source', 1.), ('silver', 'y_silver', .5), ('silver', 'y_silver', 1.)]
    per_res, rat_res, selections = [], [], []
    for condition in ('full', 'masked'):
        el = sorted([r for r in real if r['condition'] == condition], key=lambda r: (r['fir_code'], r['doc_id']))
        groups = np.array([r['fir_code'] for r in el]); base = np.array([r['features'] for r in el], float)
        cross = np.empty((len(base), 22))
        for fir in np.unique(groups):
            ids = np.flatnonzero(groups == fir)
            cross[ids] = cross_features([dict(el[i], cross_score=ce[(fir, el[i]['doc_id'])]) for i in ids])
        sy = [r for r in syn if r['condition'] == condition]
        sx = np.array([r['features'] for r in sy], float); sg = np.array([r['fir_code'] for r in sy])
        sy_y = {lab: np.array([r[lab] for r in sy]) for lab in ('y_source', 'y_silver')}

        def fit_predict(name, fs, aug, tr_idx, y_tr, te_idx):
            _, lab, scale = aug
            X = base if fs == 'base' else cross
            if lab is None:
                m = Model(name).fit(X[tr_idx], y_tr, groups[tr_idx], np.zeros(len(tr_idx), bool), 0.)
            else:  # synthetic rows have only base features
                x = np.vstack([base[tr_idx], sx]); y = np.concatenate([y_tr, sy_y[lab]])
                g = np.concatenate([groups[tr_idx], sg]); mask = np.r_[np.zeros(len(tr_idx), bool), np.ones(len(sx), bool)]
                m = Model(name).fit(x, y, g, mask, scale)
                return m.predict(base[te_idx])
            return m.predict(X[te_idx])

        def ranks_of(rows, scores, method):
            r = pd.DataFrame(rows)[['fir_code', 'doc_id']].assign(score=scores)
            r = r.sort_values(['fir_code', 'score', 'doc_id'], ascending=[True, False, True])
            r['rank'] = r.groupby('fir_code').cumcount() + 1; r['condition'] = condition; r['method'] = method
            return r, [dict(fir_code=f, condition=condition, method=method) for f in sorted(r.fir_code.unique())]

        for fold, (train_i, hold_i) in enumerate(GroupKFold(5).split(base, groups=groups), 1):
            training = [el[i] for i in train_i]; held = [el[i] for i in hold_i]
            gold, _ = load_source('GRADE', firs=set(groups[train_i]))
            y = gold.set_index('pair_id').grade.loc[[r['pair_id'] for r in training]].to_numpy()
            choices = []
            for aug in AUG:
                for fs in (('base', 'base+cross') if aug[0] == 'none' else ('base',)):
                    for name in CONFIGS:
                        pred = np.full(len(train_i), np.nan)
                        for a, b in GroupKFold(4).split(train_i, groups=groups[train_i]):
                            pred[b] = fit_predict(name, fs, aug, train_i[a], y[a], train_i[b])
                        rk, runs = ranks_of(training, pred, 'inner')
                        v = score_rankings(rk, gold, runs).groupby('k')[['precision', 'ndcg']].mean()
                        choices.append(dict(aug=aug[0], scale=aug[2], features=fs, name=name,
                                            p3=v.loc[3, 'precision'], n3=v.loc[3, 'ndcg'], p5=v.loc[5, 'precision'], n5=v.loc[5, 'ndcg']))
            pending = []
            for policy, metric, k in POLICIES:
                mk = ('p' if metric == 'precision' else 'n') + str(k); tk = ('n' if metric == 'precision' else 'p') + str(k)
                best = sorted(choices, key=lambda c: (-round(c[mk], 12), -c[tk], c['aug'] != 'none', c['features'], c['name'], c['scale']))[0]
                aug = next(a for a in AUG if a[0] == best['aug'] and a[2] == best['scale'])
                rk, runs = ranks_of(held, fit_predict(best['name'], best['features'], aug, train_i, y, hold_i), policy)
                rk.to_csv(out / f'{condition}_fold{fold}_{policy}_predictions_private.csv', index=False)
                pending.append((rk, runs))
                selections.append(dict(condition=condition, fold=fold, policy=policy, **{a: (float(b) if isinstance(b, (np.floating,)) else b) for a, b in best.items()}))
            tg, _ = load_source('GRADE', firs=set(groups[hold_i]))       # held-out labels read only here
            brk, bruns = original_rankings(tg)
            bruns = [r for r in bruns if r['condition'] == condition]; brk = brk[brk.condition == condition]
            for rk, runs in pending + [(brk, bruns)]:
                per_res.append(score_rankings(rk, tg, runs))
                rf = [r for r in runs if r['fir_code'] in set(rating_gold.fir_code)]
                if rf: rat_res.append(score_rankings(rk[rk.fir_code.isin({r['fir_code'] for r in rf})], rating_gold, rf))
            print(condition, 'fold', fold, 'done', flush=True)
    per = pd.concat(per_res, ignore_index=True); per.to_csv(out / 'per_fir.csv', index=False)
    rat = pd.concat(rat_res, ignore_index=True); rat.to_csv(out / 'per_fir_rating_F01_F10.csv', index=False)
    (out / 'selection.json').write_text(json.dumps(selections, indent=2))
    assert hashlib.sha256(WORKBOOK.read_bytes()).hexdigest() == digest
    (out / 'results.json').write_text(json.dumps(dict(column='GRADE', sha256=digest, metrics=summaries(per),
        rating_F01_F10=summaries(rat), status='Exploratory nested CV; synthetic data used for training only'), indent=2))
    print(per.groupby(['condition', 'method', 'k'])[['precision', 'ndcg']].mean().round(4).to_string())
    print('\nRating, F01-F10 only:'); print(rat.groupby(['condition', 'method', 'k'])[['precision', 'ndcg']].mean().round(4).to_string())
    print('\nchosen augmentation:', Counter((s['condition'], s['policy'], s['aug'], s['scale']) for s in selections))


if __name__ == '__main__':
    {'build': build, 'train': train}[sys.argv[1]]()
