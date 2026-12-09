"""Experimental reranker: inference consumes only retrieved candidates and features.

Training provenance is mandatory. A model rejects a query it was trained on.
No grade, category, hidden-section, FIR-ID or document-ID feature is accepted.
"""
import hashlib
import re
import numpy as np

FEATURES = tuple([f'{kind}_{source}' for kind in ('reciprocal','vote','present')
                  for source in ('sections','facts','legacy')] +
                 ['source_count','semantic','own_coverage','weighted_coverage',
                  'citation_count','ipc','crpc','ni','source_train','source_aila','source_cjpe'])
RANK_FEATURES = 10


def query_hash(text):
    return hashlib.sha256(re.sub(r'\s+',' ',text).strip().encode()).hexdigest()


def features(ranks, semantic, provisions, own, weighted, doc_id):
    if len(ranks)!=3 or any(r is not None and (not isinstance(r,int) or not 1<=r<=5) for r in ranks):
        raise ValueError('Three source ranks must be 1..5 or None')
    if not any(r is not None for r in ranks):
        raise ValueError('Candidate was not retrieved in this condition')
    p=set(provisions);own=set(own)
    x=[1/r if r else 0 for r in ranks]
    x += [(6-r)/5 if r else 0 for r in ranks]
    x += [int(r is not None) for r in ranks]
    x += [sum(r is not None for r in ranks),float(semantic),
          len(p&own)/max(1,len(own)),sum(w for s,w in weighted.items() if s in p)/(sum(weighted.values()) or 1),
          np.log1p(len(p))]
    x += [int(any(s.startswith(a+':') for s in p)) for a in ('IPC','CrPC','NI Act')]
    x += [int(doc_id.startswith(s)) for s in ('train_','aila_','cjpe_')]
    if len(x)!=len(FEATURES) or not np.isfinite(x).all():raise ValueError('Invalid feature vector')
    return x


def rerank(bundle, text, candidates, condition, top_k=5):
    if condition!=bundle['condition']:raise ValueError('Model condition mismatch')
    if query_hash(text) in bundle['training_query_hashes']:
        raise ValueError('Query was used for training; cannot return held-out predictions')
    if tuple(bundle['features'])!=FEATURES:raise ValueError('Feature schema mismatch')
    if len({c['doc_id'] for c in candidates})!=len(candidates):raise ValueError('Duplicate candidate')
    if not candidates:return []
    x=np.asarray([c['features'] for c in candidates],float)
    if x.shape[1]!=len(FEATURES) or not np.isfinite(x).all():raise ValueError('Invalid features')
    scores=bundle['model'].predict(x[:,:bundle['feature_count']])
    result=[dict(c,reranker_score=float(s)) for c,s in zip(candidates,scores)]
    result.sort(key=lambda c:(-c['reranker_score'],c['doc_id']))
    return [dict(c,rank=i) for i,c in enumerate(result[:top_k],1)]
