import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from multisource_retrieval import feature_vector,MultiSourceRetriever

class MultiSourceTests(unittest.TestCase):
    def test_ratio_only_candidate_is_retrieved(self):
        f=feature_vector([None,None,None,1,None,None,None,None],{'acts':['IPC'],'sections':['302'],'doc_id':'train_1'})
        self.assertEqual(len(f),32)
        self.assertEqual(f[:3],[0,0,0])
        self.assertEqual(f[3],1)
        self.assertEqual(f[24],1)
    def test_invisible_candidate_rejected(self):
        with self.assertRaises(ValueError):feature_vector([None]*8,{})
    def test_invalid_rank_rejected(self):
        with self.assertRaises(ValueError):feature_vector([6]+[None]*7,{})
    def test_full_ratio_pool_forbidden_for_masked(self):
        retriever=MultiSourceRetriever.__new__(MultiSourceRetriever)
        with self.assertRaises(ValueError):retriever.retrieve('facts','[]','masked')

if __name__=='__main__':unittest.main()
