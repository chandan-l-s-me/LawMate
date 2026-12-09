"""Local multilingual cross-encoder over fixed facts/reasoning/disposition passages.

This is a legal-retrieval experiment, not a legal-specialist model. No labels or
statutory answer keys are accepted. Passage selection is fixed before scoring.
"""
import re
import numpy as np
from judgment_text import excerpt


def legal_passages(text, title=''):
    words=text.split()
    if not words:return []
    windows=[' '.join(words[i:i+180]) for i in range(0,len(words),150)]
    cues=re.compile(r'\b(?:evidence|ingredients|burden|prosecution|testimony|proved|held|reasoning|principle|finding)\b',re.I)
    # A heuristic passage, not a claimed identification of the actual holding.
    reasoning=max(enumerate(windows),key=lambda p:(len(cues.findall(p[1])),-p[0]))[1]
    passages=[('facts',excerpt(text,title,1800)),('reasoning_cues',reasoning),
              ('disposition',' '.join(words[-180:]))]
    seen=set();out=[]
    for kind,passage in passages:
        passage=re.sub(r'\s+',' ',passage).strip()
        if passage and passage not in seen:out.append((kind,passage));seen.add(passage)
    return out


class ReasoningCrossEncoder:
    def __init__(self,model_path,device='cpu'):
        import torch
        from transformers import AutoTokenizer,AutoModelForSequenceClassification
        self.torch=torch;self.device=device
        self.tokenizer=AutoTokenizer.from_pretrained(model_path,local_files_only=True)
        self.model=AutoModelForSequenceClassification.from_pretrained(model_path,local_files_only=True)
        self.model.to(device);self.model.eval()

    def predict(self,facts,candidates,batch_size=4):
        if len({c['doc_id'] for c in candidates})!=len(candidates):raise ValueError('Duplicate candidate')
        tokenizer=self.tokenizer
        # Explicit budgets prevent a long Kannada narrative from swallowing the passage.
        query_tokens=tokenizer.encode(facts,add_special_tokens=False)
        query=tokenizer.decode(query_tokens[:256],skip_special_tokens=True)
        pairs=[];owners=[];kinds=[]
        for i,c in enumerate(candidates):
            for kind,passage in legal_passages(c.get('text',''),c.get('title','')):
                tokens=tokenizer.encode(passage,add_special_tokens=False)[:224]
                pairs.append((query,tokenizer.decode(tokens,skip_special_tokens=True)))
                owners.append(i);kinds.append(kind)
        scores=[]
        for start in range(0,len(pairs),batch_size):
            encoded=tokenizer(pairs[start:start+batch_size],padding=True,truncation=True,max_length=512,return_tensors='pt').to(self.device)
            with self.torch.inference_mode():
                scores.extend(self.model(**encoded).logits.reshape(-1).float().cpu().tolist())
        if not np.isfinite(scores).all():raise ValueError('Non-finite cross-encoder score')
        best={}
        for i,kind,s in zip(owners,kinds,scores):
            if i not in best or s>best[i][0]:best[i]=(s,kind)
        if len(best)!=len(candidates):raise ValueError('A candidate has no judgment text')
        return [dict(doc_id=c['doc_id'],cross_score=best[i][0],best_passage_kind=best[i][1],
                     query_tokens=len(query_tokens),query_truncated=len(query_tokens)>256)
                for i,c in enumerate(candidates)]
