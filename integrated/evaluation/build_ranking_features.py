"""Build condition-specific features without opening any lawyer workbook."""
import os
os.environ.setdefault('OMP_NUM_THREADS','1');os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('TOKENIZERS_PARALLELISM','false')
from pathlib import Path
import sys,json,hashlib
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'integrated/backend'))
from pipeline import IntegratedPipeline
from learned_reranker import FEATURES,features,query_hash

OUT=ROOT/'research_runs/ranker_development'

def main():
    OUT.mkdir(exist_ok=False);os.chmod(OUT,0o700)
    rnd=ROOT/'integrated/evaluation/corpus4210'
    key=pd.read_csv(rnd/'part1_methods/_reveal_key_DO_NOT_SHARE.csv')
    queries=pd.read_csv(rnd/'queries_input.csv').set_index('fir_code')
    masks=pd.read_csv(rnd/'part1_methods/queries.csv').set_index('fir_code')
    engine=IntegratedPipeline();records=[]
    for fir,q in queries.iterrows():
        vector=engine.embed([q.kannada_text[:2000]],'query')[0]
        sims=engine.case_matrix@vector
        # Neighbours depend only on the narrative, not on either condition's labels.
        inferred=engine.weight_sections(engine.similar_firs(q.kannada_text,5))
        for condition,columns in [('full',['rank_A','rank_B','rank_D']),('masked',['rank_AH','rank_BH','rank_DH'])]:
            visible=q.acts_and_sections if condition=='full' else masks.loc[fir,'field_given_when_hidden']
            extracted=engine.extract(q.kannada_text,visible)
            own={f'IPC:{s}' for s in extracted.sections}
            for act,sections in extracted.acts.items():
                if act not in ('IPC','BNS'):own.update(f'{act}:{s}' for s in sections)
            weighted={f'IPC:{w.section}':w.weight for w in inferred}
            weighted.update({s:1. for s in own})
            group=key[key.fir_code==fir]
            eligible=group[group[columns].notna().any(axis=1)]
            for row in eligible.to_dict('records'):
                ranks=[int(row[c]) if pd.notna(row[c]) else None for c in columns]
                pos=engine._case_pos[row['doc_id']]
                records.append(dict(fir_code=fir,condition=condition,pair_id=row['pair_id'],doc_id=row['doc_id'],
                    query_hash=query_hash(q.kannada_text),ranks=ranks,
                    features=features(ranks,sims[pos],engine.case_provisions[pos],own,weighted,row['doc_id'])))
        print(fir,'features built',flush=True)
    (OUT/'features_private.json').write_text(json.dumps(records))
    # Split is fixed before grading files are opened, by normalized narrative hash.
    ordered=sorted(queries.index,key=lambda f:query_hash(queries.loc[f,'kannada_text']))
    split=dict(training=ordered[:20],validation=ordered[20:],independent_test=[],
        status='Retrospective development only; no new independent test',
        candidate_policy='Union of original top-five systems in the exact condition; never cross-condition',
        feature_names=FEATURES,planned_models=['rank_extra_trees','rich_extra_trees','rich_ridge'],
        selection='Five-fold FIR-grouped training CV; select once then evaluate the ten validation FIRs',
        feature_sha256=hashlib.sha256((OUT/'features_private.json').read_bytes()).hexdigest())
    (OUT/'split_and_plan.json').write_text(json.dumps(split,indent=2))
if __name__=='__main__':main()
