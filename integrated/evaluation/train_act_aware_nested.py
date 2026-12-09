"""Nested FIR-level reranking with act-aware statute features added (exploratory).

Same design as train_single_workbook.py: the candidates are the original condition-specific
union of the A/B/D (or AH/BH/DH) top-5 lists, so every candidate is graded; labels are
Lawyergrading.xlsx::GRADE only; 5 outer FIR folds, 4 inner FIR folds; each policy chooses
model, feature set and replicas on inner folds before the held-out FIRs' labels are read.

The one change is a third and fourth feature option: 8 act-aware statute features
(sections keyed by act, e.g. 'NI Act:138'; CrPC and Evidence Act sections dropped).

Secondary check: held-out predictions for F01-F10 are also scored against the separate
Rating column (the only FIRs it covers). Rating is never used for fitting or selection.

    .venv-eval/bin/python integrated/evaluation/train_act_aware_nested.py
"""
from pathlib import Path
import sys, json, re, math, hashlib, pickle
from collections import Counter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'integrated/backend')); sys.path.insert(0, str(ROOT / 'integrated/evaluation'))
import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold
from single_source_ranker import CONFIGS, SingleSourceRanker
from precision_reranker import cross_features
from single_workbook_evaluation import WORKBOOK, load_source, score_rankings, original_rankings, summaries

OUT = ROOT / 'research_runs/act_aware_nested'
QCACHE = Path('/private/tmp/claude-501/-Users-chandanls-Downloads-Capstone-new/c0210b54-f59e-4f24-9dab-d848df64c246/scratchpad/qcache.pkl')
POLICIES = (('precision_at3', 'precision', 3), ('ndcg_at3', 'ndcg', 3),
            ('precision_at5', 'precision', 5), ('ndcg_at5', 'ndcg', 5))
FEATURE_SETS = ('base', 'base+cross', 'base+act', 'base+cross+act')

# ── act-aware statute keys (same rules as pipeline.act_keys_from_*) ─────────
ALIASES = [("IPC", r"indian penal code|\bipc\b|ಐಪಿಸಿ"), ("BNS", r"bharatiya nyaya sanhita|\bbns\b"),
           ("CrPC", r"code of criminal procedure|criminal procedure code|\bcrpc\b"), ("Arms Act", r"arms act"),
           ("NDPS Act", r"narcotic drugs|\bndps\b"), ("Dowry Prohibition Act", r"dowry prohibition"),
           ("Evidence Act", r"evidence act"), ("NI Act", r"negotiable instruments|\bni act\b")]
PROCEDURAL = {"CrPC", "Evidence Act"}
BLOCK = re.compile(r"([A-Za-z][^:\[\]{}]*?)\s*:\s*\{([^}]*)\}")
JSEC = re.compile(r"Section\s+(\S+)\s+of\s+(?:The\s+)?(.+)", re.I)


def norm(t):
    t = str(t).upper().strip(); t = re.sub(r"\(\s*\d+\s*\)", "", t)
    t = re.sub(r"\(\s*([A-Z])\s*\)", r"\1", t); return re.sub(r"[^0-9A-Z]", "", t)


def canon(a):
    for n, p in ALIASES:
        if re.search(p, a, re.I): return n
    return a.strip()


def fir_keys(blob):
    out = set()
    if not isinstance(blob, str): return out
    for a, secs in BLOCK.findall(blob):
        a = canon(a.strip().strip(",[ "))
        if a in PROCEDURAL or a == "BNS": continue
        for s in secs.split(","):
            s = norm(s)
            if s and s != "00MP": out.add(s if a == "IPC" else f"{a}:{s}")
    return out


def judgment_keys(field):
    out = set()
    for part in str(field or "").split("|"):
        m = JSEC.search(part.strip())
        if not m: continue
        s, a = norm(m.group(1)), canon(m.group(2))
        if s and a not in PROCEDURAL: out.add(s if a == "IPC" else f"{a}:{s}")
    return out


