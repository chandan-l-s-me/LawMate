"""Independent arithmetic audit from original workbooks and saved predictions."""
from pathlib import Path
import json,hashlib,csv,math,statistics
import pandas as pd
ROOT=Path(__file__).resolve().parents[2]
R=ROOT/'integrated/evaluation/corpus4210'
OUT=Path(__file__).resolve().parent


def main():
    key=pd.read_csv(R/'part1_methods/_reveal_key_DO_NOT_SHARE.csv')
    grades={}
    for lawyer in [1,2]:
        d=pd.read_excel(R/f'graded/part1/Lawyer{lawyer}.xlsx',sheet_name='Part A - judgments')
        grades[lawyer]=dict(zip(d.pair_id,d.GRADE))
    key=key.set_index('pair_id')
    predictions=[]
    for path in sorted(OUT.glob('full_fold*_predictions_private.json')):
        predictions.extend(json.loads(path.read_text()))
    slots=[];scores=[];lists={}
    for method in ['duplicate_2x','duplicate_5x','duplicate_10x']:
        selected=[r for r in predictions if r['method']==method]
        for fir in sorted({r['fir_code'] for r in selected}):
            pool=[r for r in selected if r['fir_code']==fir]
            assert len({r['pair_id'] for r in pool})==len(pool)
            top=sorted(pool,key=lambda r:(-r['score'],r['doc_id']))[:5]
            assert len(top)==5
            lists[(method,fir)]=[r['doc_id'] for r in top]
            for rank,r in enumerate(top,1):
                pid=r['pair_id'];assert key.loc[pid,'doc_id']==r['doc_id']
                g1,g2=int(grades[1][pid]),int(grades[2][pid])
                slots.append(dict(method=method,fir_code=fir,rank=rank,pair_id=pid,doc_id=r['doc_id'],
                    lawyer_1=g1,lawyer_2=g2,relevant=int(g1>=2 or g2>=2)))
            def dcg(vals):return sum((2**g-1)/math.log2(i+2) for i,g in enumerate(vals))
            allids=key[key.fir_code==fir].index
            ideal=dcg(sorted([(grades[1][pid]+grades[2][pid])/2 for pid in allids],reverse=True)[:5])
            scores.append(dict(method=method,fir_code=fir,ndcg5=dcg([(grades[1][r['pair_id']]+grades[2][r['pair_id']])/2 for r in top])/ideal if ideal else 0))
    summary=[]
    for method in ['duplicate_2x','duplicate_5x','duplicate_10x']:
        s=[r for r in slots if r['method']==method]
        summary.append(dict(method=method,slots=len(s),relevant=sum(r['relevant'] for r in s),
            precision=sum(r['relevant'] for r in s)/len(s),
            ndcg5=statistics.mean(r['ndcg5'] for r in scores if r['method']==method),
            ordered_lists_identical_to_2x=sum(lists[(method,f)]==lists[('duplicate_2x',f)] for f in sorted({r['fir_code'] for r in s}))))
    pd.DataFrame(slots).to_csv(OUT/'independent_arithmetic_slot_audit_private.csv',index=False)
    (OUT/'independent_arithmetic_audit.json').write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
