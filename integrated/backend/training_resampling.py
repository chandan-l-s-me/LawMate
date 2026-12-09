"""Training-only exact replication and FIR-bootstrap bagging.

Always partition original FIR groups first. This module does not create new
independent observations, and does not change any grade or candidate identity.
"""
import numpy as np
from precision_reranker import fit_classifier,predict_relevance

MODES=('none','duplicate_2x','duplicate_5x','duplicate_10x','negative_2x','fir_bagging_8')


def replication_indices(labels,mode):
    labels=np.asarray(labels)
    if mode=='none':return np.arange(len(labels))
    if mode.startswith('duplicate_'):
        count=int(mode.split('_')[1][:-1])
        if count<1:raise ValueError('Replication factor must be positive')
        return np.tile(np.arange(len(labels)),count)
    if mode=='negative_2x':return np.concatenate([np.arange(len(labels)),np.flatnonzero(labels==0)])
    raise ValueError('Unknown replication mode')


def assert_group_separation(training_groups,excluded_groups):
    if set(training_groups)&set(excluded_groups):raise ValueError('A replicated FIR crossed the train/evaluation boundary')


class ResampledClassifier:
    def __init__(self,name,mode,seed=20261117):
        if mode not in MODES:raise ValueError('Unknown augmentation mode')
        self.name=name;self.mode=mode;self.seed=seed

    def fit(self,x,y,groups,excluded_groups=()):
        groups=np.asarray(groups);assert_group_separation(groups,excluded_groups)
        self.training_groups=sorted(set(groups));self.members=[]
        self.manifests=[]
        if self.mode=='fir_bagging_8':
            rng=np.random.default_rng(self.seed);unique=np.unique(groups)
            for member in range(8):
                draws=rng.choice(unique,len(unique),replace=True)
                indices=[];copies=[]
                for copy,group in enumerate(draws):
                    found=np.flatnonzero(groups==group);indices.extend(found);copies.extend([copy]*len(found))
                indices=np.asarray(indices);assert_group_separation(groups[indices],excluded_groups)
                self.members.append(fit_classifier(self.name,x[indices],y[indices],np.asarray(copies)))
                self.manifests.append(indices.tolist())
        else:
            indices=replication_indices(y,self.mode)
            assert_group_separation(groups[indices],excluded_groups)
            self.members.append(fit_classifier(self.name,x[indices],y[indices],groups[indices]))
            self.manifests.append(indices.tolist())
        self.training_rows=sum(len(m) for m in self.manifests)
        return self

    def predict(self,x):
        return np.mean([predict_relevance(m,x) for m in self.members],axis=0)
