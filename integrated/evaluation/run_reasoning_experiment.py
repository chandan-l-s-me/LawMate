"""Persist label-free cross-encoder predictions; use eligible candidates only."""
import os
os.environ.setdefault('OMP_NUM_THREADS','1');os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('TOKENIZERS_PARALLELISM','false')
from pathlib import Path
import sys,json,time,hashlib
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'integrated/backend'))
from reasoning_reranker import ReasoningCrossEncoder
OUT=ROOT/'research_runs/reasoning_experiment'

def main():
    OUT.mkdir(exist_ok=False);os.chmod(OUT,0o700)
    revision=json.loads((ROOT/'research_runs/models/bge-reranker-v2-m3_revision.json').read_text())
    plan=dict(model=revision,passages=['facts excerpt','highest reasoning-cue-count window','final 180 words'],
        max_query_tokens=256,max_passage_tokens=224,aggregation='maximum passage logit',
        weights_to_select_on_training=[0.,.25,.5,.75,1.],
        fusion='(1-w)*legacy reciprocal rank + w*cross-encoder reciprocal rank; absent source rank contributes zero',
        validation='Same 10 development-validation FIRs; historically exposed, not independent',
        source_sha256=hashlib.sha256((ROOT/'integrated/backend/reasoning_reranker.py').read_bytes()).hexdigest())
    (OUT/'plan.json').write_text(json.dumps(plan,indent=2))
    rows=json.loads((ROOT/'research_runs/ranker_development/features_private.json').read_text())
    # Unique pair scoring may be shared, but condition eligibility is enforced at ranking.
    corpus=pd.read_pickle(ROOT/'integrated/artifacts/case_corpus.pkl').set_index('doc_id')
    queries=pd.read_csv(ROOT/'integrated/evaluation/corpus4210/queries_input.csv').set_index('fir_code')
    engine=ReasoningCrossEncoder(ROOT/'research_runs/models/bge-reranker-v2-m3')
    outputs=[];start=time.monotonic()
    for fir,q in queries.iterrows():
        ids=sorted({r['doc_id'] for r in rows if r['fir_code']==fir})
        candidates=[dict(doc_id=d,text=str(corpus.loc[d,'text']),title=str(corpus.loc[d,'title'])) for d in ids]
        outputs.extend(dict(fir_code=fir,**r) for r in engine.predict(q.kannada_text,candidates))
        (OUT/'predictions_private.json').write_text(json.dumps(outputs))
        print(fir,len(ids),'pairs scored; elapsed',round(time.monotonic()-start,1),flush=True)
    (OUT/'complete.json').write_text(json.dumps({'pairs':len(outputs),'seconds':time.monotonic()-start}))
if __name__=='__main__':main()
