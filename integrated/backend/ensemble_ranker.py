"""Experimental LambdaMART and FIR-bootstrap ensembles; no labels at inference."""
import numpy as np
from sklearn.ensemble import ExtraTreesRegressor,RandomForestRegressor
from lightgbm import LGBMRanker
from xgboost import XGBRanker

LABEL_GAINS=[2**(i/2)-1 for i in range(7)]


def group_bootstrap(groups,seed):
    """Sample entire FIR groups, keeping duplicate copies inside training only."""
    rng=np.random.default_rng(seed);unique=np.unique(groups)
    sampled=rng.choice(unique,len(unique),replace=True)
    indices=[];copies=[]
    for copy,fir in enumerate(sampled):
        positions=np.flatnonzero(groups==fir)
        indices.extend(positions);copies.extend([copy]*len(positions))
    return np.asarray(indices),np.asarray(copies)


def rank_percentiles(scores,groups):
    out=np.zeros(len(scores))
    for group in np.unique(groups):
        ids=np.flatnonzero(groups==group)
        # Stable ties use input doc-id order; inputs are pre-sorted by doc ID.
        order=ids[np.argsort(-scores[ids],kind='stable')]
        out[order]=np.linspace(1,0,len(order))
    return out


class RankModel:
    def __init__(self,name,seed=20261116):self.name=name;self.seed=seed

    def fit(self,x,y,groups):
        groups=np.asarray(groups);self.training_groups=set(groups.tolist())
        if self.name=='bagged_lgb':
            self.models=[]
            for i in range(8):
                ids,copies=group_bootstrap(groups,self.seed+i)
                child=RankModel('lgb4',self.seed+i);child.fit(x[ids],y[ids],copies)
                self.models.append(child)
            return self
        if self.name=='rank_ensemble':
            self.models=[RankModel(n,self.seed).fit(x,y,groups) for n in ['lgb4','xgb2','extra_trees']]
            return self
        if self.name.startswith('lgb'):
            leaves=int(self.name[3:])
            estimator=LGBMRanker(objective='lambdarank',n_estimators=100,learning_rate=.04,
                num_leaves=leaves,min_child_samples=12,reg_lambda=10.,verbosity=-1,
                label_gain=LABEL_GAINS,lambdarank_truncation_level=8,
                n_jobs=1,random_state=self.seed,deterministic=True,force_col_wise=True)
            order=np.argsort(groups,kind='stable');_,counts=np.unique(groups[order],return_counts=True)
            labels=np.rint(y[order]*2).astype(int)
            if not np.allclose(labels/2,y[order]):raise ValueError('Grades must be unchanged half-step means')
            estimator.fit(x[order],labels,group=counts)
        elif self.name.startswith('xgb'):
            estimator=XGBRanker(objective='rank:ndcg',ndcg_exp_gain=False,n_estimators=100,
                learning_rate=.04,max_depth=int(self.name[3:]),min_child_weight=5,
                reg_lambda=15.,subsample=.85,colsample_bytree=.85,
                lambdarank_num_pair_per_sample=8,tree_method='hist',n_jobs=1,random_state=self.seed)
            order=np.argsort(groups,kind='stable');_,counts=np.unique(groups[order],return_counts=True)
            # Linear internal gain over these targets equals 2**mean_grade-1 exactly.
            estimator.fit(x[order],np.exp2(y[order])-1,group=counts)
        else:
            cls=ExtraTreesRegressor if self.name=='extra_trees' else RandomForestRegressor
            estimator=cls(n_estimators=160,max_depth=6,min_samples_leaf=5,max_features=.85,
                          random_state=self.seed,n_jobs=1)
            _,inverse,counts=np.unique(groups,return_inverse=True,return_counts=True)
            estimator.fit(x,y,sample_weight=1/counts[inverse])
        self.model=estimator;return self

    def predict(self,x,groups):
        if self.name in ('bagged_lgb','rank_ensemble'):
            values=[rank_percentiles(m.predict(x,groups),groups) for m in self.models]
            return np.mean(values,axis=0)
        return self.model.predict(x)
