"""Optional multilingual paragraph cross-encoder experiment, never enabled by default.

No lawyer labels, categories or hidden sections are accepted. Model weights must
be provisioned explicitly. BGE v2-m3 is multilingual, not legally validated.
"""
import re
import numpy as np


def paragraphs(text, words=180, overlap=30):
    if not 0 <= overlap < words:
        raise ValueError('Require 0 <= overlap < words')
    tokens=re.sub(r'\s+', ' ', text).strip().split()
    return [' '.join(tokens[i:i+words]) for i in range(0,len(tokens),words-overlap)]


class ParagraphReranker:
    def __init__(self, model_path, revision=None, device='cpu'):
        from sentence_transformers import CrossEncoder
        self.model=CrossEncoder(model_path,revision=revision,device=device,
                                max_length=512,local_files_only=True)

    def rerank(self, facts, candidates, full_texts, embed, shortlist=3):
        """Select paragraphs by E5 relevance across the full judgment, then cross-score.

        Candidates must already be retrieved in the current condition. E5 paragraph
        vectors can be cached separately in deployment. No prefix-only truncation.
        """
        if shortlist<1: raise ValueError('shortlist must be positive')
        if len({c['doc_id'] for c in candidates})!=len(candidates):
            raise ValueError('Duplicate candidates')
        query=embed([facts], 'query')[0]
        pairs=[]; owners=[]; evidence=[]
        for i,c in enumerate(candidates):
            chunks=paragraphs(full_texts.get(c['doc_id'],''))
            if not chunks: continue
            scores=embed(chunks,'passage') @ query
            top=np.argsort(-scores,kind='stable')[:shortlist]
            for j in top:
                pairs.append((facts,chunks[j]));owners.append(i);evidence.append(int(j))
        if not pairs: return candidates
        scores=np.asarray(self.model.predict(pairs,batch_size=8,show_progress_bar=False)).reshape(-1)
        if len(scores)!=len(pairs) or not np.isfinite(scores).all():
            raise ValueError('Invalid cross-encoder scores')
        best={}
        for owner,paragraph,value in zip(owners,evidence,scores):
            if owner not in best or value>best[owner][0]:best[owner]=(float(value),paragraph)
        result=[dict(c,reranker_score=best.get(i,(None,None))[0],
                     reasoning_paragraph=best.get(i,(None,None))[1]) for i,c in enumerate(candidates)]
        # Textless candidates remain last in their original order, visibly unscored.
        result.sort(key=lambda c: -(c['reranker_score'] if c['reranker_score'] is not None else -np.inf))
        for rank,c in enumerate(result,1):c['rank']=rank
        return result
