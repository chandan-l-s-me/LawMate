"""Installer checks that do not download models or modify the real environment."""
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('lawmate_setup', Path(__file__).resolve().parents[2] / 'scripts/setup.py')
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)


class SetupTests(unittest.TestCase):
    def test_checksum_rejects_html_download(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'model.gguf'
            path.write_bytes(b'<html>Sign in to download</html>')
            with self.assertRaisesRegex(RuntimeError, 'checksum mismatch'):
                setup.verify_model(path)

    def test_checksum_accepts_exact_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'model.gguf'
            path.write_bytes(b'fixture model')
            with patch.object(setup, 'SHA256', hashlib.sha256(path.read_bytes()).hexdigest()):
                setup.verify_model(path)

    def test_retrieval_install_does_not_require_ollama_or_gguf(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / '.venv-eval/bin').mkdir(parents=True)
            (root / '.venv-eval/bin/python').touch()
            with patch.object(setup, 'ROOT', root), \
                 patch.object(setup, 'MODEL', root / 'missing.gguf'), \
                 patch.object(setup.sys, 'argv', ['setup.py', '--retrieval-only']), \
                 patch.object(setup.sys, 'version_info', (3, 11, 0)), \
                 patch.object(setup.shutil, 'which', side_effect=lambda n: None if n == 'ollama' else '/bin/' + n), \
                 patch.object(setup.subprocess, 'check_output', side_effect=['v22.12.0', 'eng\nkan\n']), \
                 patch.object(setup, 'run') as run, \
                 patch.object(setup, 'verify_model') as verify:
                setup.main()
                verify.assert_not_called()
                self.assertEqual(run.call_count, 3)
                self.assertIn('SentenceTransformer', run.call_args.args[-1])


if __name__ == '__main__':
    unittest.main()
