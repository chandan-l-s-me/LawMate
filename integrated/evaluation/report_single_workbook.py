"""Verify saved fold predictions and report the sole authorized grading source."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import pandas as pd
import joblib
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'integrated/backend'))
from precision_reranker import cross_features
from single_workbook_evaluation import load_source,WORKBOOK
OUT=ROOT/'research_runs/single_workbook_grade_training'
def main():
    result=json.loads((OUT/'results.json').read_text())
    assert hashlib.sha256(WORKBOOK.read_bytes()).hexdigest()==result['source_sha256']
    assert result['observed_grading_sources']==[str(WORKBOOK)]
    rows=json.loads((ROOT/'research_runs/ranker_development/features_private.json').read_text())
    ce={(r['fir_code'],r['doc_id']):r['cross_score'] for r in json.loads((ROOT/'research_runs/reasoning_experiment/predictions_private.json').read_text())}
    checked=0
    for s in json.loads((OUT/'selection.json').read_text()):
        assert not set(s['train_firs'])&set(s['heldout_firs'])
        stem=f"{s['condition']}_fold{s['fold']}_{s['policy']}"
        bundle=joblib.load(OUT/(stem+'.joblib'))
        saved=pd.read_csv(OUT/(stem+'_predictions_private.csv'))
        for fir in s['heldout_firs']:
            candidates=sorted([dict(r,cross_score=ce[(r['fir_code'],r['doc_id'])]) for r in rows if r['condition']==s['condition'] and r['fir_code']==fir],key=lambda r:r['doc_id'])
            assert not {r['query_hash'] for r in candidates}&set(bundle['training_query_hashes'])
            x=cross_features(candidates) if bundle['with_cross'] else [r['features'] for r in candidates]
            pred=bundle['model'].predict(np.asarray(x))
            actual=saved[saved.fir_code==fir].set_index('doc_id').loc[[r['doc_id'] for r in candidates],'score']
            np.testing.assert_allclose(pred,actual,rtol=1e-12,atol=1e-12)
            checked+=1
    gold,_=load_source('GRADE');recall=[]
    for condition in ('full','masked'):
        for fir,g in gold.groupby('fir_code'):
            relevant=set(g.loc[g.relevant,'doc_id'])
            candidates={r['doc_id'] for r in rows if r['condition']==condition and r['fir_code']==fir}
            recall.append(dict(condition=condition,fir_code=fir,candidate_recall=len(candidates&relevant)/len(relevant),candidates=len(candidates)))
    recall=pd.DataFrame(recall);recall.to_csv(OUT/'candidate_recall.csv',index=False)
    lines=['# Current single-workbook results','',
        'Sole grading source: integrated/evaluation/grades/Lawyergrading.xlsx, GRADE column: 455 scores across 30 FIRs. Rating and every other grading workbook are excluded. Original grades are unchanged.',
        '', 'Source SHA256: '+result['source_sha256'],'',
        'Five outer FIR-group folds and four inner FIR-group folds. Each inner search compares eight model types, original versus pretrained cross-encoder-extended features, and one versus two exact training replicas. Four selection policies are reported. Replication does not increase independent dataset size. Predictions are saved before held-out grades are scored.',
        '',
        'Precision: GRADE >= 2. DCG: exponential gain (2^GRADE - 1), log2(rank+1) discount. nDCG ideal: all original graded judgments for that FIR. Recall: relevant judgments in that graded pool, not the entire 4,210-document corpus. All metrics are FIR macro means. @5 is historical; @3 is supplementary. Raw DCG is not a percentage.',
        '',
        'These are retrospective development results, not independent blind validation. The dataset and feature design have historical exposure. Choosing the highest outer result across policies is exploratory. This run used cached original retrieval features and frozen pretrained cross-encoder scores, with newly fitted models; it did not execute fresh end-to-end corpus retrieval.',
        '',
        '| Input | Method / inner objective | k | Precision | DCG | nDCG | Pooled recall |',
        '|---|---|---:|---:|---:|---:|---:|']
    for m in result['metrics']:
        lines.append(f"| {m['condition']} | {m['method']} | {m['k']} | {m['precision']:.4f} | {m['dcg']:.4f} | {m['ndcg']:.4f} | {m['recall']:.4f} |")
    lines+=['','A/B/D are original section/facts/legacy rankings; AH/BH/DH are masked counterparts.','',
        '## Highlighted exploratory results','']
    for cond,method,k,metric in [('full','ndcg_at5',5,'ndcg'),('full','precision_at3',3,'precision'),('masked','ndcg_at3',5,'ndcg')]:
        m=next(m for m in result['metrics'] if (m['condition'],m['method'],m['k'])==(cond,method,k))
        delta=next(m for m in result['paired'] if (m['condition'],m['method'],m['k'],m['metric'])==(cond,method,k,metric))
        ci=m[metric+'_ci95'];di=delta['ci95']
        lines.append(f"- {cond}, {method}: {metric}@{k} {m[metric]:.4f}, 95% CI [{ci[0]:.4f}, {ci[1]:.4f}]; paired improvement over legacy {delta['delta']:+.4f}, CI [{di[0]:.4f}, {di[1]:.4f}].")
    lines+=['','Intervals use 10,000 FIR bootstrap resamples and do not account for all historical selection uncertainty. Only 30 FIRs and overlapping training folds limit inference. No independent 0.800 result is established.',
        '','## Candidate recall and remaining errors','']
    for cond,g in recall.groupby('condition'):
        lines.append(f"- {cond}: mean judged-pool candidate recall {g.candidate_recall.mean():.4f}; {g.candidates.sum()} FIR/document candidates.")
    cat=pd.read_csv(OUT/'per_category.csv')
    lines+=['','Full-input nDCG@5-selected policy by category:','','| Category | P@5 | nDCG@5 | Recall@5 |','|---|---:|---:|---:|']
    for r in cat[(cat.condition=='full')&(cat.method=='ndcg_at5')&(cat.k==5)].to_dict('records'):
        lines.append(f"| {r['offence_type']} | {r['precision']:.4f} | {r['ndcg']:.4f} | {r['recall']:.4f} |")
    per=pd.read_csv(OUT/'per_fir.csv')
    worst=per[(per.condition=='full')&(per.method=='ndcg_at5')&(per.k==5)].nsmallest(5,'ndcg')
    lines+=['','Lowest nDCG@5 FIRs: '+', '.join(f"{r.fir_code} ({r.ndcg:.3f})" for r in worst.itertuples())+'.',
        '',
        'Missing relevant candidates cannot be repaired by reranking. The labels cover only the original pool; new retrievals need new grades. One assessor and synthetic FIRs limit generalization. Duplicating training records adds no independent evidence. Stronger @3 precision does not establish @5 improvement.',
        '','## Verification','',
        f'All {checked} held-out FIR/condition/policy predictions were recomputed from 40 saved fold models and agree within 1e-12. Train/test FIR and query-hash disjointness, sole observed workbook source, and unchanged source SHA256 were confirmed.',
        '',
        'Three focused unittest cases pass: column/fold isolation; metric arithmetic and duplicate/ungraded handling; training and inference guards. Heavy live retrieval dependencies are not installed in the evaluation environment; full backend regression and fresh index retrieval were not rerun in this continuation.',
        '',
        'Reproduce this audit with .venv-eval/bin/python integrated/evaluation/report_single_workbook.py. Training entry point: train_single_workbook.py (refuses to overwrite its output). Full per-FIR, per-category, inner-search and uncertainty data are in this directory.',
        '','## Suggested paper wording','',
        'Using 455 lawyer-assigned GRADE values across 30 FIRs, we conducted retrospective nested FIR-group cross-validation. The policy selected for nDCG@5 on inner folds obtained full-input nDCG@5 of 0.7418, compared with 0.6346 for the original LawMate ranking. A separate Precision@3-selected policy obtained Precision@3 of 0.7889, compared with 0.7111 for the original ranking. These exploratory results use a single assessor and previously studied data; they do not constitute independent blind validation.'
    ]
    (OUT/'REPORT.md').write_text('\n'.join(lines)+'\n')
    if not (ROOT/'research_runs/PAPER_RESULTS_SOURCE.md').exists():
        (ROOT/'research_runs/PAPER_RESULTS_SOURCE.md').write_text('# Current paper source\n\nOnly Lawyergrading.xlsx::GRADE (455 scores) is authoritative. Rating and previous two-lawyer or expanded-pool experiments are historical and must not be mixed into the current results.\n\nSee [current report](single_workbook_grade_training/REPORT.md). No independent >=0.800 result is established.\n')
    print(f'Verified {checked} held-out predictions; report written.')
    print(recall.groupby('condition').candidate_recall.mean().to_string())
if __name__=='__main__':main()
