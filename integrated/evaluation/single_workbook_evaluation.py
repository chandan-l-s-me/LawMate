"""Single-source grading policy: never read or merge another grading workbook."""
from pathlib import Path
import argparse,json,hashlib
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
KEY=ROOT/'integrated/evaluation/corpus4210/part1_methods/_reveal_key_DO_NOT_SHARE.csv'
WORKBOOK=ROOT/'integrated/evaluation/grades/Lawyergrading.xlsx'
METHODS=('A','B','D','AH','BH','DH')
CUTOFFS=(3,5)


def load_source(column,source=WORKBOOK,key_path=KEY,*,firs=None):
    sheet=pd.read_excel(source,sheet_name='Part A - judgments')
    if column not in sheet:raise ValueError('Requested grade column is absent')
    if sheet.pair_id.duplicated().any():raise ValueError('Duplicate pair ID in workbook')
    key=pd.read_csv(key_path)
    if key.pair_id.duplicated().any():raise ValueError('Duplicate pair ID in key')
    if set(sheet.pair_id)!=set(key.pair_id):raise ValueError('Workbook/key pair sets differ')
    if firs is not None:
        key=key[key.fir_code.isin(set(firs))].copy()
        sheet=sheet[sheet.pair_id.isin(key.pair_id)].copy()
    aligned=key.merge(sheet[['pair_id','fir','judgment',column]],on='pair_id',validate='one_to_one')
    if not aligned.fir.eq(aligned.fir_code).all() or not aligned.judgment.eq(aligned.judgment_code).all():
        raise ValueError('FIR/judgment identifiers do not match')
    values=pd.to_numeric(aligned[column],errors='coerce')
    present=aligned[column].notna() & aligned[column].astype(str).str.strip().ne('')
    if not values[present].isin([0,1,2,3]).all():raise ValueError('Invalid nonblank grade')
    aligned['grade']=values
    coverage=aligned.groupby('fir_code').grade.agg(['count','size']).reset_index()
    complete=set(coverage.loc[coverage['count']==coverage['size'],'fir_code'])
    gold=aligned[aligned.fir_code.isin(complete)].copy()
    gold['relevant']=gold.grade>=2
    return gold,coverage


def dcg(grades):
    return float(sum((2**float(g)-1)/np.log2(i+2) for i,g in enumerate(grades)))


def score_rankings(rankings,gold,expected_runs):
    """Explicit run manifest retains zero-return FIRs and fixed cutoff denominators."""
    if rankings.duplicated(['fir_code','condition','method','doc_id']).any():raise ValueError('Duplicate document')
    if rankings.duplicated(['fir_code','condition','method','rank']).any():raise ValueError('Duplicate rank')
    if not ((rankings['rank']>=1)&(rankings['rank']%1==0)).all():raise ValueError('Invalid rank')
    results=[]
    for run in expected_runs:
        fir,condition,method=run['fir_code'],run['condition'],run['method']
        pool=gold[gold.fir_code==fir]
        if pool.empty or pool.grade.isna().any():raise ValueError('Incomplete FIR pool')
        ranked=rankings[(rankings.fir_code==fir)&(rankings.condition==condition)&(rankings.method==method)]
        graded=ranked.merge(pool[['doc_id','grade','relevant']],on='doc_id',how='left',validate='one_to_one')
        if graded.grade.isna().any():raise ValueError('An ungraded returned judgment cannot be scored as zero')
        relevant=set(pool.loc[pool.relevant,'doc_id'])
        for k in CUTOFFS:
            top=graded[graded['rank']<=k].sort_values('rank')
            grades_by_rank=dict(zip(top['rank'],top.grade))
            gain=dcg([grades_by_rank.get(i,0) for i in range(1,k+1)])
            ideal=dcg(sorted(pool.grade,reverse=True)[:k])
            results.append(dict(**run,k=k,precision=len(set(top.doc_id)&relevant)/k,
                dcg=gain,ndcg=gain/ideal if ideal else 0.,
                recall=len(set(top.doc_id)&relevant)/len(relevant) if relevant else np.nan,returned=len(top)))
    return pd.DataFrame(results)


def original_rankings(gold):
    rows=[];runs=[]
    for fir,group in gold.groupby('fir_code'):
        for method in METHODS:
            condition='masked' if method.endswith('H') else 'full'
            run=dict(fir_code=fir,condition=condition,method=method);runs.append(run)
            for r in group[group['rank_'+method].notna()].to_dict('records'):
                rows.append(dict(**run,doc_id=r['doc_id'],rank=int(r['rank_'+method])))
    return pd.DataFrame(rows),runs


def summaries(per):
    out=[];rng=np.random.default_rng(20261118)
    for (condition,method,k),group in per.groupby(['condition','method','k']):
        row=dict(condition=condition,method=method,k=int(k),firs=len(group))
        for metric in ['precision','dcg','ndcg','recall']:
            values=group[metric].dropna().to_numpy()
            row[metric]=float(values.mean()) if len(values) else None
            if len(values):
                means=rng.choice(values,(10000,len(values)),replace=True).mean(axis=1)
                row[metric+'_ci95']=np.quantile(means,[.025,.975]).tolist()
        out.append(row)
    return out


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--grade-column',choices=['Rating','GRADE'],required=True)
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args();args.output.mkdir(exist_ok=False,parents=True);args.output.chmod(0o700)
    digest=hashlib.sha256(WORKBOOK.read_bytes()).hexdigest()
    gold,coverage=load_source(args.grade_column)
    rankings,runs=original_rankings(gold);per=score_rankings(rankings,gold,runs)
    per.to_csv(args.output/'per_fir.csv',index=False);coverage.to_csv(args.output/'coverage.csv',index=False)
    summary=dict(source=str(WORKBOOK),source_sha256=digest,column=args.grade_column,
        complete_firs=sorted(gold.fir_code.unique()),graded_pairs=len(gold),
        cutoffs={'historical_primary':5,'supplementary':3},
        grade_policy='One explicitly chosen column only; no filling missing scores; no other grading source',
        relevance='Chosen score >=2',gain='2**score-1',discount='log2(rank+1)',
        ideal='All graded judgments in the same original union for each complete FIR',
        status='Single-assessor historical evaluation; not fresh independent test',
        metrics=summaries(per))
    (args.output/'results.json').write_text(json.dumps(summary,indent=2))
    assert hashlib.sha256(WORKBOOK.read_bytes()).hexdigest()==digest
    print(per.groupby(['condition','method','k'])[['precision','dcg','ndcg','recall']].mean().to_string())
if __name__=='__main__':main()
