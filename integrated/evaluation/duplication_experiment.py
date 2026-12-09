"""Controlled exact-duplication ablation; never duplicate held-out examples."""
from pathlib import Path
import sys,json,hashlib,collections
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'integrated/backend'))
import numpy as np
import pandas as pd
import joblib
from sklearn.model_selection import GroupKFold
from precision_reranker import cross_features
from training_resampling import MODES,ResampledClassifier
from precision_experiment import metrics
from train_development_ranker import labels_for
OUT=ROOT/'research_runs/duplication_development'


def main():
    OUT.mkdir(exist_ok=False);OUT.chmod(0o700)
    data=json.loads((ROOT/'research_runs/ranker_development/features_private.json').read_text())
    ce={(r['fir_code'],r['doc_id']):r['cross_score'] for r in json.loads((ROOT/'research_runs/reasoning_experiment/predictions_private.json').read_text())}
    folds=json.loads((ROOT/'research_runs/precision_development/folds.json').read_text())
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'integrated/evaluation/corpus4210/graded/part1').glob('*.xlsx')}
    plan=dict(status='Retrospective training-augmentation experiment, not independent test',
        base_models='Fixed to the previous training-only selected model and features in each outer fold',
        modes=MODES,unique_firs=30,outer_fold_training_unique_firs=24,outer_fold_evaluation_unique_firs=6,
        selection='Four-fold grouped CV inside outer training partition; maximize P@5 then nDCG@5',
        metric_definitions='Unchanged; either original lawyer>=2; original mean exponential gain and original pooled ideal',
        duplicates='Exact copies with unchanged grades; copies retain original identity; no copies in evaluation',
        partial_new_ratings='Not accessed',original_grade_sha256=hashes)
    (OUT/'plan.json').write_text(json.dumps(plan,indent=2))
    results=[];search=[];counts=[];choices=[]
    for fold in folds:
        condition=fold['condition'];number=fold['fold'];name=fold['selected'];with_cross=fold['with_cross']
        eligible=sorted([r for r in data if r['condition']==condition],key=lambda r:(r['fir_code'],r['doc_id']))
        groups=np.array([r['fir_code'] for r in eligible]);x=np.array([r['features'] for r in eligible])
        if with_cross:
            extended=np.empty((len(x),22))
            for fir in np.unique(groups):
                ids=np.flatnonzero(groups==fir)
                extended[ids]=cross_features([dict(eligible[i],cross_score=ce[(fir,eligible[i]['doc_id'])]) for i in ids])
            x=extended
        train=np.flatnonzero(np.isin(groups,fold['train_firs']));hold=np.flatnonzero(np.isin(groups,fold['heldout_firs']))
        training=[eligible[i] for i in train];held=[eligible[i] for i in hold]
        gold=labels_for(set(groups[train]));lookup=gold.set_index('pair_id')
        y=np.array([int(lookup.loc[r['pair_id'],'relevant']) for r in training])
        options=[]
        for mode in MODES:
            pred=np.full(len(train),np.nan)
            for inner,(fit,test) in enumerate(GroupKFold(4).split(x[train],groups=groups[train])):
                model=ResampledClassifier(name,mode).fit(x[train][fit],y[fit],groups[train][fit],groups[train][test])
                pred[test]=model.predict(x[train][test])
            measured=metrics(training,pred,gold,mode,condition)
            p=float(np.mean([r['precision5'] for r in measured]));n=float(np.mean([r['ndcg5'] for r in measured]))
            options.append((p,n,mode));search.append(dict(condition=condition,fold=number,mode=mode,inner_precision5=p,inner_ndcg5=n))
        _,_,selected=sorted(options,key=lambda r:(-round(r[0],12),-r[1],MODES.index(r[2])))[0]
        predictions={}
        for mode in MODES:
            model=ResampledClassifier(name,mode).fit(x[train],y,groups[train],groups[hold])
            predictions[mode]=model.predict(x[hold])
            counts.append(dict(condition=condition,fold=number,mode=mode,original_training_rows=len(train),
                fitted_rows=model.training_rows,unique_training_firs=len(set(groups[train])),unique_training_pairs=len(train),
                evaluation_firs=len(set(groups[hold])),evaluation_pairs=len(hold)))
            if mode=='duplicate_5x':
                # Concrete expanded dataset with provenance, never overwriting sources.
                records=[];copies=collections.Counter()
                for i in model.manifests[0]:
                    r=training[i];copies[r['pair_id']]+=1
                    records.append(dict(original_fir_code=r['fir_code'],original_pair_id=r['pair_id'],doc_id=r['doc_id'],
                        copy_number=copies[r['pair_id']],condition=condition,outer_fold=number,
                        lawyer_1=int(lookup.loc[r['pair_id'],'lawyer_1']),lawyer_2=int(lookup.loc[r['pair_id'],'lawyer_2']),
                        relevant=int(y[i]),features=json.dumps(x[train][i].tolist())))
                pd.DataFrame(records).to_csv(OUT/f'{condition}_fold{number}_training_5x_private.csv',index=False)
            if mode==selected:
                joblib.dump(dict(model=model,condition=condition,with_cross=with_cross,training_firs=fold['train_firs'],
                    excluded_firs=fold['heldout_firs'],status='training replication experiment'),OUT/f'{condition}_fold{number}.joblib')
        saved=[dict(fir_code=r['fir_code'],pair_id=r['pair_id'],doc_id=r['doc_id'],condition=condition,method=mode,score=float(s))
               for mode,pred in predictions.items() for r,s in zip(held,pred)]
        (OUT/f'{condition}_fold{number}_predictions_private.json').write_text(json.dumps(saved))
        # Predictions of every ablation are frozen before outer grades are loaded.
        test_gold=labels_for(set(groups[hold]))
        for mode,pred in predictions.items():results+=metrics(held,pred,test_gold,mode,condition)
        results+=metrics(held,predictions[selected],test_gold,'inner_selected',condition)
        legacy=[r for r in held if r['ranks'][2] is not None]
        results+=metrics(legacy,[-r['ranks'][2] for r in legacy],test_gold,'legacy',condition)
        choices.append(dict(condition=condition,fold=number,base_model=name,selected_augmentation=selected))
        pd.DataFrame(counts).to_csv(OUT/'training_counts.csv',index=False)
        pd.DataFrame(search).to_csv(OUT/'inner_search.csv',index=False)
        (OUT/'selection.json').write_text(json.dumps(choices,indent=2))
        print(condition,'fold',number,'selected',selected,flush=True)
    per=pd.DataFrame(results);category=pd.read_csv(ROOT/'integrated/evaluation/corpus4210/queries_input.csv')[['fir_code','offence_type','section_status']]
    per=per.merge(category,on='fir_code');per.to_csv(OUT/'per_fir.csv',index=False)
    per.groupby(['condition','method','offence_type'])[['precision5','ndcg5','recall5']].mean().to_csv(OUT/'per_category.csv')
    summary=[];rng=np.random.default_rng(20261117)
    for condition,g in per.groupby('condition'):
        comparisons={}
        for metric in ('precision5','ndcg5','recall5'):
            p=g.pivot(index='fir_code',columns='method',values=metric)
            delta=(p.inner_selected-p['none']).to_numpy()
            comparisons[metric]=dict(delta=float(delta.mean()),ci95=np.quantile(rng.choice(delta,(10000,len(delta)),replace=True).mean(axis=1),[.025,.975]).tolist())
        summary.append(dict(condition=condition,metrics=g.groupby('method')[['precision5','ndcg5','recall5']].mean().to_dict('index'),
            inner_selected_vs_no_duplication=comparisons))
    for path,digest in hashes.items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest
    (OUT/'results.json').write_text(json.dumps(dict(status=plan['status'],results=summary),indent=2))
    print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':main()
