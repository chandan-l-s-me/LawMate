import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'integrated/backend'),str(ROOT/'integrated/evaluation')]
import pandas as pd
from precision_reranker import rerank,cross_features
from learned_reranker import query_hash
from precision_experiment import metrics

class PrecisionTests(unittest.TestCase):
    def test_fewer_results_cannot_inflate_precision(self):
        gold=pd.DataFrame([dict(fir_code='f',pair_id='p',grade=3.,relevant=True)])
        rows=[dict(fir_code='f',pair_id='p',doc_id='d')]
        result=metrics(rows,[1],gold,'m','full')[0]
        self.assertEqual(result['precision5'],.2)
        self.assertEqual(result['returned'],1)
    def test_ungraded_not_zero(self):
        gold=pd.DataFrame([dict(fir_code='f',pair_id='p',grade=3.,relevant=True)])
        with self.assertRaises(ValueError):metrics([dict(fir_code='f',pair_id='new',doc_id='x')],[1],gold,'m','full')
    def test_cross_ranks_use_only_current_candidates(self):
        c=[dict(doc_id='b',features=[],cross_score=1.),dict(doc_id='a',features=[],cross_score=1.)]
        result=cross_features(c)
        self.assertEqual(result,[[1.,0.],[1.,1.]])
    def test_training_query_rejected(self):
        bundle=dict(condition='full',training_query_hashes=[query_hash('same facts')])
        with self.assertRaises(ValueError):rerank(bundle,'same facts',[],'full')
    def test_invalid_source_rank_rejected(self):
        bundle=dict(condition='full',training_query_hashes=[])
        with self.assertRaises(ValueError):rerank(bundle,'new facts',[dict(doc_id='x',ranks=[0,None,None])],'full')
    def test_wrong_condition_rejected(self):
        with self.assertRaises(ValueError):rerank(dict(condition='full'),'facts',[],'masked')

if __name__=='__main__':unittest.main()
