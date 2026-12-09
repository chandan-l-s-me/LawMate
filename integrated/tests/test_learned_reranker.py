import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from learned_reranker import features,rerank,query_hash,FEATURES

class LearnedTests(unittest.TestCase):
    def test_invisible_candidate_rejected(self):
        with self.assertRaises(ValueError):features([None,None,None],.5,set(),set(),{},'x')
    def test_act_namespace(self):
        x=features([1,None,None],.5,{'NI Act:138'},{'IPC:138'},{'IPC:138':1},'x')
        self.assertEqual(x[FEATURES.index('own_coverage')],0)
        self.assertEqual(x[FEATURES.index('weighted_coverage')],0)
    def test_training_query_rejected_before_model(self):
        bundle={'condition':'full','training_query_hashes':[query_hash('same facts')]}
        with self.assertRaises(ValueError):rerank(bundle,'same  facts',[],'full')
    def test_condition_cannot_cross(self):
        with self.assertRaises(ValueError):rerank({'condition':'full'},'text',[],'masked')
