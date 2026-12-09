"""Nested learned/legacy rank fusion on the predeclared expanded full-section pool."""
from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'integrated/backend'))
import numpy as np
import pandas as pd
import joblib
from sklearn.model_selection import GroupKFold
from expanded_pool_experiment import keys_and_features,read_grades,ROUND
from precision_reranker import CONFIGURATIONS,fit_classifier,predict_relevance
from precision_experiment import metrics
OUT=ROOT/'research_runs/protected_fusion_development'
WEIGHTS=(0.,.25,.5,.75,1.)


def fuse(rows,predictions,weight):
    scores=np.zeros(len(rows));groups=np.array([r['fir_code'] for r in rows])
    for fir in np.unique(groups):
        ids=np.flatnonzero(groups==fir)
        ordered=sorted(ids,key=lambda i:(-predictions[i],rows[i]['doc_id']))
        ranks={i:r for r,i in enumerate(ordered,1)}
        for i in ids:
            legacy=rows[i]['ranks'][2]
            scores[i]=(1-weight)*(1/legacy if legacy else 0)+weight/ranks[i]
    return scores


def main():
    OUT.mkdir(exist_ok=False);OUT.chmod(0o700)
    registry,rows=keys_and_features()
    folds=[f for f in json.loads((ROOT/'research_runs/precision_development/folds.json').read_text()) if f['condition']=='full']
    plan=dict(status='Retrospective expanded-pool development; not independent',models=CONFIGURATIONS,weights=WEIGHTS,
        selection='Four inner FIR-grouped folds; P@5 then nDCG@5; choose model and blend without outer labels',
        metric_pool='558 graded pairs; full-condition candidates from eight actual source lists',
        candidate_count=len(rows),graded_pairs=len(registry),unchanged_grades=True,partial_Rating='Not accessed')
    (OUT/'plan.json').write_text(json.dumps(plan,indent=2))
    x=np.array([r['features'] for r in rows]);groups=np.array([r['fir_code'] for r in rows])
    results=[];search=[];selected=[]
    for fold in folds:
        train=np.flatnonzero(np.isin(groups,fold['train_firs']));hold=np.flatnonzero(np.isin(groups,fold['heldout_firs']))
        training=[rows[i] for i in train];held=[rows[i] for i in hold]
        gold=read_grades(set(groups[train]),registry);byid=gold.set_index('pair_id')
        y=np.array([int(byid.loc[r['pair_id'],'relevant']) for r in training]);options=[]
        for name in CONFIGURATIONS:
            out=np.full(len(train),np.nan)
            for fit,test in GroupKFold(4).split(x[train],groups=groups[train]):
                assert not set(groups[train][fit])&set(groups[train][test])
                model=fit_classifier(name,x[train][fit],y[fit],groups[train][fit])
                out[test]=predict_relevance(model,x[train][test])
            for weight in WEIGHTS:
                scores=fuse(training,out,weight);measured=metrics(training,scores,gold,'fusion','full')
                precision=float(np.mean([r['precision5'] for r in measured]));ndcg=float(np.mean([r['ndcg5'] for r in measured]))
                options.append((precision,ndcg,weight,name))
                search.append(dict(fold=fold['fold'],model=name,weight=weight,inner_p5=precision,inner_ndcg5=ndcg))
        _,_,weight,name=sorted(options,key=lambda t:(-round(t[0],12),-t[1],t[2],t[3]))[0]
        model=fit_classifier(name,x[train],y,groups[train]);prob=predict_relevance(model,x[hold]);scores=fuse(held,prob,weight)
        saved=[dict(fir_code=r['fir_code'],pair_id=r['pair_id'],doc_id=r['doc_id'],score=float(s)) for r,s in zip(held,scores)]
        (OUT/f"fold{fold['fold']}_predictions_private.json").write_text(json.dumps(saved))
        joblib.dump(dict(model=model,weight=weight,training_firs=fold['train_firs'],excluded_firs=fold['heldout_firs']),OUT/f"fold{fold['fold']}.joblib")
        test_gold=read_grades(set(groups[hold]),registry)
        results+=metrics(held,scores,test_gold,'selected_fusion','full')
        legacy=[r for r in held if r['ranks'][2] is not None]
        results+=metrics(legacy,[-r['ranks'][2] for r in legacy],test_gold,'legacy','full')
        selected.append(dict(fold=fold['fold'],model=name,learned_weight=weight))
        print('Fusion fold',fold['fold'],'selected',name,weight,flush=True)
    per=pd.DataFrame(results);category=pd.read_csv(ROUND/'queries_input.csv')[['fir_code','offence_type']]
    per=per.merge(category,on='fir_code');per.to_csv(OUT/'per_fir.csv',index=False)
    per.groupby(['method','offence_type'])[['precision5','ndcg5','recall5']].mean().to_csv(OUT/'per_category.csv')
    pd.DataFrame(search).to_csv(OUT/'inner_search.csv',index=False);(OUT/'selection.json').write_text(json.dumps(selected,indent=2))
    paired={};rng=np.random.default_rng(20261118)
    for metric in ['precision5','ndcg5','recall5']:
        p=per.pivot(index='fir_code',columns='method',values=metric);delta=(p.selected_fusion-p.legacy).to_numpy()
        paired[metric]=dict(delta=float(delta.mean()),ci95=np.quantile(rng.choice(delta,(10000,len(delta)),replace=True).mean(axis=1),[.025,.975]).tolist())
    result=dict(status=plan['status'],metrics=per.groupby('method')[['precision5','ndcg5','recall5']].mean().to_dict('index'),paired=paired)
    (OUT/'results.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
