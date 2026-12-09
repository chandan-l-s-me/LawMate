import sys,unittest
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'evaluation'),str(Path(__file__).resolve().parents[1]/'backend')]
import numpy as np
from protected_fusion_experiment import fuse

class FusionTests(unittest.TestCase):
    def test_zero_weight_preserves_legacy(self):
        rows=[dict(fir_code='f',doc_id='a',ranks=[None,None,1]),dict(fir_code='f',doc_id='b',ranks=[None,None,None])]
        np.testing.assert_allclose(fuse(rows,[0,100],0),[1,0])
    def test_candidates_are_ranked_within_fir(self):
        rows=[dict(fir_code='a',doc_id='x',ranks=[None,None,1]),dict(fir_code='b',doc_id='y',ranks=[None,None,1])]
        np.testing.assert_allclose(fuse(rows,[-100,100],1),[1,1])
    def test_deterministic_ties(self):
        rows=[dict(fir_code='a',doc_id='y',ranks=[None,None,None]),dict(fir_code='a',doc_id='x',ranks=[None,None,None])]
        np.testing.assert_allclose(fuse(rows,[0,0],1),[.5,1])

if __name__=='__main__':unittest.main()
