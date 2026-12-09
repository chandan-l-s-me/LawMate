"""Experimental relevance classifier for Precision@5; never enabled by default."""
import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier,RandomForestClassifier,GradientBoostingClassifier
from learned_reranker import query_hash

CONFIGURATIONS=('logistic_0.1','logistic_1','extra_trees','random_forest','gradient_boosting')


def make_classifier(name):
    if name.startswith('logistic_'):
        return make_pipeline(StandardScaler(),LogisticRegression(C=float(name.split('_')[1]),max_iter=2000,random_state=20261117))
    if name=='gradient_boosting':
        return GradientBoostingClassifier(n_estimators=100,learning_rate=.04,max_depth=2,
            min_samples_leaf=8,subsample=.85,random_state=20261117)
    cls={'extra_trees':ExtraTreesClassifier,'random_forest':RandomForestClassifier}[name]
    return cls(n_estimators=160,max_depth=6,min_samples_leaf=5,max_features=.85,
               random_state=20261117,n_jobs=1)


def fit_classifier(name,x,y,groups):
    groups=np.asarray(groups);_,inverse,counts=np.unique(groups,return_inverse=True,return_counts=True)
    weights=1/counts[inverse];weights*=len(weights)/weights.sum()
    estimator=make_classifier(name)
    if name.startswith('logistic_'):estimator.fit(x,y,logisticregression__sample_weight=weights)
    else:estimator.fit(x,y,sample_weight=weights)
    return estimator


def predict_relevance(estimator,x):
    classes=list(estimator.classes_)
    if 1 not in classes:return np.zeros(len(x))
    scores=estimator.predict_proba(x)[:,classes.index(1)]
    if not np.isfinite(scores).all():raise ValueError('Invalid relevance scores')
    return scores


def cross_features(candidates):
    """Append query-local cross logit and rank percentile, no relevance labels."""
    ordered=sorted(range(len(candidates)),key=lambda i:(-candidates[i]['cross_score'],candidates[i]['doc_id']))
    ranks={idx:1-rank/max(1,len(candidates)-1) for rank,idx in enumerate(ordered)}
    return [c['features']+[c['cross_score'],ranks[i]] for i,c in enumerate(candidates)]


def rerank(bundle,text,candidates,condition,k=5):
    if condition!=bundle['condition']:raise ValueError('Condition mismatch')
    if query_hash(text) in bundle['training_query_hashes']:raise ValueError('Training FIR is not a held-out query')
    if not candidates:return []
    if len({c['doc_id'] for c in candidates})!=len(candidates):raise ValueError('Duplicate document')
    for c in candidates:
        ranks=c['ranks']
        if len(ranks)!=3 or any(r is not None and (not isinstance(r,(int,np.integer)) or not 1<=r<=5) for r in ranks):
            raise ValueError('Source ranks must be 1..5 or None')
        if not any(r is not None for r in ranks):raise ValueError('Candidate lacks current-condition retrieval provenance')
    data=cross_features(candidates) if bundle['with_cross'] else [c['features'] for c in candidates]
    x=np.asarray(data,float)
    if x.shape[1]!=bundle['feature_count'] or not np.isfinite(x).all():raise ValueError('Feature schema mismatch')
    scores=predict_relevance(bundle['model'],x)
    ranked=[dict(c,relevance_score=float(s)) for c,s in zip(candidates,scores)]
    ranked.sort(key=lambda c:(-c['relevance_score'],c['doc_id']))
    return [dict(c,rank=i) for i,c in enumerate(ranked[:k],1)]
