import unittest
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from facts_only_draft import build

class FactsOnlyTests(unittest.TestCase):
    def test_exact_account_including_long_input_and_negation(self):
        facts='No suspect was identified.\nThe motorcycle was missing. '+('Further supplied detail. '*400)
        for kind in ['criminal_complaint','anticipatory_bail']:
            r=build(kind,facts)
            self.assertEqual(r['text'][r['facts_start']:r['facts_end']],facts)
            self.assertIn('[ADVOCATE TO COMPLETE:',r['text'])
            self.assertNotIn('known to the complainant',r['text'])
            self.assertFalse(r['token_limit_reached'])
    def test_missing_facts_rejected(self):
        with self.assertRaises(ValueError):build('criminal_complaint',' ')
        with self.assertRaises(ValueError):build('unknown','facts')
if __name__=='__main__':unittest.main()
