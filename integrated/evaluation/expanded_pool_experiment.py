"""Use genuine Part 2 graded pairs, with fixed expanded-pool evaluation."""
from pathlib import Path
import sys,json,hashlib
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'integrated/backend'))
import numpy as np
import pandas as pd
import joblib
from sklearn.model_selection import GroupKFold
from precision_reranker import CONFIGURATIONS,fit_classifier,predict_relevance
from multisource_retrieval import SOURCES,feature_vector
from precision_experiment import metrics
ROUND=ROOT/'integrated/evaluation/corpus4210';OUT=ROOT/'research_runs/expanded_pool_development'


def keys_and_features():
    a=pd.read_csv(ROUND/'part1_methods/_reveal_key_DO_NOT_SHARE.csv')
    b=pd.read_csv(ROUND/'part2_ratios/_reveal_key_DO_NOT_SHARE.csv')
    shared=a.merge(b,on='pair_id',suffixes=('_a','_b'))
    for field in ['fir_code','doc_id']:
        if not (shared[field+'_a']==shared[field+'_b']).all():raise ValueError('Pair identity mismatch')
    for field in ['rank_B','rank_D']:
        if not shared[field+'_a'].fillna(0).eq(shared[field+'_b'].fillna(0)).all():raise ValueError('Shared source ranking mismatch')
    columns=['pair_id','fir_code','doc_id','rank_A','rank_B','rank_D']
    merged=a[columns].merge(b[['pair_id','fir_code','doc_id','rank_R00','rank_R20','rank_R40','rank_R50','rank_R80','rank_B','rank_D']],
        on=['pair_id','fir_code','doc_id'],how='outer',suffixes=('','_ratio'),validate='one_to_one')
    for col in ['rank_B','rank_D']:merged[col]=merged[col].combine_first(merged[col+'_ratio'])
    merged['original_eligible']=merged[['rank_A','rank_B','rank_D']].notna().any(axis=1)
    rank_columns=['rank_A','rank_B','rank_D','rank_R00','rank_R20','rank_R40','rank_R50','rank_R80']
    eligible=merged[merged[rank_columns].notna().any(axis=1)].sort_values(['fir_code','doc_id'])
    metadata=pd.read_json(ROOT/'integrated/artifacts/case_meta.json').set_index('doc_id',drop=False)
    result=[]
    for r in eligible.to_dict('records'):
        ranks=[int(r[c]) if pd.notna(r[c]) else None for c in rank_columns]
        result.append(dict(fir_code=r['fir_code'],pair_id=r['pair_id'],doc_id=r['doc_id'],ranks=ranks,
            original_eligible=bool(r['original_eligible']),features=feature_vector(ranks,metadata.loc[r['doc_id']])))
    return merged[['pair_id','fir_code','doc_id']],result


def read_grades(firs,registry):
    selected=registry[registry.fir_code.isin(firs)].copy()
    for lawyer in [1,2]:
        frames=[]
        for part in ['part1','part2']:
            sheet=pd.read_excel(ROUND/f'graded/{part}/Lawyer{lawyer}.xlsx',sheet_name='Part A - judgments')
            frames.append(sheet[sheet.pair_id.isin(selected.pair_id)][['pair_id','GRADE']])
        grades=pd.concat(frames)
        if grades.pair_id.duplicated().any():raise ValueError('Duplicate grades across packets')
        if not grades.GRADE.isin([0,1,2,3]).all() or set(grades.pair_id)!=set(selected.pair_id):raise ValueError('Incomplete grades')
        selected[f'lawyer_{lawyer}']=selected.pair_id.map(grades.set_index('pair_id').GRADE)
    selected['grade']=(selected.lawyer_1+selected.lawyer_2)/2
    selected['relevant']=(selected.lawyer_1>=2)|(selected.lawyer_2>=2)
    return selected


