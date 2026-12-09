import sys
import unittest
from pathlib import Path
from unittest.mock import patch,Mock
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
import drafting_model as model

class CompletionTests(unittest.TestCase):
    def test_translation_reports_both_input_and_generation_limits(self):
        response=Mock(status_code=200)
        response.json.return_value=dict(response='Some translated facts.',done_reason='length',eval_count=600)
        with patch.object(model.requests,'post',return_value=response):
            result=model.translate_with_metadata('ಪದ '*600)
        self.assertTrue(result['input_truncated'])
        self.assertTrue(result['token_limit_reached'])
        self.assertLessEqual(result['used_chars'],model.MAX_KANNADA_CHARS)
        self.assertEqual(result['text'],'Some translated facts.')
    def test_draft_reports_repetition_and_completion(self):
        args=dict(doc_type='criminal_complaint',ipc_sections='IPC 379',facts_en='A bicycle was stolen.',
                  police_station='Test PS',district='Test',date_str='2026-01-01',accused='Unknown',victim='Not specified')
        response=Mock(status_code=200)
        response.json.return_value=dict(response='1. One paragraph.\n\n2. One paragraph.',done_reason='length',eval_count=500)
        with patch.object(model.requests,'post',return_value=response):
            result=model.generate_draft_with_metadata(**args)
            text,count=model.generate_draft(**args)
        self.assertEqual(result['repeated_paragraphs_removed'],1)
        self.assertTrue(result['token_limit_reached'])
        self.assertEqual(count,1)
        self.assertEqual(text,result['text'])
    def test_unknown_completion_is_not_claimed_complete(self):
        response=Mock(status_code=200);response.json.return_value={'response':'text'}
        with patch.object(model.requests,'post',return_value=response):
            self.assertEqual(model._generate_result('prompt',5)['done_reason'],'unknown')
if __name__=='__main__':unittest.main()
