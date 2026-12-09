import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from pairwise_ranker import SingleSourceRanker

class PairwiseTests(unittest.TestCase):
    def test_learns_within_fir_order_and_rejects_overlap(self):
        x=np.array([[0],[1],[2],[0],[1],[2]],float)
        y=np.array([0,1,3,0,1,3]);groups=np.array(['a']*3+['b']*3)
        model=SingleSourceRanker('pairwise_1').fit(x,y,groups,['heldout'])
        self.assertTrue(np.all(np.diff(model.predict(x[:3]))>0))
        with self.assertRaises(ValueError):model.fit(x,y,groups,['a'])
    def test_no_preferences_rejected(self):
        with self.assertRaises(ValueError):
            SingleSourceRanker('pairwise_1').fit(np.array([[0],[1]]),[2,2],['a','a'],['b'])
if __name__=='__main__':unittest.main()
