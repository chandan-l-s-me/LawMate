"""Full-section multi-ratio candidate union and label-free ranking features."""
import numpy as np

SOURCES=('sections','facts','legacy','ratio00','ratio20','ratio40','ratio50','ratio80')


def feature_vector(ranks,metadata):
    if len(ranks)!=len(SOURCES):raise ValueError('Eight source ranks required')
    if any(r is not None and (not isinstance(r,(int,np.integer)) or not 1<=r<=5) for r in ranks):
        raise ValueError('Invalid source rank')
    if not any(r is not None for r in ranks):raise ValueError('Unretrieved candidate')
    x=[1/r if r else 0 for r in ranks]+[(6-r)/5 if r else 0 for r in ranks]+[int(r is not None) for r in ranks]
    acts={str(a).upper() for a in metadata['acts']};doc=str(metadata['doc_id'])
    x += [sum(r is not None for r in ranks),np.log1p(len(metadata['sections']))]
    x += [int(a in acts) for a in ('IPC','CRPC','NI ACT')]
    x += [int(doc.startswith(p)) for p in ('train_','aila_','cjpe_')]
    return x


class MultiSourceRetriever:
    """No lawyer sheets or evaluation keys are needed at inference."""
    def __init__(self,engine):
        from source_union_retriever import SourceUnionRetriever
        self.engine=engine;self.base=SourceUnionRetriever(engine)

    def retrieve(self,text,visible_acts,condition='full'):
        if condition!='full':raise ValueError('This experiment is defined for full sections only')
        engine=self.engine;original=self.base.retrieve(text,visible_acts)
        ranks={c['doc_id']:list(c['ranks'])+[None]*5 for c in original}
        for column,alpha in enumerate((0.,.2,.4,.5,.8),3):
            cases=engine.run(text,visible_acts,5,40,alpha,retrieval_mode='legacy')['cases']
            cases=[c for c in cases if c['kind']!='statute'][:5]
            for rank,c in enumerate(cases,1):ranks.setdefault(c['doc_id'],[None]*8)[column]=rank
        result=[]
        for doc in sorted(ranks):
            row=engine.case_meta.iloc[engine._case_pos[doc]]
            result.append(dict(doc_id=doc,title=str(row.title),ranks=ranks[doc],
                features=feature_vector(ranks[doc],row)))
        return result
