import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'drafting'))
from grouped_split import grouped_split,validate_splits

class DraftGroupingTests(unittest.TestCase):
    def records(self):
        return [dict(fir_id=f'district/F{i}',facts_en=f'Incident {i}',document_type=t)
                for i in range(20) for t in ('complaint','bail')]
    def test_variants_and_duplicate_incidents_stay_together(self):
        rows=self.records()
        rows.append(dict(fir_id='alternate/F0',facts_en='  INCIDENT   0 ',document_type='bail'))
        parts=grouped_split(rows)
        validate_splits(parts)
        self.assertEqual(sum(map(len,parts)),41)
        assignments={r['fir_id']:i for i,p in enumerate(parts) for r in p}
        self.assertEqual(assignments['district/F0'],assignments['alternate/F0'])
        reversed_parts=grouped_split(list(reversed(rows)))
        self.assertEqual([{r['fir_id'] for r in p} for p in parts],
                         [{r['fir_id'] for r in p} for p in reversed_parts])
    def test_invalid_provenance_and_leak_rejected(self):
        with self.assertRaises(ValueError):grouped_split([dict(facts_en='x')])
        rows=self.records()
        with self.assertRaises(ValueError):validate_splits([[rows[0]],[rows[1]],[]])
        with self.assertRaises(ValueError):grouped_split(rows,ratios=(.8,.2,.2))
    def test_transitive_grouping(self):
        rows=self.records()
        rows += [dict(fir_id='district/F0',facts_en='bridge',document_type='bail'),
                 dict(fir_id='district/F1',facts_en='bridge',document_type='complaint')]
        parts=grouped_split(rows)
        assignments={r['fir_id']:i for i,p in enumerate(parts) for r in p}
        self.assertEqual(assignments['district/F0'],assignments['district/F1'])
if __name__=='__main__':unittest.main()

class FormattedFactsTests(unittest.TestCase):
    def test_metadata_differences_do_not_hide_duplicate_facts(self):
        a=dict(fir_id='A',input='Station: A\nFacts: One shared incident.')
        b=dict(fir_id='B',input='Station: B\nFacts: One shared incident.')
        with self.assertRaises(ValueError):
            validate_splits([[a],[b],[]])