def main():
    OUT.mkdir(exist_ok=False);OUT.chmod(0o700)
    registry,rows=keys_and_features()
    folds=[f for f in json.loads((ROOT/'research_runs/precision_development/folds.json').read_text()) if f['condition']=='full']
    plan=dict(status='Retrospective full-section development; not independent test',sources=SOURCES,
        independent_FIRs=30,graded_union_pairs=len(registry),eligible_candidates=len(rows),original_eligible_candidates=sum(r['original_eligible'] for r in rows),
        comparison='Same expanded full-section candidate pool and common 558-pair union ideal for every method',
        arms=['train_original_eligible','train_expanded_eligible'],configs=CONFIGURATIONS,
        selection='Four FIR-grouped inner folds; Precision@5 primary, nDCG@5 tie-breaker',
        outer_folds='Same five full-condition folds as precision experiment',
        new_partial_Rating_column='Not accessed',masked='Not evaluated; full-only ratio candidates must not enter masked runs',
        source_grade_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for part in ['part1','part2'] for p in (ROUND/f'graded/{part}').glob('*.xlsx')})
    (OUT/'plan.json').write_text(json.dumps(plan,indent=2));(OUT/'features_private.json').write_text(json.dumps(rows))
    x=np.array([r['features'] for r in rows]);groups=np.array([r['fir_code'] for r in rows]);old=np.array([r['original_eligible'] for r in rows])
    result=[];search=[];selection=[]
    for fold in folds:
        test=np.flatnonzero(np.isin(groups,fold['heldout_firs']));held=[rows[i] for i in test]
        preds={}
        for arm,restrict in [('train_original_eligible',True),('train_expanded_eligible',False)]:
            train=np.flatnonzero(np.isin(groups,fold['train_firs']) & (old if restrict else True))
            training=[rows[i] for i in train]
            training_registry=registry[registry.pair_id.isin({r['pair_id'] for r in training})] if restrict else registry
            fit_gold=read_grades(set(groups[train]),training_registry).set_index('pair_id',drop=False)
            y=np.array([int(fit_gold.loc[r['pair_id'],'relevant']) for r in training]);options=[]
            for name in CONFIGURATIONS:
                pred=np.full(len(train),np.nan)
                for inner_train,inner_hold in GroupKFold(4).split(x[train],groups=groups[train]):
                    assert not set(groups[train][inner_train])&set(groups[train][inner_hold])
                    estimator=fit_classifier(name,x[train][inner_train],y[inner_train],groups[train][inner_train])
                    pred[inner_hold]=predict_relevance(estimator,x[train][inner_hold])
                measured=metrics(training,pred,fit_gold.reset_index(drop=True),name,'full')
                precision=float(np.mean([r['precision5'] for r in measured]));ndcg=float(np.mean([r['ndcg5'] for r in measured]))
                options.append((precision,ndcg,name));search.append(dict(fold=fold['fold'],arm=arm,model=name,inner_p5=precision,inner_ndcg5=ndcg))
            _,_,name=sorted(options,key=lambda r:(-round(r[0],12),-r[1],r[2]))[0]
            model=fit_classifier(name,x[train],y,groups[train]);preds[arm]=predict_relevance(model,x[test])
            joblib.dump(dict(model=model,training_firs=fold['train_firs'],excluded_firs=fold['heldout_firs'],sources=SOURCES),OUT/f"{arm}_fold{fold['fold']}.joblib")
            selection.append(dict(fold=fold['fold'],arm=arm,model=name,training_rows=len(train)))
        saved=[dict(fir_code=r['fir_code'],doc_id=r['doc_id'],pair_id=r['pair_id'],method=arm,score=float(s)) for arm,values in preds.items() for r,s in zip(held,values)]
        (OUT/f"fold{fold['fold']}_predictions_private.json").write_text(json.dumps(saved))
        gold=read_grades(set(groups[test]),registry)
        for arm,values in preds.items():result+=metrics(held,values,gold,arm,'full')
        legacy=[r for r in held if r['ranks'][2] is not None]
        result+=metrics(legacy,[-r['ranks'][2] for r in legacy],gold,'legacy','full')
        print('Full expanded pool fold',fold['fold'],'complete',flush=True)
    per=pd.DataFrame(result);category=pd.read_csv(ROUND/'queries_input.csv')[['fir_code','offence_type','section_status']]
    per=per.merge(category,on='fir_code');per.to_csv(OUT/'per_fir.csv',index=False)
    per.groupby(['method','offence_type'])[['precision5','ndcg5','recall5']].mean().to_csv(OUT/'per_category.csv')
    pd.DataFrame(search).to_csv(OUT/'inner_search.csv',index=False);(OUT/'selection.json').write_text(json.dumps(selection,indent=2))
    comparisons={};rng=np.random.default_rng(20261118)
    for metric in ['precision5','ndcg5','recall5']:
        p=per.pivot(index='fir_code',columns='method',values=metric)
        for other in ['legacy','train_original_eligible']:
            delta=(p.train_expanded_eligible-p[other]).to_numpy()
            comparisons[f'{metric}_vs_{other}']=dict(delta=float(delta.mean()),ci95=np.quantile(rng.choice(delta,(10000,len(delta)),replace=True).mean(axis=1),[.025,.975]).tolist())
    for p,h in plan['source_grade_sha256'].items():assert hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h
    summary=dict(status=plan['status'],metrics=per.groupby('method')[['precision5','ndcg5','recall5']].mean().to_dict('index'),paired=comparisons)
    (OUT/'results.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