def act_features(rows):
    corpus = pd.read_pickle(ROOT / 'integrated/artifacts/case_corpus.pkl')
    J = {str(d): judgment_keys(f) for d, f in zip(corpus.doc_id, corpus.acts_sections)}
    df = Counter(k for ks in J.values() for k in ks); N = len(J)
    idf = lambda k: math.log(1 + N / df.get(k, 1))
    fm = pd.read_csv(ROOT / 'fir_retrieval/fir_retrieval/model/train_meta.csv')
    qc = pickle.load(open(QCACHE, 'rb'))
    q = pd.read_csv(ROOT / 'integrated/evaluation/corpus4210/part1_methods/queries.csv').set_index('fir_code')
    qi = pd.read_csv(ROOT / 'integrated/evaluation/corpus4210/queries_input.csv').set_index('fir_code')
    feats = {}
    for r in rows:
        fir, cond, doc = r['fir_code'], r['condition'], r['doc_id']
        blob = qi.loc[fir, 'acts_and_sections'] if cond == 'full' else q.loc[fir, 'field_given_when_hidden']
        own = fir_keys(blob)
        nbr = Counter()
        for i in qc[fir]['fir_rows']:
            for k in fir_keys(fm.acts_and_sections.iloc[int(i)]): nbr[k] += 1 / 5
        w = dict(nbr); w.update({k: 1.0 for k in own})
        jk = J.get(doc, set()); tot = sum(w.values()) or 1
        m = jk & w.keys(); qidf = sum(idf(k) * v for k, v in w.items()) or 1
        feats[(cond, fir, doc)] = [
            sum(w[k] for k in m) / tot,                                   # act-aware weighted coverage
            len(own & jk) / len(own) if own else 0.,                      # own-section recall
            sum(nbr[k] for k in jk & nbr.keys()) / (sum(nbr.values()) or 1),  # neighbour-only coverage
            float(any(':' in k for k in m)),                              # special-act match (e.g. NI Act:138)
            math.log1p(len(jk)),                                          # substantive sections in judgment
            sum(idf(k) * w[k] for k in m) / qidf,                         # IDF-weighted coverage
            float(not jk),                                                # procedural-only judgment
            len(own & jk) / len(own | jk) if own | jk else 0.,            # Jaccard with own sections
        ]
    return feats


def rankings_for(rows, scores, condition, method):
    ranked = pd.DataFrame(rows)[['fir_code', 'doc_id']].assign(score=scores)
    ranked = ranked.sort_values(['fir_code', 'score', 'doc_id'], ascending=[True, False, True])
    ranked['rank'] = ranked.groupby('fir_code').cumcount() + 1
    ranked['condition'] = condition; ranked['method'] = method
    return ranked, [dict(fir_code=f, condition=condition, method=method) for f in sorted(ranked.fir_code.unique())]


