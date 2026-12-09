import sys
import unittest
from pathlib import Path
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'evaluation'))
from score_hybrid_blind import score

class IntegrityTests(unittest.TestCase):
    def setUp(self):
        self.r=pd.DataFrame([dict(fir_code='f',doc_id='d',condition='full',method='m',rank=1)])
        self.g=pd.DataFrame([dict(fir_code='f',doc_id='d',lawyer_1=2,lawyer_2=3)])
    def test_perfect(self):self.assertEqual(score(self.r,self.g).ndcg5.iloc[0],1.)
    def test_unjudged(self):
        self.r.loc[0,'doc_id']='unjudged'
        with self.assertRaises(ValueError):score(self.r,self.g)
    def test_missing_grade(self):
        self.g.loc[0,'lawyer_1']=None
        with self.assertRaises(ValueError):score(self.r,self.g)
    def test_duplicate(self):
        with self.assertRaises(ValueError):score(pd.concat([self.r,self.r]),self.g)
    def test_original_grades_unchanged(self):
        old=self.g.copy(deep=True);score(self.r,self.g)
        pd.testing.assert_frame_equal(self.g,old)
