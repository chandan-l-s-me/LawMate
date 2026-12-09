import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from reasoning_reranker import legal_passages
class ReasoningTests(unittest.TestCase):
    def test_late_reasoning(self):
        text='header '*500+'evidence burden prosecution proved '*40+'FINAL ORDER'
        passages=dict(legal_passages(text))
        self.assertIn('evidence',passages['reasoning_cues'])
        self.assertTrue(passages['disposition'].endswith('FINAL ORDER'))
    def test_empty(self):self.assertEqual(legal_passages(''),[])
