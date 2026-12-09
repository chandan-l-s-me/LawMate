"""Install LawMate on macOS/Linux/WSL with Python 3.11; run from any directory."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request
import venv

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / 'Model/legal-drafting-8b-q4_k_m.gguf'
SHA256 = '5050b43f04a816593b380e97cc26a00ce763789f491961874dce79f487c74236'


def run(*args, cwd=ROOT):
    subprocess.run([str(a) for a in args], cwd=cwd, check=True)


def verify_model(path):
    with path.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    if digest != SHA256:
        raise RuntimeError(f'{path.name}: checksum mismatch; obtain the original LawMate model.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model-url', default=os.environ.get('LAWMATE_MODEL_URL'),
                        help='HTTPS download URL for the original LawMate GGUF')
    parser.add_argument('--retrieval-only', action='store_true',
                        help='Install search and PDF ingestion without the drafting model')
    args = parser.parse_args()
    if sys.version_info[:2] != (3, 11) or os.name == 'nt':
        parser.error('Use Python 3.11 on macOS, Linux, or Windows WSL2 (see README).')
    required = ['node', 'npm', 'tesseract', 'pdftoppm', 'pdftotext', 'curl']
    if not args.retrieval_only:
        required.append('ollama')
    missing = [name for name in required if not shutil.which(name)]
    if missing:
        parser.error('Install system prerequisites first: ' + ', '.join(missing))
    node = subprocess.check_output(['node', '--version'], text=True).strip()
    if tuple(map(int, node.lstrip('v').split('.')[:2])) < (22, 12):
        parser.error('Node.js 22.12 or newer is required.')
    langs = subprocess.check_output(['tesseract', '--list-langs'], text=True)
    if 'kan' not in langs.split():
        parser.error('Install Tesseract Kannada language data (see README).')
    if not args.retrieval_only and not MODEL.exists() and not args.model_url:
        parser.error('Drafting model missing. Place the original GGUF in Model/, supply '
                     '--model-url HTTPS_URL, or use --retrieval-only. See README.')
    if not args.retrieval_only:
        if not MODEL.exists():
            if not args.model_url.startswith('https://'):
                parser.error('--model-url must use HTTPS.')
            partial = MODEL.with_suffix('.gguf.part')
            print('Downloading the 4.9 GB drafting model…', flush=True)
            try:
                with urllib.request.urlopen(args.model_url, timeout=120) as source, partial.open('wb') as target:
                    shutil.copyfileobj(source, target)
                verify_model(partial)
                partial.replace(MODEL)
            finally:
                partial.unlink(missing_ok=True)
        else:
            verify_model(MODEL)
    env = ROOT / '.venv-eval'
    if not (env / 'bin/python').exists():
        venv.EnvBuilder(with_pip=True).create(env)
    python = env / 'bin/python'
    run(python, '-m', 'pip', 'install', '-r', ROOT / 'requirements-runtime.txt')
    run('npm', 'ci', cwd=ROOT / 'integrated/frontend')
    print('Downloading/caching the retrieval model (internet required on first install)…', flush=True)
    run(python, '-c', 'from sentence_transformers import SentenceTransformer; '
        'SentenceTransformer("intfloat/multilingual-e5-large", device="cpu")')
    flag = ' --retrieval-only' if args.retrieval_only else ''
    print(f'\nSetup complete. Run: sh integrated/demo/start_demo.sh{flag}')


if __name__ == '__main__':
    try:
        main()
    except (RuntimeError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f'Setup failed: {exc}')
