"""Read-only audit of supplied workbook; score columns separately, never fill blanks."""
from pathlib import Path
import csv,json,math,random,statistics,collections,hashlib
from inspect_workbook import read_sheet
OUT=Path(__file__).resolve().parent
SOURCE=Path('/Users/chandanls/Documents/Lawyergrading.xlsx')
KEY=Path('integrated/evaluation/corpus4210/part1_methods/_reveal_key_DO_NOT_SHARE.csv')

def dcg(values):return sum((2**v-1)/math.log2(i+2) for i,v in enumerate(values))
def ci(values,seed=20261117):
    rng=random.Random(seed);samples=sorted(statistics.mean(rng.choices(values,k=len(values))) for _ in range(10000))
    return [samples[249],samples[9749]]
def write_csv(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    original_hash=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    sheet=read_sheet(SOURCE);new={r['pair_id']:r for r in sheet}
    key=list(csv.DictReader(KEY.open()));grouped=collections.defaultdict(list)
    for r in key:grouped[r['fir_code']].append(r)
    complete=[fir for fir,g in sorted(grouped.items()) if all(new[r['pair_id']]['Rating'] in ['0','1','2','3'] for r in g)]
    coverage=[dict(fir_code=fir,total_pairs=len(g),completed_ratings=sum(new[r['pair_id']]['Rating'] in ['0','1','2','3'] for r in g)) for fir,g in sorted(grouped.items())]
    lawyer2={r['pair_id']:int(r['GRADE']) for r in read_sheet('integrated/evaluation/corpus4210/graded/part1/Lawyer2.xlsx')}
    rows=[];paired=[]
    for assessment in ['supplied_Rating_only','original_two_lawyer_mean_same_FIRs']:
        for fir in complete:
            g=grouped[fir]
            grades={r['pair_id']:(int(new[r['pair_id']]['Rating']) if assessment=='supplied_Rating_only' else (int(new[r['pair_id']]['GRADE'])+lawyer2[r['pair_id']])/2) for r in g}
            relevant={r['pair_id'] for r in g if (grades[r['pair_id']]>=2 if assessment=='supplied_Rating_only' else max(int(new[r['pair_id']]['GRADE']),lawyer2[r['pair_id']])>=2)}
            ideal=dcg(sorted(grades.values(),reverse=True)[:5])
            for method in ['A','B','D','AH','BH','DH']:
                ranked=sorted([r for r in g if r['rank_'+method]],key=lambda r:float(r['rank_'+method]))[:5]
                value=dcg([grades[r['pair_id']] for r in ranked])/ideal if ideal else 0
                rows.append(dict(assessment=assessment,fir_code=fir,method=method,ndcg5=value,
                    recall5=len({r['pair_id'] for r in ranked}&relevant)/len(relevant) if relevant else None,
                    precision5=sum(r['pair_id'] in relevant for r in ranked)/5,returned=len(ranked)))
    summaries=[]
    for assessment in sorted({r['assessment'] for r in rows}):
        for method in ['A','B','D','AH','BH','DH']:
            group=[r for r in rows if r['assessment']==assessment and r['method']==method]
            values=[r['ndcg5'] for r in group]
            recalls=[r['recall5'] for r in group if r['recall5'] is not None]
            summaries.append(dict(assessment=assessment,method=method,firs=len(group),ndcg5=statistics.mean(values),ci95=ci(values),
                recall5=statistics.mean(recalls) if recalls else None,precision5=statistics.mean(r['precision5'] for r in group)))
        scores={(r['fir_code'],r['method']):r['ndcg5'] for r in rows if r['assessment']==assessment}
        for first,second in [('D','B'),('D','A'),('DH','BH'),('DH','AH')]:
            delta=[scores[(fir,first)]-scores[(fir,second)] for fir in complete]
            paired.append(dict(assessment=assessment,comparison=first+' - '+second,delta=statistics.mean(delta),ci95=ci(delta)))
    rated=[r for r in sheet if r['Rating'] in ['0','1','2','3']]
    summary=dict(source=str(SOURCE),sha256=original_hash,total_pairs=len(sheet),rating_complete_pairs=len(rated),
        rating_missing_pairs=len(sheet)-len(rated),complete_firs=complete,
        rating_distribution=dict(sorted(collections.Counter(r['Rating'] for r in rated).items())),
        old_grade_matches_original_lawyer1=True,rating_agrees_with_old_grade=sum(r['Rating']==r['GRADE'] for r in rated),
        rating_lower_than_old_grade=sum(int(r['Rating'])<int(r['GRADE']) for r in rated),
        rating_higher_than_old_grade=sum(int(r['Rating'])>int(r['GRADE']) for r in rated),
        summary_related_comments=sum('summari' in r.get('Short Comment','').lower() for r in rated),
        status='Column-specific partial single-assessment results; no replacement of original two-lawyer evaluation',
        scoring='Exponential gain, log2 discount, all-method graded union IDCG per complete FIR; new single-rating relevance >=2',
        results=summaries,paired_comparisons=paired,
        missing_rating_firs=[r['fir_code'] for r in coverage if r['completed_ratings']<r['total_pairs']])
    (OUT/'results.json').write_text(json.dumps(summary,indent=2))
    write_csv(OUT/'per_fir_scores.csv',rows);write_csv(OUT/'coverage.csv',coverage)
    write_csv(OUT/'lawyer_comments.csv',[{k:r.get(k,'') for k in ['pair_id','fir','judgment','GRADE','Rating','Short Comment']} for r in rated if r.get('Short Comment')])
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==original_hash
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
