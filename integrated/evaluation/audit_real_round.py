"""Reproduce user-selected real_two_way results; label use is scoring only."""
import os
os.environ.setdefault('OMP_NUM_THREADS','1')
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('TOKENIZERS_PARALLELISM','false')
import sys,json,hashlib
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'integrated/backend'))
from pipeline import IntegratedPipeline
from score_hybrid_blind import score,summarize,dcg,validate_grades

ROUND=ROOT/'integrated/evaluation/real_two_way'
OUT=Path(os.environ.get('LAWMATE_AUDIT_OUTPUT', ROOT/'research_runs/real_two_way_audit'))

def main():
    OUT.mkdir(exist_ok=False);os.chmod(OUT,0o700)
    # Ranking phase reads narratives only, without labels or declared sections.
    queries=pd.read_csv(ROUND/'queries_input.csv').fillna('')
    codes=pd.read_csv(ROUND/'queries.csv')[['fir_id','fir_code']]
    queries=queries.merge(codes,on='fir_id',validate='one_to_one')
    eng=IntegratedPipeline();rankings=[];pools=[];packet={};overlap=[]
    encode=eng.embed;cache={}
    def embed(texts,prefix):
        key=(tuple(texts),prefix)
        if key not in cache:cache[key]=encode(texts,prefix)
        return cache[key]
    eng.embed=embed
    for q in queries.to_dict('records'):
        # Only inferred neighbour sections. Never pass a full statutory field.
        neighbours=eng.similar_firs(q['kannada_text'],5)
        weights=eng.weight_sections(neighbours)
        overlap.append(dict(fir_code=q['fir_code'],self_neighbor=any(f['fir_id']==q['fir_id'] for f in neighbours)))
        for mode in ['legacy','hybrid_v2']:
            cases=eng.similar_cases(weights,q['kannada_text'],50,.5,mode,{})
            pools.append(dict(fir_code=q['fir_code'],method=mode,doc_ids=eng.last_candidate_ids.copy()))
            for c in cases:
                rankings.append(dict(fir_code=q['fir_code'],doc_id=c['doc_id'],rank=c['rank'],method=mode,condition='withheld'))
                if c['rank']<=5:packet[(q['fir_code'],c['doc_id'])]=dict(fir_code=q['fir_code'],doc_id=c['doc_id'],fir_facts=q['kannada_text'],judgment_text=eng.case_text[c['doc_id']],lawyer_1='',lawyer_2='')
        print(q['fir_code'],'complete',flush=True)
    rankings=pd.DataFrame(rankings)
    rankings.to_csv(OUT/'rankings_private.csv',index=False)
    (OUT/'candidates_private.json').write_text(json.dumps(pools))
    pd.DataFrame(packet.values()).sample(frac=1,random_state=20261116).to_csv(OUT/'blind_grading.csv',index=False)
    # Scoring phase starts only after rankings have been persisted.
    source=ROUND/'results/per_pair_grades.csv'
    raw=pd.read_csv(source)
    grades=raw.rename(columns={'grade_Akhilesh':'lawyer_1','grade_Chinnappa':'lawyer_2'})[['fir_code','doc_id','lawyer_1','lawyer_2']]
    grades=validate_grades(grades)
    original=[]
    for method in ['B','E']:
        g=raw[raw['rank_'+method].notna()]
        original.extend(dict(fir_code=r.fir_code,doc_id=r.doc_id,rank=getattr(r,'rank_'+method),method=method,condition='historical_withheld') for r in g.itertuples())
    per=score(pd.DataFrame(original),grades)
    categories=pd.read_csv(ROUND/'queries.csv')[['fir_code','offence_type_by_stated_sections']]
    per=per.merge(categories,on='fir_code',validate='many_to_one')
    per.to_csv(OUT/'historical_per_fir.csv',index=False)
    per.groupby(['method','offence_type_by_stated_sections'])[['ndcg5','recall5']].mean().to_csv(OUT/'historical_per_category.csv')
    ndcg3={}
    for method in ['B','E']:
        values=[]
        for fir,g in raw.groupby('fir_code'):
            ideal=dcg(sorted((g.grade_Akhilesh+g.grade_Chinnappa)/2,reverse=True)[:3])
            top=g[g['rank_'+method].notna()].sort_values('rank_'+method).head(3)
            values.append(dcg((top.grade_Akhilesh+top.grade_Chinnappa)/2)/ideal if ideal else 0)
        ndcg3[method]=float(np.mean(values))
    diagnostics=[]
    for p in pools:
        g=grades[grades.fir_code==p['fir_code']];relevant=set(g.loc[g.relevant,'doc_id']);known=set(g.doc_id)
        ranked=rankings[(rankings.fir_code==p['fir_code'])&(rankings.method==p['method'])]
        top=set(ranked[ranked['rank']<=5].doc_id)
        diagnostics.append(dict(fir_code=p['fir_code'],method=p['method'],candidate_count=len(p['doc_ids']),
            known_relevant_candidate_recall=len(set(p['doc_ids'])&relevant)/len(relevant) if relevant else np.nan,
            known_relevant_recall5=len(top&relevant)/len(relevant) if relevant else np.nan,
            known_relevant_recall30=len(set(ranked[ranked['rank']<=30].doc_id)&relevant)/len(relevant) if relevant else np.nan,
            known_relevant_recall50=len(set(ranked.doc_id)&relevant)/len(relevant) if relevant else np.nan,
            ungraded_top5=len(top-known)))
    diag=pd.DataFrame(diagnostics).merge(categories,on='fir_code',validate='many_to_one')
    diag.to_csv(OUT/'candidate_recall_per_fir.csv',index=False)
    numeric=['candidate_count','known_relevant_candidate_recall','known_relevant_recall5','known_relevant_recall30','known_relevant_recall50','ungraded_top5']
    diag.groupby(['method','offence_type_by_stated_sections'])[numeric].mean().to_csv(OUT/'candidate_recall_per_category.csv')
    paired=per.pivot(index='fir_code',columns='method',values='ndcg5');delta=(paired.E-paired.B).to_numpy()
    rng=np.random.default_rng(20261116)
    boot=rng.choice(delta,(10000,len(delta)),replace=True).mean(axis=1)
    summary=dict(status='historical reproduction and exploratory retrieval; not new independent evaluation',
        grade_source=str(source.relative_to(ROOT)),grade_source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        original_workbooks_present=False,original_ndcg3=ndcg3,supplementary_ndcg5=summarize(per),
        ndcg5_paired_delta=float(delta.mean()),ndcg5_paired_ci95=np.quantile(boot,[.025,.975]).tolist(),
        retrieval_diagnostics=diag.groupby('method')[numeric].mean().reset_index().to_dict('records'),
        self_neighbors=sum(o['self_neighbor'] for o in overlap),
        new_ndcg5=None,reason='New top-five pairs lack grades; pooled recall is not corpus-wide recall')
    (OUT/'results.json').write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':main()
