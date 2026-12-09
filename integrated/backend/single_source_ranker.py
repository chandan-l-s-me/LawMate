"""Fresh single-assessor models; no legacy trained models or grading-file access."""
import numpy as np
from sklearn.ensemble import ExtraTreesRegressor,GradientBoostingRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from precision_reranker import fit_classifier,predict_relevance
from learned_reranker import query_hash

CONFIGS=('logistic_0.1','logistic_1','extra_trees','random_forest','gradient_boosting',
         'grade_extra_trees','grade_gradient_boosting','grade_ridge')


class SingleSourceRanker:
    def __init__(self,name,replicas=1):
        if name not in CONFIGS or replicas not in (1,2):raise ValueError('Invalid model configuration')
        self.name=name;self.replicas=replicas

    def fit(self,x,grades,groups,excluded_groups):
        groups=np.asarray(groups);grades=np.asarray(grades)
        if set(groups)&set(excluded_groups):raise ValueError('Training FIR crosses evaluation boundary')
        if not np.isin(grades,[0,1,2,3]).all():raise ValueError('Single original 0–3 grades required')
        ids=np.tile(np.arange(len(grades)),self.replicas)
        x=x[ids];grades=grades[ids];groups=groups[ids]
        if not self.name.startswith('grade_'):
            self.model=fit_classifier(self.name,x,(grades>=2).astype(int),groups)
            return self
        _,inverse,counts=np.unique(groups,return_inverse=True,return_counts=True)
        weights=1/counts[inverse];weights*=len(weights)/weights.sum()
        if self.name=='grade_ridge':
            self.model=make_pipeline(StandardScaler(),Ridge(alpha=40.))
            self.model.fit(x,grades,ridge__sample_weight=weights)
        else:
            if self.name=='grade_extra_trees':
                self.model=ExtraTreesRegressor(n_estimators=160,max_depth=6,min_samples_leaf=5,
                    max_features=.85,random_state=20261118,n_jobs=1)
            else:
                self.model=GradientBoostingRegressor(n_estimators=100,learning_rate=.04,max_depth=2,
                    min_samples_leaf=8,subsample=.85,random_state=20261118)
            self.model.fit(x,grades,sample_weight=weights)
        return self

    def predict(self,x):
        return self.model.predict(x) if self.name.startswith('grade_') else predict_relevance(self.model,x)


def rerank(bundle,text,candidates,condition,k=5):
    if bundle['grade_column']!='GRADE' or bundle['condition']!=condition:
        raise ValueError('Wrong grading source or condition')
    if query_hash(text) in bundle['training_query_hashes']:raise ValueError('Training query is not held out')
    if len({c['doc_id'] for c in candidates})!=len(candidates):raise ValueError('Duplicate document')
    if not candidates:return []
    for c in candidates:
        ranks=c['ranks']
        if len(ranks)!=3 or any(r is not None and (not isinstance(r,int) or not 1<=r<=5) for r in ranks):
            raise ValueError('Invalid source rank')
        if not any(r is not None for r in ranks):raise ValueError('Unretrieved candidate')
    from precision_reranker import cross_features
    rows=cross_features(candidates) if bundle['with_cross'] else [c['features'] for c in candidates]
    x=np.asarray(rows,float)
    if x.shape[1]!=bundle['feature_count'] or not np.isfinite(x).all():raise ValueError('Invalid feature schema')
    scores=bundle['model'].predict(x)
    ranked=[dict(c,score=float(s)) for c,s in zip(candidates,scores)]
    ranked.sort(key=lambda c:(-c['score'],c['doc_id']))
    return [dict(c,rank=i) for i,c in enumerate(ranked[:k],1)]
