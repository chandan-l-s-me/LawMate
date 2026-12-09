"""Select fusion on training FIRs only; evaluate the fixed development validation."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from train_development_ranker import labels_for,evaluate,legacy_scores
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'research_runs/reasoning_experiment'


def scores_for(rows,lookup,weight):
    values=np.zeros(len(rows))
    for fir in sorted({r['fir_code'] for r in rows}):
        ids=[i for i,r in enumerate(rows) if r['fir_code']==fir]
        ordered=sorted(ids,key=lambda i:(-lookup[(fir,rows[i]['doc_id'])],rows[i]['doc_id']))
        crossrank={i:rank for rank,i in enumerate(ordered,1)}
        for i in ids:
            rank=rows[i]['ranks'][2]
            values[i]=(1-weight)*(1/rank if rank else 0)+weight/crossrank[i]
    return values


def main():
    if not (OUT/'complete.json').exists():raise ValueError('Incomplete prediction run')
    if (OUT/'results.json').exists():raise FileExistsError('Preserve completed experiment')
    plan=json.loads((OUT/'plan.json').read_text());split=json.loads((ROOT/'research_runs/ranker_development/split_and_plan.json').read_text())
    rows=json.loads((ROOT/'research_runs/ranker_development/features_private.json').read_text())
    predictions=json.loads((OUT/'predictions_private.json').read_text())
    lookup={(p['fir_code'],p['doc_id']):p['cross_score'] for p in predictions}
    train=set(split['training']);val=set(split['validation']);assert not train&val
    train_gold=labels_for(train);chosen={};selection=[];pending=[]
    for condition in ['full','masked']:
        tr=[r for r in rows if r['condition']==condition and r['fir_code'] in train]
        vr=[r for r in rows if r['condition']==condition and r['fir_code'] in val]
        options=[]
        for weight in plan['weights_to_select_on_training']:
            per=evaluate(tr,scores_for(tr,lookup,weight),train_gold,'fusion',condition,'train')
            value=float(np.mean([r['ndcg5'] for r in per]));options.append((value,weight))
            selection.append(dict(condition=condition,weight=weight,training_ndcg5=value))
        _,weight=sorted(options,key=lambda x:(-x[0],x[1]))[0]
        chosen[condition]=weight
        pending.append((condition,vr,scores_for(vr,lookup,weight)))
    (OUT/'selected_weights.json').write_text(json.dumps({'weights':chosen,'training_selection':selection,'training_query_hashes':sorted({r['query_hash'] for r in rows if r['fir_code'] in train})},indent=2))
    persisted=[dict(fir_code=r['fir_code'],doc_id=r['doc_id'],condition=c,score=float(s)) for c,rs,ss in pending for r,s in zip(rs,ss)]
    (OUT/'validation_predictions_private.json').write_text(json.dumps(persisted))
    val_gold=labels_for(val);results=[]
    for condition,rs,ss in pending:
        results+=evaluate(rs,ss,val_gold,'selected_cross_encoder_fusion',condition,'validation')
        results+=evaluate(rs,scores_for(rs,lookup,1),val_gold,'cross_encoder_only',condition,'validation')
        results+=legacy_scores(rs,val_gold,condition,'validation')
    per=pd.DataFrame(results)
    categories=pd.read_csv(ROOT/'integrated/evaluation/corpus4210/queries_input.csv')[['fir_code','offence_type','section_status']]
    per=per.merge(categories,on='fir_code');per.to_csv(OUT/'validation_per_fir.csv',index=False)
    per.groupby(['condition','method','offence_type'])[['ndcg5','recall5']].mean().to_csv(OUT/'validation_per_category.csv')
    summary=[];rng=np.random.default_rng(20261116)
    for condition,g in per.groupby('condition'):
        pivot=g.pivot(index='fir_code',columns='method',values='ndcg5')
        delta=(pivot.selected_cross_encoder_fusion-pivot.legacy).to_numpy()
        summary.append(dict(condition=condition,weight=chosen[condition],validation_firs=len(pivot),
            ndcg5=pivot.mean().to_dict(),recall5=g.groupby('method').recall5.mean().to_dict(),
            paired_delta=float(delta.mean()),paired_ci95=np.quantile(rng.choice(delta,(10000,len(delta)),replace=True).mean(axis=1),[.025,.975]).tolist()))
    result=dict(status='Exploratory development; no independent >=0.800 claim',validation=summary,
                training_selection=selection,query_truncation_pairs=sum(p['query_truncated'] for p in predictions),
                pairs=len(predictions),model=plan['model'])
    (OUT/'results.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
if __name__=='__main__':main()
