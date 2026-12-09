import sys,unittest
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'integrated/backend'))
from training_resampling import replication_indices,assert_group_separation,ResampledClassifier

class ResamplingTests(unittest.TestCase):
    def test_exact_replication(self):
        labels=np.array([0,1,1]);before=labels.copy()
        ids=replication_indices(labels,'duplicate_5x')
        np.testing.assert_array_equal(np.bincount(ids),[5,5,5])
        np.testing.assert_array_equal(labels,before)
    def test_negative_oversampling_preserves_positive_rows(self):
        ids=replication_indices([0,1,1],'negative_2x')
        np.testing.assert_array_equal(np.bincount(ids),[2,1,1])
    def test_duplicate_group_cannot_cross_split(self):
        with self.assertRaises(ValueError):assert_group_separation(['F01','F01'],['F01'])
    def test_rejects_leak_before_fitting(self):
        with self.assertRaises(ValueError):ResampledClassifier('extra_trees','duplicate_5x').fit(
            np.zeros((2,1)),np.array([0,1]),np.array(['F01','F01']),['F01'])
    def test_unknown_mode_rejected(self):
        with self.assertRaises(ValueError):replication_indices([0,1],'test_duplication')

if __name__=='__main__':unittest.main()
