"""One-source scoring of fresh retrieval and independent replay of pairwise predictions."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import pandas as pd
import joblib
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'integrated/backend'))
from precision_reranker import cross_features
from single_workbook_evaluation import load_source,score_rankings,summaries,WORKBOOK,dcg
OUT=ROOT/'research_runs/conference_readiness'
OUT.mkdir(exist_ok=True)

def main():
    gold,_=load_source('GRADE')
    fresh=pd.read_csv(ROOT/'research_runs/conference_live_retrieval/rankings_private.csv')
    known={(r.fir_code,r.doc_id) for r in gold.itertuples()}
    coverage=[];per=[]
    for (condition,method),rows in fresh.groupby(['condition','method']):
        rows=rows[rows['rank']<=5]
        missing=[(r.fir_code,r.doc_id) for r in rows.itertuples() if (r.fir_code,r.doc_id) not in known]
        coverage.append(dict(condition=condition,method=method,ungraded_slots=len(missing),slots=len(rows)))
        if not missing:
            runs=[dict(fir_code=f,condition=condition,method=method) for f in sorted(gold.fir_code.unique())]
            per.append(score_rankings(rows,gold,runs))
    pd.DataFrame(coverage).to_csv(OUT/'live_grade_coverage.csv',index=False)
    if per:
        per=pd.concat(per,ignore_index=True);per.to_csv(OUT/'live_per_fir.csv',index=False)
        (OUT/'live_metrics.json').write_text(json.dumps(summaries(per),indent=2))
    rows=json.loads((ROOT/'research_runs/ranker_development/features_private.json').read_text())
    ce={(r['fir_code'],r['doc_id']):r['cross_score'] for r in json.loads((ROOT/'research_runs/reasoning_experiment/predictions_private.json').read_text())}
    experiment=ROOT/'research_runs/single_workbook_pairwise_training'
    selections=json.loads((experiment/'selection.json').read_text())
    predictions=[]
    for s in selections:
        assert not set(s['train_firs'])&set(s['heldout_firs'])
        stem=f"{s['condition']}_fold{s['fold']}_{s['policy']}"
        bundle=joblib.load(experiment/(stem+'.joblib'))
        saved=pd.read_csv(experiment/(stem+'_predictions_private.csv'))
        for fir in s['heldout_firs']:
            candidates=sorted([dict(r,cross_score=ce[(r['fir_code'],r['doc_id'])]) for r in rows if r['condition']==s['condition'] and r['fir_code']==fir],key=lambda r:r['doc_id'])
            assert not {r['query_hash'] for r in candidates}&set(bundle['training_query_hashes'])
            x=cross_features(candidates) if bundle['with_cross'] else [r['features'] for r in candidates]
            pred=bundle['model'].predict(np.asarray(x))
            actual=saved[saved.fir_code==fir].set_index('doc_id').loc[[r['doc_id'] for r in candidates],'score']
            np.testing.assert_allclose(pred,actual,rtol=1e-12,atol=1e-12)
        predictions.append(saved)
    # Rescore from saved rankings using the canonical unchanged label source.
    pred=pd.concat(predictions,ignore_index=True)
    runs=pred[['fir_code','condition','method']].drop_duplicates().to_dict('records')
    rescored=score_rankings(pred,gold,runs)
    original=pd.read_csv(experiment/'per_fir.csv')
    original=original[original.method=='pairwise_ndcg_at5']
    key=['fir_code','condition','method','k']
    np.testing.assert_allclose(rescored.set_index(key).sort_index()[['precision','ndcg','recall']],
                               original.set_index(key).sort_index()[['precision','ndcg','recall']],atol=1e-12)
    previous=pd.read_csv(ROOT/'research_runs/single_workbook_grade_training/per_fir.csv')
    differences=[];rng=np.random.default_rng(20261118)
    for condition in ['full','masked']:
        new=rescored[(rescored.condition==condition)&(rescored.k==5)].set_index('fir_code')
        old=previous[(previous.condition==condition)&(previous.k==5)&(previous.method=='ndcg_at5')].set_index('fir_code')
        for metric in ['precision','ndcg','recall']:
            d=(new[metric]-old[metric]).to_numpy()
            differences.append(dict(condition=condition,metric=metric,delta=float(d.mean()),
                ci95=np.quantile(rng.choice(d,(10000,len(d)),replace=True).mean(axis=1),[.025,.975]).tolist()))
    # Oracle is a diagnostic ceiling, not an inference method or reported achievement.
    ceilings=[]
    for condition in ['full','masked']:
        for fir,g in gold.groupby('fir_code'):
            eligible={r['doc_id'] for r in rows if r['condition']==condition and r['fir_code']==fir}
            grades=sorted(g[g.doc_id.isin(eligible)].grade,reverse=True)
            for k in [3,5]:
                ceilings.append(dict(condition=condition,fir_code=fir,k=k,
                    oracle_ndcg=dcg(grades[:k])/dcg(sorted(g.grade,reverse=True)[:k]),
                    oracle_precision=sum(v>=2 for v in grades[:k])/k))
    pd.DataFrame(ceilings).to_csv(OUT/'candidate_oracle_DIAGNOSTIC_ONLY.csv',index=False)
    result=json.loads((experiment/'results.json').read_text())
    assert hashlib.sha256(WORKBOOK.read_bytes()).hexdigest()==result['source_sha256']
    (OUT/'pairwise_verification.json').write_text(json.dumps(dict(
        verified_fir_condition_runs=60,source_sha256=result['source_sha256'],
        paired_vs_previous_ndcg_policy=differences,metrics=summaries(rescored)),indent=2))
    print(pd.DataFrame(coverage).to_string(index=False))
    print(json.dumps(differences,indent=2))
if __name__=='__main__':main()
