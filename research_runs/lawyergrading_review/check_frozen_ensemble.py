"""Score previously frozen out-of-fold ensemble predictions with supplied Rating."""
from pathlib import Path
import json,csv,collections,statistics,hashlib
from inspect_workbook import read_sheet
from score_workbook import dcg,ci,write_csv
OUT=Path(__file__).resolve().parent

def main():
    rows=read_sheet('/Users/chandanls/Documents/Lawyergrading.xlsx')
    ratings={r['pair_id']:int(r['Rating']) for r in rows if r['Rating'] in ['0','1','2','3']}
    keys=list(csv.DictReader(open('integrated/evaluation/corpus4210/part1_methods/_reveal_key_DO_NOT_SHARE.csv')))
    byfir=collections.defaultdict(list)
    for k in keys:byfir[k['fir_code']].append(k)
    complete={f for f,g in byfir.items() if all(r['pair_id'] in ratings for r in g)}
    lookup={(r['fir_code'],r['doc_id']):r for r in keys}
    predictions=[];hashes={}
    for p in sorted(Path('research_runs/nested_ensembles').glob('*_predictions_private.json')):
        hashes[str(p)]=hashlib.sha256(p.read_bytes()).hexdigest();predictions.extend(json.loads(p.read_text()))
    folds=json.loads(Path('research_runs/nested_ensembles/folds.json').read_text())
    audit={(f['condition'],f['fold']):f for f in folds}
    result=[]
    for condition in ['full','masked']:
        columns=['rank_A','rank_B','rank_D'] if condition=='full' else ['rank_AH','rank_BH','rank_DH']
        for fir in sorted(complete):
            candidates=[r for r in predictions if r['fir_code']==fir and r['condition']==condition]
            assert len({r['doc_id'] for r in candidates})==len(candidates)
            for r in candidates:
                fold=audit[(condition,r['fold'])]
                assert fir in fold['heldout_firs'] and fir not in fold['train_firs']
                assert any(lookup[(fir,r['doc_id'])][c] for c in columns)
            top=sorted(candidates,key=lambda r:(-r['score'],r['doc_id']))[:5]
            gold=byfir[fir];ideal=dcg(sorted([ratings[r['pair_id']] for r in gold],reverse=True)[:5])
            relevant={r['doc_id'] for r in gold if ratings[r['pair_id']]>=2}
            graded=[ratings[lookup[(fir,r['doc_id'])]['pair_id']] for r in top]
            result.append(dict(fir_code=fir,condition=condition,ndcg5=dcg(graded)/ideal if ideal else 0,
                recall5=len({r['doc_id'] for r in top}&relevant)/len(relevant) if relevant else None))
    baselines=json.loads((OUT/'results.json').read_text())
    legacy=list(csv.DictReader((OUT/'per_fir_scores.csv').open()));summary=[]
    for condition,method in [('full','D'),('masked','DH')]:
        g=[r for r in result if r['condition']==condition]
        base={r['fir_code']:float(r['ndcg5']) for r in legacy if r['assessment']=='supplied_Rating_only' and r['method']==method}
        delta=[r['ndcg5']-base[r['fir_code']] for r in g]
        summary.append(dict(condition=condition,n=len(g),ndcg5=statistics.mean(r['ndcg5'] for r in g),ci95=ci([r['ndcg5'] for r in g]),
            recall5=statistics.mean(r['recall5'] for r in g if r['recall5'] is not None),paired_delta_vs_legacy=statistics.mean(delta),paired_ci95=ci(delta)))
    (OUT/'frozen_ensemble_results.json').write_text(json.dumps({'status':'Secondary assessment of frozen out-of-fold predictions on same ten historical FIRs; not independent FIR test','results':summary,'prediction_hashes':hashes},indent=2))
    write_csv(OUT/'frozen_ensemble_per_fir.csv',result)
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