def main():
    OUT.mkdir(exist_ok=False)
    digest = hashlib.sha256(WORKBOOK.read_bytes()).hexdigest()
    rows = json.loads((ROOT / 'research_runs/ranker_development/features_private.json').read_text())
    ce = {(r['fir_code'], r['doc_id']): r['cross_score'] for r in
          json.loads((ROOT / 'research_runs/reasoning_experiment/predictions_private.json').read_text())}
    act = act_features(rows)
    rating_gold, _ = load_source('Rating')            # F01-F10 only; scoring only, never fitting
    per_results, rating_results, selections = [], [], []
    for condition in ('full', 'masked'):
        el = sorted([r for r in rows if r['condition'] == condition], key=lambda r: (r['fir_code'], r['doc_id']))
        groups = np.array([r['fir_code'] for r in el]); base = np.array([r['features'] for r in el], float)
        cross = np.empty((len(base), 22))
        for fir in np.unique(groups):
            ids = np.flatnonzero(groups == fir)
            cross[ids] = cross_features([dict(el[i], cross_score=ce[(fir, el[i]['doc_id'])]) for i in ids])
        A = np.array([act[(condition, r['fir_code'], r['doc_id'])] for r in el])
        mats = {'base': base, 'base+cross': cross, 'base+act': np.hstack([base, A]), 'base+cross+act': np.hstack([cross, A])}
        for fold, (train, hold) in enumerate(GroupKFold(5).split(base, groups=groups), 1):
            training = [el[i] for i in train]; held = [el[i] for i in hold]
            gold, _ = load_source('GRADE', firs=set(groups[train]))
            y = gold.set_index('pair_id').grade.loc[[r['pair_id'] for r in training]].to_numpy()
            choices = []
            for fs, M in mats.items():
                for rep in (1, 2):
                    for name in CONFIGS:
                        pred = np.full(len(train), np.nan)
                        for fit, test in GroupKFold(4).split(M[train], groups=groups[train]):
                            mdl = SingleSourceRanker(name, rep).fit(M[train][fit], y[fit], groups[train][fit], groups[train][test])
                            pred[test] = mdl.predict(M[train][test])
                        rk, runs = rankings_for(training, pred, condition, 'inner')
                        v = score_rankings(rk, gold, runs).groupby('k')[['precision', 'ndcg']].mean()
                        choices.append(dict(name=name, features=fs, replicas=rep, p3=v.loc[3, 'precision'],
                                            n3=v.loc[3, 'ndcg'], p5=v.loc[5, 'precision'], n5=v.loc[5, 'ndcg']))
            pending = []
            for policy, metric, k in POLICIES:
                mk = ('p' if metric == 'precision' else 'n') + str(k); tk = ('n' if metric == 'precision' else 'p') + str(k)
                best = sorted(choices, key=lambda c: (-round(c[mk], 12), -c[tk], c['replicas'], FEATURE_SETS.index(c['features']), c['name']))[0]
                M = mats[best['features']]
                mdl = SingleSourceRanker(best['name'], best['replicas']).fit(M[train], y, groups[train], groups[hold])
                rk, runs = rankings_for(held, mdl.predict(M[hold]), condition, policy)
                rk.to_csv(OUT / f'{condition}_fold{fold}_{policy}_predictions_private.csv', index=False)
                pending.append((rk, runs))
                selections.append(dict(condition=condition, fold=fold, policy=policy, heldout=sorted(set(groups[hold])),
                                       **{k2: (float(v2) if isinstance(v2, (np.floating, float)) else v2) for k2, v2 in best.items()}))
            # held-out labels are read only from here on
            tg, _ = load_source('GRADE', firs=set(groups[hold]))
            base_rk, base_runs = original_rankings(tg)
            base_runs = [r for r in base_runs if r['condition'] == condition]
            base_rk = base_rk[base_rk.condition == condition]
            for rk, runs in pending + [(base_rk, base_runs)]:
                per_results.append(score_rankings(rk, tg, runs))
                rf = [r for r in runs if r['fir_code'] in set(rating_gold.fir_code)]
                if rf:
                    rating_results.append(score_rankings(rk[rk.fir_code.isin({r['fir_code'] for r in rf})], rating_gold, rf))
            print(condition, 'fold', fold, 'done', flush=True)
    per = pd.concat(per_results, ignore_index=True); per.to_csv(OUT / 'per_fir.csv', index=False)
    rat = pd.concat(rating_results, ignore_index=True); rat.to_csv(OUT / 'per_fir_rating_F01_F10.csv', index=False)
    (OUT / 'selection.json').write_text(json.dumps(selections, indent=2))
    paired, rng = [], np.random.default_rng(20261118)
    for condition in ('full', 'masked'):
        legacy = 'D' if condition == 'full' else 'DH'
        for k in (3, 5):
            g = per[(per.condition == condition) & (per.k == k)]
            for policy, _, _ in POLICIES:
                for metric in ('precision', 'ndcg'):
                    p = g.pivot(index='fir_code', columns='method', values=metric); d = (p[policy] - p[legacy]).to_numpy()
                    paired.append(dict(condition=condition, k=k, method=policy, metric=metric, delta=float(d.mean()),
                                       ci95=np.quantile(rng.choice(d, (10000, len(d))).mean(axis=1), [.025, .975]).tolist()))
    assert hashlib.sha256(WORKBOOK.read_bytes()).hexdigest() == digest
    (OUT / 'results.json').write_text(json.dumps(dict(source=str(WORKBOOK), column='GRADE', sha256=digest,
        status='Exploratory nested cross-validation on 30 historically exposed synthetic FIRs; not an independent test',
        metrics=summaries(per), rating_F01_F10=summaries(rat), paired=paired), indent=2))
    print(per.groupby(['condition', 'method', 'k'])[['precision', 'ndcg']].mean().round(4).to_string())
    print('\nScored on Rating (F01-F10 only):')
    print(rat.groupby(['condition', 'method', 'k'])[['precision', 'ndcg']].mean().round(4).to_string())
    print('\nFeature sets chosen:', Counter((s['condition'], s['policy'], s['features']) for s in selections))


if __name__ == '__main__':
    main()
