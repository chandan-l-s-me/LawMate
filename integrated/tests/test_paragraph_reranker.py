import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from paragraph_reranker import ParagraphReranker,paragraphs

class ParagraphTests(unittest.TestCase):
    def test_late_reasoning_reachable(self):
        chunks=paragraphs('header '*400+'important holding')
        self.assertIn('important holding',chunks[-1])
    def test_only_supplied_candidates(self):
        class Model:
            def predict(self,pairs,**kwargs):return [len(p[1]) for p in pairs]
        r=ParagraphReranker.__new__(ParagraphReranker);r.model=Model()
        out=r.rerank('facts',[{'doc_id':'a'},{'doc_id':'b'}],
            {'a':'short','b':'longer holding','hidden':'label'},
            lambda texts,prefix:np.ones((len(texts),2)))
        self.assertEqual([c['doc_id'] for c in out],['b','a'])
    def test_invalid_overlap(self):
        with self.assertRaises(ValueError):paragraphs('x',10,10)
