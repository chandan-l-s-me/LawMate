"""Frozen-search exploratory GRADE-only boosting, bagging and fusion."""
from pathlib import Path
import sys,json,hashlib,warnings,argparse
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'integrated/backend'))
import numpy as np
import pandas as pd
import joblib
from sklearn.model_selection import GroupKFold
from boosting_ranker import CONFIGS,VIEWS,feature_views,percentile,BoostRanker,bootstrap_firs,EnsembleBundle
from single_workbook_evaluation import WORKBOOK,load_source,score_rankings,original_rankings,summaries
from train_single_workbook import rankings_for
warnings.filterwarnings('ignore',message='X does not have valid feature names')
OUT=ROOT/'research_runs/single_workbook_boosting'
POLICIES=('best_ndcg','best_precision','boost_only','bagged_boost_8','family_fusion','top3_equal')

def main():
    global OUT
    parser = argparse.ArgumentParser()
    parser.add_argument('--deep-retrieval', action='store_true')
    args = parser.parse_args()
    configs = CONFIGS
    views = VIEWS
    if args.deep_retrieval:
        OUT = ROOT/'research_runs/single_workbook_deep_retrieval'
        views = ('cross', 'deep', 'deep_local')
        configs = [*CONFIGS, *(dict(family='kernel', alpha=a) for a in (.5, 2, 8))]
    OUT.mkdir(exist_ok=False);OUT.chmod(0o700)
    digest=hashlib.sha256(WORKBOOK.read_bytes()).hexdigest()
    reader=pd.read_excel;observed=set()
    def guarded(io,*args,**kwargs):
        if Path(io).resolve()!=WORKBOOK.resolve():raise ValueError('Unauthorized grade source')
        observed.add(str(Path(io).resolve()))
        return reader(io,*args,**kwargs)
    pd.read_excel=guarded
    raw=json.loads((ROOT/'research_runs/ranker_development/features_private.json').read_text())
    ce={(r['fir_code'],r['doc_id']):r['cross_score'] for r in json.loads((ROOT/'research_runs/reasoning_experiment/predictions_private.json').read_text())}
    retrieval_signals = None
    if args.deep_retrieval:
        ranked = pd.read_csv(ROOT/'research_runs/conference_live_retrieval/rankings_private.csv')
        retrieval_signals = {
            (r.condition, r.fir_code, r.doc_id, r.method): (r.rank, r.score)
            for r in ranked.itertuples() if r.method in ('legacy', 'hybrid_v2')
        }
    plan=dict(source=str(WORKBOOK),grade_column='GRADE',source_sha256=digest,configs=configs,views=views,
        policies=POLICIES,outer_folds=5,inner_folds=4,seed=20261118,
        candidate_pool='Original strict condition-specific union; 359 full / 326 masked',
        features='base20; cross22; local32 adds within-query standardized and percentile scores for semantic, statute coverage, citation count, cross score',
        deep_retrieval=args.deep_retrieval,
        metrics='GRADE>=2; exponential DCG; original 455-pair IDCG; @5 primary, @3 supplementary',
        bagging='8 whole-FIR bootstrap members, using the inner-selected boosting configuration',
        fusion='One inner-selected model from each of LGB/XGB/pairwise. Weights on quarter-step simplex selected by inner OOF nDCG@5',
        status='Retrospective development, repeatedly studied queries; NOT an independent blind test')
    (OUT/'plan.json').write_text(json.dumps(plan,indent=2))
    all_per=[];all_choices=[];selection=[]
    for condition in ('full','masked'):
        rows=sorted([dict(r,cross_score=ce[(r['fir_code'],r['doc_id'])]) for r in raw if r['condition']==condition],
                    key=lambda r:(r['fir_code'],r['doc_id']))
        groups=np.array([r['fir_code'] for r in rows]);mat=feature_views(rows, retrieval_signals)
        for fold,(train,hold) in enumerate(GroupKFold(5).split(mat['base'],groups=groups),1):
            trainrows=[rows[i] for i in train];heldrows=[rows[i] for i in hold]
            gold,_=load_source('GRADE',firs=set(groups[train]))
            label=gold.set_index('pair_id').grade
            y=np.array([label.loc[r['pair_id']] for r in trainrows])
            choices=[];oof={}
            for view in views:
                for config in configs:
                    cid=view+'_'+json.dumps(config,sort_keys=True,separators=(',',':'))
                    pred=np.full(len(train),np.nan)
                    for fit,valid in GroupKFold(4).split(mat[view][train],groups=groups[train]):
                        model=BoostRanker(config).fit(mat[view][train][fit],y[fit],
                                                     groups[train][fit],groups[train][valid])
                        pred[valid]=model.predict(mat[view][train][valid])
                    ranks,runs=rankings_for(trainrows,pred,condition,'inner')
                    scores=score_rankings(ranks,gold,runs)
                    means=scores.groupby('k')[['precision','ndcg']].mean()
                    choice=dict(id=cid,view=view,config=config,n5=float(means.loc[5,'ndcg']),
                                p5=float(means.loc[5,'precision']),n3=float(means.loc[3,'ndcg']),
                                p3=float(means.loc[3,'precision']))
                    choices.append(choice);oof[cid]=percentile(pred,groups[train])
                    all_choices.append(dict(condition=condition,fold=fold,**choice))
            by_ndcg=lambda c:(-round(c['n5'],12),-c['p5'],c['id'])
            best=sorted(choices,key=by_ndcg)[0]
            best_p=sorted(choices,key=lambda c:(-round(c['p5'],12),-c['n5'],c['id']))[0]
            boost=sorted([c for c in choices if c['config']['family'] in ('lgb','xgb')],key=by_ndcg)[0]
            families=[sorted([c for c in choices if c['config']['family']==f],key=by_ndcg)[0]
                      for f in ('lgb','xgb','pairwise')]
            train_fusion=np.column_stack([oof[c['id']] for c in families]);weights=[]
            for a in range(5):
                for b in range(5-a):
                    w=np.array([a,b,4-a-b])/4
                    ranks,runs=rankings_for(trainrows,train_fusion@w,condition,'inner')
                    score=score_rankings(ranks,gold,runs)
                    z=score[score.k==5]
                    weights.append(dict(w=w.tolist(),n5=float(z.ndcg.mean()),p5=float(z.precision.mean())))
            fusion=sorted(weights,key=lambda w:(-round(w['n5'],12),-w['p5'],w['w']))[0]
            selected={'best_ndcg':([best],[1],False),'best_precision':([best_p],[1],False),
                'boost_only':([boost],[1],False),'family_fusion':(families,fusion['w'],True),
                'top3_equal':(sorted(choices,key=by_ndcg)[:3],[1/3]*3,True)}
            fitted={};pending=[]
            def get_model(choice):
                if choice['id'] not in fitted:
                    fitted[choice['id']]=BoostRanker(choice['config']).fit(mat[choice['view']][train],y,groups[train],groups[hold])
                return fitted[choice['id']]
            for policy in POLICIES:
                provenance={}
                if policy=='bagged_boost_8':
                    members=[];manifests=[]
                    assert not set(groups[train])&set(groups[hold])
                    for member in range(8):
                        ids,copies=bootstrap_firs(groups[train],20261118+member)
                        # Check original identities before replacing bootstrap copy IDs.
                        assert not set(groups[train][ids])&set(groups[hold])
                        model=BoostRanker(boost['config'],20261118+member).fit(
                            mat[boost['view']][train][ids],y[ids],copies,[])
                        members.append((boost['view'],model))
                        manifests.append(dict(seed=20261118+member,original_firs=sorted(set(groups[train][ids])),
                                              training_indices=ids.tolist()))
                    bundle=EnsembleBundle(members,[1/8]*8,True)
                    provenance=dict(base=boost,bootstrap=manifests)
                else:
                    picked,w,rank_fusion=selected[policy]
                    bundle=EnsembleBundle([(c['view'],get_model(c)) for c in picked],w,rank_fusion)
                    provenance=dict(choices=picked,weights=w,rank_fusion=rank_fusion)
                scores=bundle.predict({v:x[hold] for v,x in mat.items()},groups[hold])
                ranks,runs=rankings_for(heldrows,scores,condition,policy)
                stem=f'{condition}_fold{fold}_{policy}'
                ranks.to_csv(OUT/(stem+'_predictions_private.csv'),index=False)
                joblib.dump(dict(model=bundle,condition=condition,grade_column='GRADE',source_sha256=digest,
                    training_query_hashes=sorted({r['query_hash'] for r in trainrows}),policy=policy),OUT/(stem+'.joblib'))
                selection.append(dict(condition=condition,fold=fold,policy=policy,train_firs=sorted(set(groups[train])),
                    heldout_firs=sorted(set(groups[hold])),**provenance))
                pending.append((ranks,runs))
            # All policy predictions have been saved before accessing held-out scores.
            heldgold,_=load_source('GRADE',firs=set(groups[hold]))
            for ranks,runs in pending:all_per.append(score_rankings(ranks,heldgold,runs))
            base,runs=original_rankings(heldgold)
            all_per.append(score_rankings(base[base.condition==condition],heldgold,[r for r in runs if r['condition']==condition]))
            (OUT/'inner_search.json').write_text(json.dumps(all_choices,indent=2))
            (OUT/'selection.json').write_text(json.dumps(selection,indent=2))
            print(condition,'fold',fold,'completed; inner winner',best['config'],best['view'],flush=True)
    per=pd.concat(all_per,ignore_index=True)
    if per.duplicated(['fir_code','condition','method','k']).any():raise ValueError('Repeated held-out FIR')
    meta=pd.read_csv(ROOT/'integrated/evaluation/corpus4210/queries_input.csv')[['fir_code','offence_type','section_status']]
    per=per.merge(meta,on='fir_code')
    per.to_csv(OUT/'per_fir.csv',index=False)
    per.groupby(['condition','method','k','offence_type'])[['precision','ndcg','recall']].mean().to_csv(OUT/'per_category.csv')
    result=dict(plan=plan,observed_grading_sources=sorted(observed),metrics=summaries(per))
    assert hashlib.sha256(WORKBOOK.read_bytes()).hexdigest()==digest
    (OUT/'results.json').write_text(json.dumps(result,indent=2))
    print(per.groupby(['condition','method','k'])[['precision','ndcg','recall']].mean().to_string(),flush=True)
if __name__=='__main__':main()
