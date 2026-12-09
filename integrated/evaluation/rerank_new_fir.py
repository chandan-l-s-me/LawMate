"""Run experimental learned or cross-encoder ranking for a new FIR, without labels.

Input JSON: {"text": "Kannada facts", "visible_acts": "[IPC:{...}]"}.
For a masked run, supply ONLY the permitted reduced field; do not include an answer key.
"""
import os
os.environ.setdefault('OMP_NUM_THREADS','1');os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('TOKENIZERS_PARALLELISM','false')
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'integrated/backend'))
from pipeline import IntegratedPipeline
from source_union_retriever import SourceUnionRetriever
from learned_reranker import rerank,query_hash


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--input',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True);ap.add_argument('--condition',choices=['full','masked'],required=True)
    ap.add_argument('--reranker',choices=['learned','cross_encoder'],required=True);args=ap.parse_args()
    if args.output.exists():raise FileExistsError('Refusing to overwrite predictions')
    data=json.loads(args.input.read_text())
    if set(data)!={'text','visible_acts'}:raise ValueError('Input must contain only text and visible_acts')
    if not isinstance(data['text'],str) or not isinstance(data['visible_acts'],str):raise ValueError('Inputs must be strings')
    engine=IntegratedPipeline();candidates=SourceUnionRetriever(engine).retrieve(data['text'],data['visible_acts'])
    if args.reranker=='learned':
        import joblib
        bundle=joblib.load(ROOT/f'research_runs/ranker_development/{args.condition}_development_model.joblib')
        ranked=rerank(bundle,data['text'],candidates,args.condition)
    else:
        from reasoning_reranker import ReasoningCrossEncoder
        selection=json.loads((ROOT/'research_runs/reasoning_experiment/selected_weights.json').read_text())
        weight=selection['weights'][args.condition]
        training_hashes=set(selection['training_query_hashes'])
        if query_hash(data['text']) in training_hashes:raise ValueError('Query used for fusion selection; not a held-out prediction')
        model=ReasoningCrossEncoder(ROOT/'research_runs/models/bge-reranker-v2-m3')
        scores={r['doc_id']:r for r in model.predict(data['text'],candidates)}
        ordered=sorted(candidates,key=lambda c:(-scores[c['doc_id']]['cross_score'],c['doc_id']))
        crossranks={c['doc_id']:i for i,c in enumerate(ordered,1)}
        for c in candidates:
            legacy=c['ranks'][2]
            c.update(scores[c['doc_id']])
            c['reranker_score']=(1-weight)*(1/legacy if legacy else 0)+weight/crossranks[c['doc_id']]
        ranked=sorted(candidates,key=lambda c:(-c['reranker_score'],c['doc_id']))[:5]
    result=dict(status='experimental, not independently validated',condition=args.condition,method=args.reranker,
        cases=[dict(rank=i,**{k:c[k] for k in ('doc_id','title','reranker_score')}) for i,c in enumerate(ranked,1)])
    args.output.write_text(json.dumps(result,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
