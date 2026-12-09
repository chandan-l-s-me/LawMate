"""Nested query-level development experiment optimizing P@5 without changing labels."""
from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'integrated/backend'))
import numpy as np
import pandas as pd
import joblib
from sklearn.model_selection import GroupKFold
from precision_reranker import CONFIGURATIONS,fit_classifier,predict_relevance,cross_features
from train_development_ranker import labels_for
from score_hybrid_blind import dcg
OUT=ROOT/'research_runs/precision_development'


def metrics(rows,scores,gold,method,condition):
    results=[]
    frame=pd.DataFrame(rows).assign(score=scores)
    for fir,g in frame.groupby('fir_code'):
        qrels=gold[gold.fir_code==fir].set_index('pair_id')
        if not set(g.pair_id)<=set(qrels.index):raise ValueError('Ungraded candidate cannot be scored as zero')
        top=g.sort_values(['score','doc_id'],ascending=[False,True]).head(5)
        ids=list(top.pair_id);relevant=set(qrels.index[qrels.relevant]);ideal=dcg(sorted(qrels.grade,reverse=True)[:5])
        results.append(dict(fir_code=fir,condition=condition,method=method,
            precision5=len(set(ids)&relevant)/5,
            ndcg5=dcg(qrels.loc[ids,'grade'])/ideal if ideal else 0.,
            recall5=len(set(ids)&relevant)/len(relevant) if relevant else None,
            returned=len(ids)))
    return results


