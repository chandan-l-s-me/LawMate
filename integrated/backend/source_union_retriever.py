"""Reproduce the three source lists at inference, without an evaluation key."""
from learned_reranker import features
from judgment_text import classify

class SourceUnionRetriever:
    def __init__(self,engine):
        self.engine=engine
        self.kinds={str(d):classify(engine.case_text.get(str(d),''),str(t))
                    for d,t in zip(engine.case_meta.doc_id,engine.case_meta.title)}

    def retrieve(self,text,visible_acts):
        eng=self.engine
        result=eng.run(text,visible_acts,5,40,.6,retrieval_mode='legacy')
        extracted=eng.extract(text,visible_acts);own=set(extracted.sections)
        scored=[]
        for pos,row in eng.case_meta.iterrows():
            doc=str(row.doc_id);sections=row['_secs'];shared=len(own&sections)
            if shared and self.kinds[doc]!='statute':
                scored.append((-shared/len(own),-shared/len(own|sections),pos,doc))
        scored.sort();sections=[r[-1] for r in scored[:5]]
        def top(cases):return [r['doc_id'] for r in cases if self.kinds[r['doc_id']]!='statute'][:5]
        facts=top(eng.similar_cases([],text,40,1.,retrieval_mode='legacy'))
        legacy=top(result['cases'])
        sources=[{d:i for i,d in enumerate(ds,1)} for ds in (sections,facts,legacy)]
        own_provisions={f'IPC:{s}' for s in extracted.sections}
        for act,secs in extracted.acts.items():
            if act not in ('IPC','BNS'):own_provisions.update(f'{act}:{s}' for s in secs)
        # Keep feature construction identical to the recorded development experiment.
        weighted={f"IPC:{w['section']}":w['weight'] for w in result['weighted_sections']}
        weighted.update({s:1. for s in own_provisions})
        semantic=eng.case_matrix@eng.embed([text[:2000]],'query')[0]
        out=[]
        for doc in sorted(set(sections)|set(facts)|set(legacy)):
            pos=eng._case_pos[doc];ranks=[s.get(doc) for s in sources]
            out.append(dict(doc_id=doc,ranks=ranks,title=str(eng.case_meta.iloc[pos].title),
                text=eng.case_text[doc],features=features(ranks,semantic[pos],eng.case_provisions[pos],own_provisions,weighted,doc)))
        return out
