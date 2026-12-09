"""Nested FIR-level CV with training-only bagging and unchanged primary metrics."""
import os
os.environ.setdefault('OMP_NUM_THREADS','1')
os.environ.setdefault('MPLCONFIGDIR',str(__import__('pathlib').Path('research_runs/matplotlib_cache').resolve()))
from pathlib import Path
import sys,json,hashlib,warnings
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'research_runs/python_packages'),str(ROOT/'integrated/backend')]
import numpy as np
import pandas as pd
import joblib
from sklearn.model_selection import GroupKFold
from ensemble_ranker import RankModel,rank_percentiles,LABEL_GAINS
from train_development_ranker import labels_for,evaluate,legacy_scores
OUT=ROOT/'research_runs/nested_ensembles'
CONFIGS=['lgb4','lgb8','xgb2','xgb3','extra_trees','random_forest','bagged_lgb','rank_ensemble']
warnings.filterwarnings('ignore',message='X does not have valid feature names')


def main():
    OUT.mkdir(exist_ok=False);os.chmod(OUT,0o700)
    source=ROOT/'research_runs/ranker_development/features_private.json'
    rows=json.loads(source.read_text())
    cross=json.loads((ROOT/'research_runs/reasoning_experiment/predictions_private.json').read_text())
    lookup={(r['fir_code'],r['doc_id']):r['cross_score'] for r in cross}
    plan=dict(status='Retrospective development, never independent confirmation',outer_folds=5,inner_folds=4,
        configurations=CONFIGS,feature_sets=['original_20','original_plus_cross_encoder'],
        bootstrap='8 resamples of whole training FIR groups; no copies in held-out groups',
        metric='nDCG@5; gain=2**mean(original grades)-1; unchanged original union IDCG',
        lightgbm_label_gain=LABEL_GAINS,xgboost_gain='exponential targets, linear internal gain',
        source_feature_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        selection='Choose config and features on inner folds only, then predict excluded outer FIRs')
    (OUT/'plan.json').write_text(json.dumps(plan,indent=2))
    all_metrics=[];folds=[];search=[];predictions=[]
    for condition in ['full','masked']:
        eligible=sorted([r for r in rows if r['condition']==condition],key=lambda r:(r['fir_code'],r['doc_id']))
        groups=np.array([r['fir_code'] for r in eligible])
        x=np.array([r['features'] for r in eligible]);ce=np.array([lookup[(r['fir_code'],r['doc_id'])] for r in eligible])
        rich=np.column_stack([x,ce,rank_percentiles(ce,groups)])
        for outer,(train,test) in enumerate(GroupKFold(5).split(x,groups=groups),1):
            training_firs=set(groups[train]);heldout=set(groups[test]);assert not training_firs&heldout
            train_gold=labels_for(training_firs)
            train_rows=[eligible[i] for i in train];test_rows=[eligible[i] for i in test]
            y=np.array([train_gold.set_index('pair_id').loc[r['pair_id'],'grade'] for r in train_rows])
            choices=[]
            for feature_name,matrix in [('original_20',x),('original_plus_cross_encoder',rich)]:
                for name in CONFIGS:
                    out=np.full(len(train),np.nan)
                    for fit,hold in GroupKFold(4).split(matrix[train],groups=groups[train]):
                        assert not set(groups[train][fit])&set(groups[train][hold])
                        estimator=RankModel(name).fit(matrix[train][fit],y[fit],groups[train][fit])
                        out[hold]=estimator.predict(matrix[train][hold],groups[train][hold])
                    metric=evaluate(train_rows,out,train_gold,name,condition,'inner_cv')
                    value=float(np.mean([r['ndcg5'] for r in metric]))
                    choices.append((value,name,feature_name))
                    search.append(dict(condition=condition,fold=outer,model=name,features=feature_name,inner_ndcg5=value))
            _,name,feature_name=sorted(choices,key=lambda c:(-c[0],c[1],c[2]))[0]
            matrix=x if feature_name=='original_20' else rich
            estimator=RankModel(name).fit(matrix[train],y,groups[train])
            scores=estimator.predict(matrix[test],groups[test])
            held_predictions=[dict(fir_code=r['fir_code'],doc_id=r['doc_id'],condition=condition,
                fold=outer,score=float(s)) for r,s in zip(test_rows,scores)]
            predictions.extend(held_predictions)
            (OUT/f'{condition}_fold{outer}_predictions_private.json').write_text(json.dumps(held_predictions))
            joblib.dump(dict(model=estimator,features=feature_name,condition=condition,training_firs=sorted(training_firs),
                excluded_firs=sorted(heldout)),OUT/f'{condition}_fold{outer}.joblib')
            # Only after predictions are persisted does outer scoring read held-out grades.
            test_gold=labels_for(heldout)
            all_metrics+=evaluate(test_rows,scores,test_gold,'nested_selected',condition,'outer_cv')
            all_metrics+=legacy_scores(test_rows,test_gold,condition,'outer_cv')
            folds.append(dict(condition=condition,fold=outer,selected_model=name,selected_features=feature_name,
                train_firs=sorted(training_firs),heldout_firs=sorted(heldout)))
            print(condition,'fold',outer,'completed; selected',name,feature_name,flush=True)
            (OUT/'folds.json').write_text(json.dumps(folds,indent=2))
            pd.DataFrame(search).to_csv(OUT/'inner_search.csv',index=False)
    per=pd.DataFrame(all_metrics)
    categories=pd.read_csv(ROOT/'integrated/evaluation/corpus4210/queries_input.csv')[['fir_code','offence_type','section_status']]
    per=per.merge(categories,on='fir_code');per.to_csv(OUT/'outer_per_fir.csv',index=False)
    per.groupby(['condition','method','offence_type'])[['ndcg5','recall5']].mean().to_csv(OUT/'outer_per_category.csv')
    summary=[];rng=np.random.default_rng(20261116)
    for condition,g in per.groupby('condition'):
        p=g.pivot(index='fir_code',columns='method',values='ndcg5');delta=(p.nested_selected-p.legacy).to_numpy()
        summary.append(dict(condition=condition,n=len(p),ndcg5=p.mean().to_dict(),
            recall5=g.groupby('method').recall5.mean().to_dict(),paired_delta=float(delta.mean()),
            paired_ci95=np.quantile(rng.choice(delta,(10000,len(delta)),replace=True).mean(axis=1),[.025,.975]).tolist()))
    result=dict(status=plan['status'],results=summary,folds=folds)
    (OUT/'results.json').write_text(json.dumps(result,indent=2));print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':main()
