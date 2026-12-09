"""Label-free retrospective comparison. Private outputs must not reach graders."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'integrated/backend'))
from pipeline import IntegratedPipeline


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--queries',type=Path,default=ROOT/'integrated/evaluation/corpus4210/queries_input.csv')
    ap.add_argument('--output',type=Path,default=ROOT/'research_runs/hybrid_audit')
    args=ap.parse_args()
    args.output.mkdir(parents=True,exist_ok=False)
    os.chmod(args.output,0o700)
    queries=pd.read_csv(args.queries).fillna('')
    masked=pd.read_csv(ROOT/'integrated/evaluation/corpus4210/part1_methods/queries.csv').set_index('fir_code')
    engine=IntegratedPipeline()
    # Original source snapshot provides an actual pre-change baseline.
    spec=importlib.util.spec_from_file_location('original_pipeline', ROOT/'research_runs/source_backup/pipeline.py')
    mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod)
    original=mod.IntegratedPipeline.__new__(mod.IntegratedPipeline)
    original.__dict__.update(engine.__dict__)
    # Cache only text embeddings, never relevance labels or test answer keys.
    encode=engine.embed; cache={}
    def embed(texts,prefix):
        key=(tuple(texts),prefix)
        if key not in cache: cache[key]=encode(texts,prefix)
        return cache[key]
    engine.embed=original.embed=embed
    rows=[]; candidates=[]; packets={}
    for query in queries.to_dict('records'):
        code=query['fir_code'];text=query['kannada_text']
        for condition in ('full','masked'):
            acts=query['acts_and_sections'] if condition=='full' else masked.loc[code,'field_given_when_hidden']
            for mode in ('original_legacy','legacy','hybrid_v2'):
                if mode=='original_legacy':
                    result=original.run(text,acts,5,50,.6)
                    q=embed([text[:2000]],'query'); _,ids=original.case_index.search(q,200)
                    pool=[str(original.case_meta.iloc[int(i)]['doc_id']) for i in ids[0] if i>=0]
                else:
                    result=engine.run(text,acts,5,50,.6,retrieval_mode=mode)
                    pool=engine.last_candidate_ids
                candidates.append(dict(fir_code=code,condition=condition,method=mode,doc_ids=pool))
                for case in result['cases']:
                    rows.append(dict(fir_code=code,condition=condition,method=mode,
                        rank=case['rank'],doc_id=case['doc_id'],score=case['score'],
                        candidate_source=case.get('candidate_source','facts')))
                    if case['rank']<=5:
                        packets[(code,case['doc_id'])]=dict(fir_code=code,doc_id=case['doc_id'],
                            fir_facts=text,judgment_title=case['title'],
                            judgment_text=engine.case_text[case['doc_id']],lawyer_1='',lawyer_2='')
        print(code,'complete',flush=True)
    pd.DataFrame(rows).to_csv(args.output/'rankings_private.csv',index=False)
    (args.output/'candidates_private.json').write_text(json.dumps(candidates))
    packet=pd.DataFrame(packets.values()).sample(frac=1,random_state=20261116)
    packet.to_csv(args.output/'blind_grading.csv',index=False)
    manifest={'status':'retrospective development; NOT independent test','alpha':.6,
              'fir_count':engine.fir_index.ntotal,'judgment_count':engine.case_index.ntotal,
              'citation_coverage':sum(bool(p) for p in engine.case_provisions),'hashes':{}}
    for p in [args.queries,*list((ROOT/'integrated/backend').glob('*.py'))]:
        manifest['hashes'][str(p.relative_to(ROOT))]=hashlib.sha256(p.read_bytes()).hexdigest()
    (args.output/'manifest.json').write_text(json.dumps(manifest,indent=2))

if __name__=='__main__':main()
