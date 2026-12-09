"""Single-grade LambdaMART, query-level bagging and rank fusion."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'research_runs/python_packages'))
import numpy as np
from scipy.stats import rankdata
from sklearn.kernel_ridge import KernelRidge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from lightgbm import LGBMRanker
from xgboost import XGBRanker
from pairwise_ranker import SingleSourceRanker as Pairwise
from precision_reranker import cross_features

CONFIGS=(
    [dict(family='lgb',size=n,trees=t) for n in (4,8) for t in (100,300)] +
    [dict(family='xgb',size=n,trees=t) for n in (1,2,3) for t in (100,300)] +
    [dict(family='pairwise',c=c) for c in ('0.01','0.1','1')]
)
VIEWS=('base','cross','local')

def percentile(scores,groups):
    scores=np.asarray(scores);groups=np.asarray(groups)
    result=np.zeros(len(scores))
    if not np.isfinite(scores).all():raise ValueError('Nonfinite prediction')
    for group in np.unique(groups):
        ids=np.flatnonzero(groups==group)
        result[ids]=(rankdata(scores[ids],method='average')-1)/max(1,len(ids)-1)
    return result

def feature_views(rows, retrieval_signals=None):
    groups=np.array([r['fir_code'] for r in rows])
    base=np.asarray([r['features'] for r in rows],float)
    cross=np.zeros((len(rows),22))
    for group in np.unique(groups):
        ids=np.flatnonzero(groups==group)
        cross[ids]=cross_features([rows[i] for i in ids])
    extra=[]
    for col in (10,11,12,13,20):
        centered=np.zeros(len(rows))
        for group in np.unique(groups):
            ids=np.flatnonzero(groups==group);v=cross[ids,col]
            centered[ids]=(v-v.mean())/max(float(v.std()),1e-6)
        extra.extend([centered,percentile(cross[:,col],groups)])
    views = dict(base=base, cross=cross, local=np.column_stack([cross,*extra]))
    if retrieval_signals is not None:
        signals = []
        for method in ('legacy', 'hybrid_v2'):
            values = [
                retrieval_signals.get((r['condition'], r['fir_code'], r['doc_id'], method))
                for r in rows
            ]
            reciprocal = np.array([1 / rank if rank else 0 for rank, _ in
                                   (v or (0, 0) for v in values)])
            score = np.array([v[1] if v else 0 for v in values])
            signals.extend((reciprocal, score, percentile(reciprocal, groups)))
        views['deep'] = np.column_stack([cross, *signals])
        views['deep_local'] = np.column_stack([views['local'], *signals])
    return views

class BoostRanker:
    def __init__(self,config,seed=20261118):
        self.config=dict(config);self.seed=seed

    def fit(self,x,y,groups,excluded_groups):
        groups=np.asarray(groups);y=np.asarray(y);x=np.asarray(x,float)
        if set(groups)&set(excluded_groups):raise ValueError('Training FIR crosses held-out boundary')
        if len(x)!=len(y) or len(y)!=len(groups) or not np.isin(y,[0,1,2,3]).all() or not np.isfinite(x).all():
            raise ValueError('Invalid data')
        self.training_groups=sorted(set(groups.tolist()))
        c=self.config
        if c['family']=='pairwise':
            self.model=Pairwise('pairwise_'+c['c']).fit(x,y,groups,excluded_groups)
            return self
        if c['family'] == 'kernel':
            _, membership, counts = np.unique(groups, return_inverse=True, return_counts=True)
            weights = 1 / counts[membership]
            weights /= weights.mean()
            self.model = make_pipeline(StandardScaler(), KernelRidge(
                kernel='rbf', gamma=0.5/x.shape[1], alpha=c['alpha']))
            self.model.fit(x, np.exp2(y)-1, kernelridge__sample_weight=weights)
            return self
        order=np.argsort(groups,kind='stable')
        _,counts=np.unique(groups[order],return_counts=True)
        if c['family']=='lgb':
            self.model=LGBMRanker(objective='lambdarank',label_gain=[0,1,3,7],
                n_estimators=c['trees'],learning_rate=.03,num_leaves=c['size'],
                min_child_samples=8,reg_lambda=10,verbosity=-1,n_jobs=1,
                random_state=self.seed,deterministic=True,force_col_wise=True,
                lambdarank_truncation_level=8)
        elif c['family']=='xgb':
            self.model=XGBRanker(objective='rank:ndcg',ndcg_exp_gain=True,
                n_estimators=c['trees'],learning_rate=.03,max_depth=c['size'],
                min_child_weight=3,reg_lambda=10,subsample=.85,colsample_bytree=.85,
                lambdarank_num_pair_per_sample=8,tree_method='hist',n_jobs=1,
                random_state=self.seed)
        else:raise ValueError('Unknown model family')
        self.model.fit(x[order],y[order].astype(int),group=counts)
        return self

    def predict(self,x):
        return self.model.predict(np.asarray(x,float))

def bootstrap_firs(groups,seed):
    groups=np.asarray(groups);unique=np.unique(groups);rng=np.random.default_rng(seed)
    draws=rng.choice(unique,len(unique),replace=True)
    indices=[];copy_groups=[]
    for copy,group in enumerate(draws):
        ids=np.flatnonzero(groups==group)
        indices.extend(ids);copy_groups.extend([str(copy)]*len(ids))
    return np.asarray(indices),np.asarray(copy_groups)

class EnsembleBundle:
    """All inference is label-free. Members are (feature view, model) pairs."""
    def __init__(self,members,weights,rank_fusion=True):
        self.members=members;self.weights=np.asarray(weights,float);self.rank_fusion=rank_fusion

    def predict(self,matrices,groups):
        columns=[]
        for view,model in self.members:
            scores=model.predict(matrices[view])
            columns.append(percentile(scores,groups) if self.rank_fusion else scores)
        return np.column_stack(columns)@self.weights