def main():
    OUT.mkdir(exist_ok=False);OUT.chmod(0o700)
    feature_path=ROOT/'research_runs/ranker_development/features_private.json'
    rows=json.loads(feature_path.read_text())
    cross_path=ROOT/'research_runs/reasoning_experiment/predictions_private.json'
    cross={(r['fir_code'],r['doc_id']):r['cross_score'] for r in json.loads(cross_path.read_text())}
    grade_paths=list((ROOT/'integrated/evaluation/corpus4210/graded/part1').glob('*.xlsx'))
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in grade_paths}
    plan=dict(status='Retrospective development only; not independent test',primary_selection='Precision@5; nDCG@5 tie-breaker',
        relevance='Either original lawyer >=2, unchanged corpus4210 rule',
        precision_denominator=5,ndcg='Exponential gain of original mean; original all-method pooled ideal',
        configs=CONFIGURATIONS,features=['original20','original20+cross_logit+cross_rank'],
        outer_folds=5,inner_folds=4,grade_sha256=hashes,
        feature_sha256=hashlib.sha256(feature_path.read_bytes()).hexdigest(),
        partial_new_ratings='Not read for training, selection or scoring in this experiment',
        promotion='No automatic default switch from retrospective CV')
    (OUT/'plan.json').write_text(json.dumps(plan,indent=2))
    results=[];search=[];folds=[]
    for condition in ('full','masked'):
        eligible=sorted([r for r in rows if r['condition']==condition],key=lambda r:(r['fir_code'],r['doc_id']))
        groups=np.array([r['fir_code'] for r in eligible]);x=np.array([r['features'] for r in eligible])
        extended=np.empty((len(x),22))
        for fir in np.unique(groups):
            ids=np.flatnonzero(groups==fir)
            candidates=[dict(eligible[i],cross_score=cross[(fir,eligible[i]['doc_id'])]) for i in ids]
            extended[ids]=cross_features(candidates)
        for fold,(train,hold) in enumerate(GroupKFold(5).split(x,groups=groups),1):
            train_firs=set(groups[train]);hold_firs=set(groups[hold]);assert not train_firs&hold_firs
            training=[eligible[i] for i in train];held=[eligible[i] for i in hold]
            gold=labels_for(train_firs);byid=gold.set_index('pair_id')
            y=np.array([int(byid.loc[r['pair_id'],'relevant']) for r in training])
            choices=[]
            for with_cross,matrix in [(False,x),(True,extended)]:
                for name in CONFIGURATIONS:
                    pred=np.full(len(train),np.nan)
                    for inner_train,inner_hold in GroupKFold(4).split(matrix[train],groups=groups[train]):
                        assert not set(groups[train][inner_train])&set(groups[train][inner_hold])
                        estimator=fit_classifier(name,matrix[train][inner_train],y[inner_train],groups[train][inner_train])
                        pred[inner_hold]=predict_relevance(estimator,matrix[train][inner_hold])
                    measured=metrics(training,pred,gold,name,condition)
                    p=float(np.mean([r['precision5'] for r in measured]));n=float(np.mean([r['ndcg5'] for r in measured]))
                    choices.append((p,n,name,with_cross))
                    search.append(dict(condition=condition,fold=fold,model=name,with_cross=with_cross,inner_p5=p,inner_ndcg5=n))
            p,n,name,with_cross=sorted(choices,key=lambda c:(-round(c[0],12),-c[1],c[2],c[3]))[0]
            matrix=extended if with_cross else x
            estimator=fit_classifier(name,matrix[train],y,groups[train]);pred=predict_relevance(estimator,matrix[hold])
            # Freeze predictions before outer-fold grade access.
            saved=[dict(fir_code=r['fir_code'],doc_id=r['doc_id'],pair_id=r['pair_id'],condition=condition,score=float(s)) for r,s in zip(held,pred)]
            (OUT/f'{condition}_fold{fold}_predictions_private.json').write_text(json.dumps(saved))
            bundle=dict(model=estimator,condition=condition,with_cross=with_cross,feature_count=matrix.shape[1],
                training_query_hashes=sorted({r['query_hash'] for r in training}),status='experimental')
            joblib.dump(bundle,OUT/f'{condition}_fold{fold}.joblib')
            test_gold=labels_for(hold_firs)
            results+=metrics(held,pred,test_gold,'precision_selected',condition)
            legacy=[r for r in held if r['ranks'][2] is not None]
            results+=metrics(legacy,[-r['ranks'][2] for r in legacy],test_gold,'legacy',condition)
            folds.append(dict(condition=condition,fold=fold,selected=name,with_cross=with_cross,
                train_firs=sorted(train_firs),heldout_firs=sorted(hold_firs)))
            (OUT/'folds.json').write_text(json.dumps(folds,indent=2))
            pd.DataFrame(search).to_csv(OUT/'inner_search.csv',index=False)
            print(condition,'fold',fold,'selected',name,'cross',with_cross,flush=True)
    per=pd.DataFrame(results)
    category=pd.read_csv(ROOT/'integrated/evaluation/corpus4210/queries_input.csv')[['fir_code','offence_type','section_status']]
    per=per.merge(category,on='fir_code');per.to_csv(OUT/'per_fir.csv',index=False)
    per.groupby(['condition','method','offence_type'])[['precision5','ndcg5','recall5']].mean().to_csv(OUT/'per_category.csv')
    summaries=[];rng=np.random.default_rng(20261117)
    for condition,g in per.groupby('condition'):
        summary=dict(condition=condition,metrics=g.groupby('method')[['precision5','ndcg5','recall5']].mean().to_dict('index'),paired={})
        for metric in ('precision5','ndcg5','recall5'):
            pivot=g.pivot(index='fir_code',columns='method',values=metric)
            delta=(pivot.precision_selected-pivot.legacy).to_numpy()
            summary['paired'][metric]=dict(delta=float(delta.mean()),ci95=np.quantile(rng.choice(delta,(10000,len(delta)),replace=True).mean(axis=1),[.025,.975]).tolist())
        summaries.append(summary)
    for path,h in hashes.items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    (OUT/'results.json').write_text(json.dumps(dict(status=plan['status'],results=summaries),indent=2))
    print(json.dumps(summaries,indent=2),flush=True)
if __name__=='__main__':main()
