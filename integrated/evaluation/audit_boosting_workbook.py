"""Replay ranking artifacts and independently verify fixed-cutoff precision counts."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'integrated/backend'))
from boosting_ranker import feature_views
from single_workbook_evaluation import WORKBOOK, load_source, score_rankings

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('run', type=Path)
    out = parser.parse_args().run
    result = json.loads((out/'results.json').read_text())
    expected_hash = result['plan']['source_sha256']
    assert hashlib.sha256(WORKBOOK.read_bytes()).hexdigest() == expected_hash
    assert result['observed_grading_sources'] == [str(WORKBOOK.resolve())]
    gold, _ = load_source('GRADE')
    relevant = set(zip(gold.loc[gold.relevant, 'fir_code'], gold.loc[gold.relevant, 'doc_id']))
    raw = json.loads((ROOT/'research_runs/ranker_development/features_private.json').read_text())
    cross = {(r['fir_code'], r['doc_id']): r['cross_score'] for r in
             json.loads((ROOT/'research_runs/reasoning_experiment/predictions_private.json').read_text())}
    signals = None
    if result['plan'].get('deep_retrieval', False):
        retrieval = pd.read_csv(ROOT/'research_runs/conference_live_retrieval/rankings_private.csv')
        signals = {(r.condition,r.fir_code,r.doc_id,r.method): (r.rank,r.score)
                   for r in retrieval.itertuples() if r.method in ('legacy','hybrid_v2')}
    raw = sorted(raw, key=lambda r: (r['fir_code'],r['doc_id']))
    predictions = []
    selections = json.loads((out/'selection.json').read_text())
    for record in selections:
        cond, fold, policy = (record[k] for k in ('condition','fold','policy'))
        stem = f'{cond}_fold{fold}_{policy}'
        train, held = set(record['train_firs']), set(record['heldout_firs'])
        assert not train & held
        for bootstrap in record.get('bootstrap', ()):
            assert set(bootstrap['original_firs']) <= train
        model = joblib.load(out/(stem+'.joblib'))
        assert model['source_sha256'] == expected_hash and model['grade_column'] == 'GRADE'
        rows = [dict(r,cross_score=cross[(r['fir_code'],r['doc_id'])])
                for r in raw if r['condition'] == cond and r['fir_code'] in held]
        assert not {r['query_hash'] for r in rows} & set(model['training_query_hashes'])
        groups = np.array([r['fir_code'] for r in rows])
        assert set(groups) == held
        scores = model['model'].predict(feature_views(rows,signals),groups)
        replay = pd.DataFrame(rows)[['fir_code','doc_id']].assign(score=scores)
        replay = replay.sort_values(['fir_code','score','doc_id'],ascending=[True,False,True])
        replay['rank'] = replay.groupby('fir_code').cumcount()+1
        saved = pd.read_csv(out/(stem+'_predictions_private.csv'))
        pd.testing.assert_frame_equal(replay[['fir_code','doc_id','rank']].reset_index(drop=True),
                                      saved[['fir_code','doc_id','rank']])
        np.testing.assert_allclose(replay.score,saved.score,atol=1e-12,rtol=1e-12)
        predictions.append(saved)
    pred = pd.concat(predictions,ignore_index=True)
    runs = pred[['fir_code','condition','method']].drop_duplicates().to_dict('records')
    assert len(runs) == 30 * 2 * len(result['plan']['policies'])
    rescored = score_rankings(pred,gold,runs)
    earlier = pd.read_csv(out/'per_fir.csv')
    idx = ['fir_code','condition','method','k']
    expected = earlier[earlier.method.isin(result['plan']['policies'])]
    cols = ['precision','dcg','ndcg','recall']
    pd.testing.assert_frame_equal(rescored.set_index(idx).sort_index()[cols],
                                  expected.set_index(idx).sort_index()[cols],atol=1e-12)
    counts = []
    for (condition,policy), rows in pred.groupby(['condition','method']):
        for k in (3,5):
            top = rows[rows['rank']<=k]
            hits = sum((r.fir_code,r.doc_id) in relevant for r in top.itertuples())
            measured = next(r for r in result['metrics']
                            if (r['condition'],r['method'],r['k']) == (condition,policy,k))
            np.testing.assert_allclose(hits/(30*k),measured['precision'],atol=1e-12)
            counts.append(dict(condition=condition,policy=policy,k=k,relevant=hits,slots=30*k))
    pd.DataFrame(counts).to_csv(out/'verified_precision_counts.csv',index=False)
    (out/'verification.json').write_text(json.dumps(dict(
        verified_runs=len(runs),saved_models=len(selections),source_sha256=expected_hash),indent=2))
    print(f'Verified {len(runs)} held-out FIR/condition/policy predictions from {len(selections)} models.')

if __name__ == '__main__':
    main()
