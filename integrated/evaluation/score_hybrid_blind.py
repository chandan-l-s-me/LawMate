"""Fixed exponential-gain nDCG and pooled recall; never imputes unjudged grades.

Recall relevance is any lawyer >=2, retaining the corpus4210 protocol.
Candidate recall is recall of known relevant pooled judgments, not corpus recall.
"""
import argparse
import json
from pathlib import Path
import numpy as np
import pandas as pd


def dcg(grades):
    return sum((2.0**float(g)-1)/np.log2(i+2) for i,g in enumerate(grades))


def validate_grades(grades):
    keys=['fir_code','doc_id']
    if grades.duplicated(keys).any(): raise ValueError('Duplicate graded pair')
    for c in ('lawyer_1','lawyer_2'):
        values=pd.to_numeric(grades[c],errors='coerce')
        if not values.isin([0,1,2,3]).all():
            raise ValueError('Missing or invalid original lawyer grade')
        grades[c]=values
    return grades.assign(grade=(grades.lawyer_1+grades.lawyer_2)/2,
                         relevant=(grades.lawyer_1>=2)|(grades.lawyer_2>=2))


def score(rankings, grades, candidates=None):
    grades=validate_grades(grades.copy())
    keys=['fir_code','doc_id']
    if rankings.duplicated(['fir_code','condition','method','doc_id']).any():
        raise ValueError('Duplicate ranked judgment')
    if rankings.duplicated(['fir_code','condition','method','rank']).any():
        raise ValueError('Duplicate rank')
    if not ((rankings['rank']>=1)&(rankings['rank']%1==0)).all():
        raise ValueError('Ranks must be positive integers')
    top=rankings[rankings['rank']<=5]
    joined=top.merge(grades,on=keys,how='left',validate='many_to_one')
    if joined.grade.isna().any(): raise ValueError('Ungraded retrieved pairs; nDCG withheld')
    result=[]
    for (fir,condition,method), group in joined.groupby(['fir_code','condition','method']):
        pool=grades[grades.fir_code==fir]
        relevant=set(pool.loc[pool.relevant,'doc_id'])
        ranked=group.sort_values('rank')
        ideal=dcg(sorted(pool.grade,reverse=True)[:5])
        # Missing ranks contribute zero, rather than compressing rank positions.
        gains=dict(zip(ranked['rank'],ranked.grade))
        result.append(dict(fir_code=fir,condition=condition,method=method,
            ndcg5=dcg([gains.get(i,0) for i in range(1,6)])/ideal if ideal else 0.,
            recall5=len(set(ranked.doc_id)&relevant)/len(relevant) if relevant else np.nan,
            returned=len(ranked)))
    return pd.DataFrame(result)


def summarize(per):
    rng=np.random.default_rng(20261116); rows=[]
    for key,g in per.groupby(['condition','method']):
        values=g.ndcg5.to_numpy(); boot=rng.choice(values,(10000,len(values)),replace=True).mean(axis=1)
        rows.append(dict(condition=key[0],method=key[1],n=len(g),ndcg5=float(values.mean()),
            ndcg5_ci95=np.quantile(boot,[.025,.975]).tolist(),recall5=float(g.recall5.mean())))
    return rows


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--rankings',type=Path,required=True)
    ap.add_argument('--grades',type=Path,required=True);args=ap.parse_args()
    per=score(pd.read_csv(args.rankings),pd.read_csv(args.grades))
    per.to_csv(args.rankings.parent/'per_fir_results.csv',index=False)
    (args.rankings.parent/'results.json').write_text(json.dumps(summarize(per),indent=2))
if __name__=='__main__':main()
