"""Score persisted predictions against the unchanged corpus4210 Part 1 workbooks."""
import json,hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from score_hybrid_blind import dcg,validate_grades,summarize
ROOT=Path(__file__).resolve().parents[2]
ROUND=ROOT/'integrated/evaluation/corpus4210'
OUT=ROOT/'research_runs/corpus4210_current'

def main():
    key=pd.read_csv(ROUND/'part1_methods/_reveal_key_DO_NOT_SHARE.csv')
    hashes={}
    for i in (1,2):
        p=ROUND/f'graded/part1/Lawyer{i}.xlsx'
        hashes[str(p.relative_to(ROOT))]=hashlib.sha256(p.read_bytes()).hexdigest()
        g=pd.read_excel(p,sheet_name='Part A - judgments')
        if g.pair_id.duplicated().any() or set(g.pair_id)!=set(key.pair_id):
            raise ValueError('Workbook pairs do not match the evaluation key')
        key[f'lawyer_{i}']=key.pair_id.map(g.set_index('pair_id').GRADE)
    key=validate_grades(key)
    categories=pd.read_csv(ROUND/'queries_input.csv')[['fir_code','offence_type','section_status']]
    rows=[]
    # Include all 30 FIRs for every method, even when a method returns nothing.
    for fir,g in key.groupby('fir_code'):
        ideal=dcg(sorted(g.grade,reverse=True)[:5]); relevant=set(g.loc[g.relevant,'doc_id'])
        for method in ['A','B','D','AH','BH','DH']:
            top=g[g['rank_'+method].notna()].sort_values('rank_'+method).head(5)
            rows.append(dict(fir_code=fir,condition='masked' if method.endswith('H') else 'full',method=method,
                ndcg5=dcg(top.grade)/ideal if ideal else 0,
                recall5=len(set(top.doc_id)&relevant)/len(relevant) if relevant else np.nan,
                returned=len(top)))
    per=pd.DataFrame(rows).merge(categories,on='fir_code',validate='many_to_one')
    per.to_csv(OUT/'original_per_fir.csv',index=False)
    per.groupby(['condition','method','offence_type'])[['ndcg5','recall5','returned']].mean().to_csv(OUT/'original_per_category.csv')
    rankings=pd.read_csv(OUT/'rankings_private.csv')
    pools=json.loads((OUT/'candidates_private.json').read_text())
    diagnostic=[];measured=[]
    for p in pools:
        g=key[key.fir_code==p['fir_code']]; relevant=set(g.loc[g.relevant,'doc_id']);known=set(g.doc_id)
        r=rankings[(rankings.fir_code==p['fir_code'])&(rankings.condition==p['condition'])&(rankings.method==p['method'])]
        top=r[r['rank']<=5].sort_values('rank');ungraded=set(top.doc_id)-known
        record={k:p[k] for k in ['fir_code','condition','method']}
        diagnostic.append(dict(record,candidate_count=len(p['doc_ids']),
            known_relevant_candidate_recall=len(set(p['doc_ids'])&relevant)/len(relevant) if relevant else np.nan,
            known_relevant_recall5=len(set(top.doc_id)&relevant)/len(relevant) if relevant else np.nan,
            known_relevant_recall30=len(set(r[r['rank']<=30].doc_id)&relevant)/len(relevant) if relevant else np.nan,
            known_relevant_recall50=len(set(r.doc_id)&relevant)/len(relevant) if relevant else np.nan,
            ungraded_top5=len(ungraded)))
        ideal=dcg(sorted(g.grade,reverse=True)[:5])
        measured.append(dict(record,ndcg5=None if ungraded else dcg(top.doc_id.map(g.set_index('doc_id').grade))/ideal if ideal else 0))
    diag=pd.DataFrame(diagnostic).merge(categories,on='fir_code',validate='many_to_one')
    diag.to_csv(OUT/'candidate_recall_per_fir.csv',index=False)
    numeric=['candidate_count','known_relevant_candidate_recall','known_relevant_recall5','known_relevant_recall30','known_relevant_recall50','ungraded_top5']
    diag.groupby(['condition','method','offence_type'])[numeric].mean().to_csv(OUT/'candidate_recall_per_category.csv')
    rng=np.random.default_rng(20261116);uncertainty=[]
    for condition,g in diag.groupby('condition'):
        pivot=g.pivot(index='fir_code',columns='method',values='known_relevant_candidate_recall')
        delta=(pivot.hybrid_v2-pivot.legacy).to_numpy()
        ci=np.quantile(rng.choice(delta,(10000,len(delta)),replace=True).mean(axis=1),[.025,.975])
        uncertainty.append(dict(condition=condition,delta=float(delta.mean()),ci95=ci.tolist()))
    new_scores=[]
    for (condition,method),g in pd.DataFrame(measured).groupby(['condition','method']):
        new_scores.append(dict(condition=condition,method=method,ndcg5=None if g.ndcg5.isna().any() else float(g.ndcg5.mean())))
    summary=dict(selected_evaluation='corpus4210',status='Original blind evaluation reproduction; new rankings are exploratory, not independent',
        original_grade_hashes=hashes,original_scores=summarize(per),new_ndcg5=new_scores,
        candidate_recall_improvement=uncertainty,
        diagnostics=diag.groupby(['condition','method'])[numeric].mean().reset_index().to_dict('records'))
    (OUT/'results.json').write_text(json.dumps(summary,indent=2))
    for path,digest in hashes.items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
