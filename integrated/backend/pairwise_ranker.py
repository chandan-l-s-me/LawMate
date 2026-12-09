"""Within-FIR preference learning; no grading-file access at inference."""
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

CONFIGS=('pairwise_0.01','pairwise_0.1','pairwise_1')

class SingleSourceRanker:
    def __init__(self,name,replicas=1):
        if name not in CONFIGS or replicas != 1:
            raise ValueError('Invalid pairwise configuration')
        self.name=name

    def fit(self,x,grades,groups,excluded_groups):
        x=np.asarray(x,float); grades=np.asarray(grades); groups=np.asarray(groups)
        if set(groups)&set(excluded_groups):
            raise ValueError('Training FIR crosses evaluation boundary')
        if not np.isin(grades,[0,1,2,3]).all() or not np.isfinite(x).all():
            raise ValueError('Invalid training data')
        self.scaler=StandardScaler().fit(x)
        features=self.scaler.transform(x)
        differences=[];targets=[];weights=[]
        for fir in np.unique(groups):
            ids=np.flatnonzero(groups==fir);pairs=[]
            for a, i in enumerate(ids):
                for j in ids[a+1:]:
                    if grades[i] != grades[j]:
                        sign=1 if grades[i]>grades[j] else -1
                        pairs.append((sign*(features[i]-features[j]),abs(2.**grades[i]-2.**grades[j])))
            total=sum(w for _,w in pairs)
            for diff,w in pairs:
                differences.extend([diff,-diff]);targets.extend([1,0]);weights.extend([w/total,w/total])
        if not differences:
            raise ValueError('No within-FIR preferences available')
        weights=np.asarray(weights);weights*=len(weights)/weights.sum()
        self.model=LogisticRegression(C=float(self.name.split('_')[1]),fit_intercept=False,
                                      max_iter=2000,random_state=20261118)
        self.model.fit(np.asarray(differences),targets,sample_weight=weights)
        return self

    def predict(self,x):
        return self.model.decision_function(self.scaler.transform(x))
