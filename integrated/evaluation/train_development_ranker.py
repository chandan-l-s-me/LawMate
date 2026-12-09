"""Frozen train/validation development experiment. Never a confirmatory test."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import pandas as pd
import joblib
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import GroupKFold
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'integrated/backend'))
from learned_reranker import FEATURES,RANK_FEATURES
from score_hybrid_blind import dcg
OUT=ROOT/'research_runs/ranker_development';ROUND=ROOT/'integrated/evaluation/corpus4210'


def labels_for(firs):
    # Selection is by FIR before grade columns are joined. Validation labels never
    # enter the training table or model-selection folds.
    key=pd.read_csv(ROUND/'part1_methods/_reveal_key_DO_NOT_SHARE.csv')
    key=key[key.fir_code.isin(firs)].copy()
    for i in (1,2):
        sheet=pd.read_excel(ROUND/f'graded/part1/Lawyer{i}.xlsx',sheet_name='Part A - judgments')
        selected=sheet[sheet.pair_id.isin(key.pair_id)].set_index('pair_id').GRADE
        if not selected.isin([0,1,2,3]).all() or len(selected)!=len(key):raise ValueError('Missing grades')
        key[f'lawyer_{i}']=key.pair_id.map(selected)
    key['grade']=(key.lawyer_1+key.lawyer_2)/2
    key['relevant']=(key.lawyer_1>=2)|(key.lawyer_2>=2)
    return key


def model(name):
    if name=='rich_ridge':return make_pipeline(StandardScaler(),Ridge(alpha=40.))
    return ExtraTreesRegressor(n_estimators=200,max_depth=6,min_samples_leaf=5,
        max_features=.85,random_state=13,n_jobs=1)


def evaluate(rows,predictions,grades,method,condition,split):
    table=pd.DataFrame(rows).assign(prediction=predictions)
    scored=[]
    for fir,group in table.groupby('fir_code'):
        gold=grades[grades.fir_code==fir].set_index('pair_id')
        ideal=dcg(sorted(gold.grade,reverse=True)[:5]);relevant=set(gold.index[gold.relevant])
        ranked=group.sort_values(['prediction','doc_id'],ascending=[False,True]).head(5)
        picked=list(ranked.pair_id)
        scored.append(dict(fir_code=fir,condition=condition,method=method,split=split,
            ndcg5=dcg(gold.loc[picked,'grade'])/ideal if ideal else 0,
            recall5=len(set(picked)&relevant)/len(relevant) if relevant else np.nan,
            candidate_recall=len(set(group.pair_id)&relevant)/len(relevant) if relevant else np.nan))
    return scored


def legacy_scores(rows,grades,condition,split):
    # A missing legacy rank is NOT a returned judgment, including when it has a grade.
    kept=[r for r in rows if r['ranks'][2] is not None]
    return evaluate(kept,[-r['ranks'][2] for r in kept],grades,'legacy',condition,split)


def main():
    if (OUT/'development_results.json').exists():raise FileExistsError('Do not overwrite the experiment')
    plan=json.loads((OUT/'split_and_plan.json').read_text());rows=json.loads((OUT/'features_private.json').read_text())
    train=set(plan['training']);val=set(plan['validation']);assert not train&val
    train_gold=labels_for(train);cv_results=[];selected={};pending=[]
    for condition in ['full','masked']:
        training=[r for r in rows if r['condition']==condition and r['fir_code'] in train]
        validation=[r for r in rows if r['condition']==condition and r['fir_code'] in val]
        x=np.array([r['features'] for r in training]);groups=np.array([r['fir_code'] for r in training])
        y=np.array([train_gold.set_index('pair_id').loc[r['pair_id'],'grade'] for r in training])
        choices=[]
        for name in plan['planned_models']:
            count=RANK_FEATURES if name=='rank_extra_trees' else len(FEATURES)
            predictions=np.full(len(training),np.nan)
            for fit,hold in GroupKFold(5).split(x,y,groups):
                assert not set(groups[fit])&set(groups[hold])
                estimator=model(name);estimator.fit(x[fit,:count],y[fit]);predictions[hold]=estimator.predict(x[hold,:count])
            scores=evaluate(training,predictions,train_gold,name,condition,'training_cv')
            cv_results.extend(scores);choices.append((np.mean([s['ndcg5'] for s in scores]),name,count))
        _,name,count=sorted(choices,key=lambda x:(-x[0],x[1]))[0]
        selected[condition]=name
        estimator=model(name);estimator.fit(x[:,:count],y)
        bundle=dict(model=estimator,condition=condition,features=FEATURES,feature_count=count,
            training_query_hashes=sorted({r['query_hash'] for r in training}),
            training_firs=sorted(train),status='development only',feature_hash=plan['feature_sha256'])
        joblib.dump(bundle,OUT/f'{condition}_development_model.joblib')
        predictions=estimator.predict(np.array([r['features'] for r in validation])[:,:count])
        pending.append((condition,validation,predictions))
    # Persist every validation prediction BEFORE reading validation grades.
    predictions=[dict(fir_code=r['fir_code'],condition=c,doc_id=r['doc_id'],pair_id=r['pair_id'],prediction=float(p))
        for c,rs,ps in pending for r,p in zip(rs,ps)]
    (OUT/'validation_predictions_private.json').write_text(json.dumps(predictions))
    val_gold=labels_for(val);validation_results=[]
    for condition,rs,ps in pending:
        validation_results+=evaluate(rs,ps,val_gold,selected[condition],condition,'validation')
        validation_results+=legacy_scores(rs,val_gold,condition,'validation')
    pd.DataFrame(cv_results).to_csv(OUT/'training_cv_per_fir.csv',index=False)
    per=pd.DataFrame(validation_results)
    categories=pd.read_csv(ROUND/'queries_input.csv')[['fir_code','offence_type','section_status']]
    per=per.merge(categories,on='fir_code');per.to_csv(OUT/'validation_per_fir.csv',index=False)
    per.groupby(['condition','method','offence_type'])[['ndcg5','recall5']].mean().to_csv(OUT/'validation_per_category.csv')
    summary=[];rng=np.random.default_rng(20261116)
    for condition,g in per.groupby('condition'):
        pivot=g.pivot(index='fir_code',columns='method',values='ndcg5')
        delta=(pivot[selected[condition]]-pivot.legacy).to_numpy()
        summary.append(dict(condition=condition,selected_model=selected[condition],validation_firs=len(pivot),
            legacy_ndcg5=float(pivot.legacy.mean()),ranker_ndcg5=float(pivot[selected[condition]].mean()),
            paired_delta=float(delta.mean()),paired_ci95=np.quantile(rng.choice(delta,(10000,len(delta)),replace=True).mean(axis=1),[.025,.975]).tolist()))
    result=dict(status='retrospective development validation; not independent test',
        plan=plan,training_cv=pd.DataFrame(cv_results).groupby(['condition','method']).ndcg5.mean().reset_index().to_dict('records'),
        validation=summary,supervised_candidate_counts={c:sum(r['condition']==c for r in rows) for c in ['full','masked']},
        grade_hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROUND/'graded/part1').glob('*.xlsx')})
    (OUT/'development_results.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
