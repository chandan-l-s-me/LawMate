"""Additional exploratory pairwise experiment on GRADE only.

Model/configuration set is fixed before this run. Prior development exposure
remains; comparison with earlier outer results is exploratory.
"""
from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'integrated/backend'))
import numpy as np
import pandas as pd
import joblib
from sklearn.model_selection import GroupKFold
from pairwise_ranker import CONFIGS,SingleSourceRanker
from precision_reranker import cross_features
from single_workbook_evaluation import WORKBOOK,load_source,score_rankings,original_rankings,summaries

OUT=ROOT/'research_runs/single_workbook_pairwise_training'
POLICIES=(('pairwise_ndcg_at5','ndcg',5),)


def rankings_for(rows,scores,condition,method):
    ranked=pd.DataFrame(rows)[['fir_code','doc_id']].assign(score=scores)
    ranked=ranked.sort_values(['fir_code','score','doc_id'],ascending=[True,False,True])
    ranked['rank']=ranked.groupby('fir_code').cumcount()+1
    ranked['condition']=condition;ranked['method']=method
    runs=[dict(fir_code=f,condition=condition,method=method) for f in sorted(ranked.fir_code.unique())]
    return ranked,runs


def main():
    OUT.mkdir(exist_ok=False);OUT.chmod(0o700)
    digest=hashlib.sha256(WORKBOOK.read_bytes()).hexdigest()
    # Enforce one permitted Excel source at runtime, including helper calls.
    excel_reader=pd.read_excel
    observed_sources=set()
    def only_workbook(io,*args,**kwargs):
        path=Path(io).resolve()
        if path!=WORKBOOK.resolve():raise ValueError('An unauthorized grading workbook was requested')
        observed_sources.add(str(path))
        return excel_reader(io,*args,**kwargs)
    pd.read_excel=only_workbook
    rows=json.loads((ROOT/'research_runs/ranker_development/features_private.json').read_text())
    ce={(r['fir_code'],r['doc_id']):r['cross_score'] for r in json.loads((ROOT/'research_runs/reasoning_experiment/predictions_private.json').read_text())}
    plan=dict(source=str(WORKBOOK),grade_column='GRADE',source_sha256=digest,
        excluded_labels=['Rating','all other grading workbooks'],policies=POLICIES,models=CONFIGS,
        feature_options=['20 label-free retrieval/statute features','same plus frozen pretrained cross-encoder scores'],
        replicas=[1],outer_folds=5,inner_folds=4,
        selection='Each policy selects model/features/replicas on inner folds, before outer labels are scored',
        metrics='P=GRADE>=2; exponential DCG, log2 discounts, nDCG original 455-pair ideal; always report @3 and @5',
        candidates='Original condition-specific retrieved union only, 359 full/326 masked',
        historical_primary=5,supplementary=3,status='Retrospective single-assessor development; not independent confirmation',
        feature_provenance='Reused label-free retrieval features and frozen pretrained scores; no previously trained reranker reused',
        design_caveat='The dataset and feature design have historical exposure; fresh fitting does not undo this')
    (OUT/'plan.json').write_text(json.dumps(plan,indent=2))
    per_results=[];search=[];selections=[]
    for condition in ('full','masked'):
        eligible=sorted([r for r in rows if r['condition']==condition],key=lambda r:(r['fir_code'],r['doc_id']))
        groups=np.array([r['fir_code'] for r in eligible]);x=np.array([r['features'] for r in eligible])
        extended=np.empty((len(x),22))
        for fir in np.unique(groups):
            ids=np.flatnonzero(groups==fir)
            extended[ids]=cross_features([dict(eligible[i],cross_score=ce[(fir,eligible[i]['doc_id'])]) for i in ids])
        for fold,(train,hold) in enumerate(GroupKFold(5).split(x,groups=groups),1):
            training=[eligible[i] for i in train];held=[eligible[i] for i in hold]
            gold,coverage=load_source('GRADE',firs=set(groups[train]))
            if set(gold.fir_code)!=set(groups[train]):raise ValueError('Incomplete training FIR')
            mapping=gold.set_index('pair_id').grade
            y=np.array([mapping.loc[r['pair_id']] for r in training])
            choices=[]
            for with_cross,matrix in [(False,x),(True,extended)]:
                for replicas in (1,):
                    for name in CONFIGS:
                        pred=np.full(len(train),np.nan)
                        for fit,test in GroupKFold(4).split(matrix[train],groups=groups[train]):
                            model=SingleSourceRanker(name,replicas).fit(matrix[train][fit],y[fit],groups[train][fit],groups[train][test])
                            pred[test]=model.predict(matrix[train][test])
                        ranks,runs=rankings_for(training,pred,condition,'inner')
                        measured=score_rankings(ranks,gold,runs)
                        values=measured.groupby('k')[['precision','dcg','ndcg','recall']].mean()
                        choice=dict(name=name,with_cross=with_cross,replicas=replicas,
                            p3=float(values.loc[3,'precision']),n3=float(values.loc[3,'ndcg']),
                            p5=float(values.loc[5,'precision']),n5=float(values.loc[5,'ndcg']))
                        choices.append(choice);search.append(dict(condition=condition,fold=fold,**choice))
            pending=[]
            for policy,metric,k in POLICIES:
                main_key=('p' if metric=='precision' else 'n')+str(k)
                tie_key=('n' if metric=='precision' else 'p')+str(k)
                best=sorted(choices,key=lambda c:(-round(c[main_key],12),-c[tie_key],c['replicas'],c['with_cross'],c['name']))[0]
                matrix=extended if best['with_cross'] else x
                model=SingleSourceRanker(best['name'],best['replicas']).fit(matrix[train],y,groups[train],groups[hold])
                scores=model.predict(matrix[hold])
                ranks,runs=rankings_for(held,scores,condition,policy)
                ranks.to_csv(OUT/f'{condition}_fold{fold}_{policy}_predictions_private.csv',index=False)
                bundle=dict(model=model,grade_column='GRADE',source_sha256=digest,condition=condition,
                    with_cross=best['with_cross'],feature_count=matrix.shape[1],
                    training_query_hashes=sorted({r['query_hash'] for r in training}),policy=policy)
                joblib.dump(bundle,OUT/f'{condition}_fold{fold}_{policy}.joblib')
                pending.append((ranks,runs))
                selections.append(dict(condition=condition,fold=fold,policy=policy,train_firs=sorted(set(groups[train])),
                    heldout_firs=sorted(set(groups[hold])),**best))
            # No outer labels supplied to fitting or selection; scoring begins here.
            test_gold,coverage=load_source('GRADE',firs=set(groups[hold]))
            if set(test_gold.fir_code)!=set(groups[hold]):raise ValueError('Incomplete held-out FIR')
            for ranks,runs in pending:per_results.append(score_rankings(ranks,test_gold,runs))
            baseline,baseline_runs=original_rankings(test_gold)
            baseline=baseline[baseline.condition==condition]
            baseline_runs=[r for r in baseline_runs if r['condition']==condition]
            per_results.append(score_rankings(baseline,test_gold,baseline_runs))
            pd.DataFrame(search).to_csv(OUT/'inner_search.csv',index=False)
            (OUT/'selection.json').write_text(json.dumps(selections,indent=2))
            print(condition,'fold',fold,'pairwise policy evaluated',flush=True)
    per=pd.concat(per_results,ignore_index=True)
    if per.duplicated(['condition','method','fir_code','k']).any():raise ValueError('Repeated evaluation FIR')
    category=pd.read_csv(ROOT/'integrated/evaluation/corpus4210/queries_input.csv')[['fir_code','offence_type','section_status']]
    per=per.merge(category,on='fir_code');per.to_csv(OUT/'per_fir.csv',index=False)
    per.groupby(['condition','method','k','offence_type'])[['precision','dcg','ndcg','recall']].mean().to_csv(OUT/'per_category.csv')
    paired=[];rng=np.random.default_rng(20261118)
    for condition in ('full','masked'):
        legacy='D' if condition=='full' else 'DH'
        for k in (3,5):
            group=per[(per.condition==condition)&(per.k==k)]
            for policy,_,_ in POLICIES:
                for metric in ['precision','ndcg']:
                    pivot=group.pivot(index='fir_code',columns='method',values=metric)
                    delta=(pivot[policy]-pivot[legacy]).to_numpy()
                    paired.append(dict(condition=condition,k=k,method=policy,metric=metric,delta=float(delta.mean()),
                        ci95=np.quantile(rng.choice(delta,(10000,len(delta)),replace=True).mean(axis=1),[.025,.975]).tolist()))
    result=dict(source=str(WORKBOOK),column='GRADE',source_sha256=digest,observed_grading_sources=sorted(observed_sources),
        status=plan['status'],metrics=summaries(per),paired=paired)
    assert hashlib.sha256(WORKBOOK.read_bytes()).hexdigest()==digest
    (OUT/'results.json').write_text(json.dumps(result,indent=2))
    print(per.groupby(['condition','method','k'])[['precision','dcg','ndcg','recall']].mean().to_string(),flush=True)
if __name__=='__main__':main()
