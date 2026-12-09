import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
from hybrid_retrieval import citation_provisions, rank_candidates
from pipeline import IntegratedPipeline, normalise_section, sections_from_text

class RetrievalTests(unittest.TestCase):
    def test_statutory_candidate_outside_semantic_pool(self):
        rows = rank_candidates([.9,.8,.1], [set(),set(),{'IPC:302'}], {'IPC:302':1}, pool=1)
        self.assertEqual({r['pos'] for r in rows}, {0,2})
        self.assertEqual(rows[1]['candidate_source'], 'sections')
    def test_namespace(self):
        p = citation_provisions('Section 138 of the Negotiable Instruments Act and Section 302 IPC')
        self.assertIn('NI Act:138',p)
        self.assertNotIn('IPC:138',p)
    def test_no_cartesian_pairs(self):
        p = citation_provisions('Section 302 IPC. The Negotiable Instruments Act is also discussed.')
        self.assertNotIn('NI Act:302',p)
    def test_ties_use_semantic(self):
        r = rank_candidates([.1,.8,.9], [{'IPC:302'}]*3, {'IPC:302':1}, pool=1)
        self.assertEqual([x['pos'] for x in r], [2])
    def test_no_zero_statute_candidates(self):
        self.assertEqual(len(rank_candidates([.2,.1], [set(),set()], {}, pool=1)),1)
    def test_invalid_alignment(self):
        with self.assertRaises(ValueError): rank_candidates([1], [], {})
    def test_numeric_subsection(self): self.assertEqual(normalise_section('32(3)'), '32')
    def test_letter_subsection(self): self.assertEqual(normalise_section('304(A)'), '304A')
    def test_bns_text(self): self.assertEqual(sections_from_text('BNS 103'), {'302'})
    def test_special_act_declared(self):
        p = IntegratedPipeline.__new__(IntegratedPipeline)
        e = p.extract('IPC 138', '[Negotiable Instruments Act:{138}]')
        self.assertEqual(e.section_source,'declared')
        self.assertEqual(e.sections,[])
    def test_masked_empty_field_no_fallback(self):
        p = IntegratedPipeline.__new__(IntegratedPipeline)
        self.assertEqual(p.extract('IPC 302','[]').sections, [])

if __name__ == '__main__': unittest.main()
