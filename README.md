# LawMate

**An AI-Powered Precedent Retrieval and Legal Drafting Support System for Lawyers**

|            |                                                                                                                                                                          |
| ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Project ID | PW26_VRB_04                                                                                                                                                              |
| Course     | UE23CS441A, Capstone Project, PES University                                                                                                                             |
| Guide      | V R Badri Prasad                                                                                                                                                         |
| Team       | B M Krupa, Bhavini Shrutha M, Brinda S, Chandan L S                                                                                                                      |
| Paper      | *LawMate: Cross-Lingual Legal Judgment Retrieval and Document Drafting Using Kannada First Information Reports* ([docs/paper](docs/paper/LawMate_IEEE_Paper_Final.tex)) |

LawMate takes a Kannada police FIR and returns:

1. the 5 most similar FIRs from an index of 1,725 Karnataka FIRs,
2. weighted IPC sections voted by those FIRs (the FIR's own sections count in full),
3. ranked English judgments from a corpus of 4,210 Indian judgments (semantic similarity fused with section coverage),
4. a court draft (criminal complaint or anticipatory bail) from a locally run, fine-tuned 8B model, with a facts-preserving mode.

## Install and run

Supported installation path: **Python 3.11**, **Node.js 22.12+**, and macOS or
Ubuntu Linux. On Windows, use Ubuntu in **WSL2** and run all commands inside WSL;
install Ollama inside WSL too. Native Windows setup is not covered by the launcher.
Plan for at least **16 GB RAM** and **25 GB free disk space** for dependencies,
model downloads and Ollama's imported model. CPU inference works but can be slow.
These are planning estimates; Linux/WSL have not yet been tested end to end.

### 1. Install system prerequisites

macOS (with Homebrew installed):

```bash
brew install python@3.11 node ollama tesseract tesseract-lang poppler
```

Ubuntu / WSL2:

```bash
sudo apt-get update
sudo apt-get install -y git curl python3.11 python3.11-venv tesseract-ocr tesseract-ocr-kan poppler-utils lsof
```

Python 3.11 availability depends on your Ubuntu release; install it separately if
it is not in your distribution's repositories. Install Node.js 22.12+ from
[nodejs.org](https://nodejs.org/) and Ollama from [ollama.com](https://ollama.com/).
Check `python3.11 --version`, `node --version`, `ollama --version`, and
`tesseract --list-langs` (the list must contain `kan`).

### 2. Download the repository and drafting model

```bash
git clone https://github.com/chandan-l-s-me/LawMate.git
cd LawMate
```

GitHub's **Code → Download ZIP** also works; extract it and open a terminal in the
extracted folder. The retrieval indexes, judgment corpus and report fonts are
already included; you do **not** need to rebuild the indexes or run the notebooks.

**Drafting model:** download `legal-drafting-8b-q4_k_m.gguf` (4,920,739,008 bytes)
from the [recorded Google Drive source](https://drive.google.com/file/d/1OyNkoYMWqOlAcPrFkmUFD35_5sLqkjkW/view).
This URL was recovered from the local file's download metadata; anonymous access
has not yet been verified. If it requests access or is unavailable, ask the
maintainer for a public copy, or use retrieval-only mode below. Place the file at:

```text
LawMate/Model/legal-drafting-8b-q4_k_m.gguf
```

If supplied through Google Drive, download the actual file in your browser and
place it at that path. A Drive sharing page is not a direct model download URL.
The installer checks this SHA-256 before using it:

```text
5050b43f04a816593b380e97cc26a00ce763789f491961874dce79f487c74236
```

### 3. Install and start

```bash
python3.11 scripts/setup.py
sh integrated/demo/start_demo.sh
```

Setup creates `.venv-eval`, installs the pinned application dependencies, runs
`npm ci`, and downloads `intfloat/multilingual-e5-large` into your Hugging Face
cache. The first installation needs internet and several GB of downloads. The
launcher imports the GGUF into Ollama as `legal-drafter`, starts the backend and
frontend, and runs preflight checks. Open **http://localhost:5173**.

If you have a direct HTTPS link to the original GGUF, setup can download it:

```bash
python3.11 scripts/setup.py --model-url 'https://YOUR-HOST/legal-drafting-8b-q4_k_m.gguf'
```

To try retrieval, FIR PDF ingestion and report export before obtaining the GGUF:

```bash
python3.11 scripts/setup.py --retrieval-only
sh integrated/demo/start_demo.sh --retrieval-only
```

This mode skips Ollama setup. Model-generated drafting and translation remain
unavailable unless you separately run the configured drafting model. After adding
the GGUF, rerun setup and the launcher without `--retrieval-only`.

To stop the web servers (requires `lsof`):

```bash
sh integrated/demo/stop_demo.sh
# Also stop the local Ollama server:
sh integrated/demo/stop_demo.sh --all
```

For the evaluated retrieval configuration, select **Retrieval settings → Use the
evaluated setting (α = 0.6)**. Run `sh integrated/demo/start_demo.sh --full` to also
check model translation and drafting. See [the demo guide](integrated/demo/README.md).

### Troubleshooting and development

- **Missing model:** obtain the exact GGUF above; the upstream Llama base model is
  not the project's fine-tuned drafting model.
- **Backend not ready:** inspect `integrated/demo/logs/backend.log`. The first
  model load may take longer on a slow machine. Check available memory and retry.
- **Missing Kannada OCR:** install the `kan` Tesseract language pack.
- **Port occupied:** stop the existing application on ports 8000/5173 before starting.
- **Dependency installation fails:** confirm Python 3.11 and a supported platform.
  The installer stops on errors; rerun it after fixing the reported prerequisite.

For development, start the backend with
`LAWMATE_PYTHON="$PWD/.venv-eval/bin/python" sh integrated/backend/run_local.sh`
and run `npm run dev` inside `integrated/frontend` in a second terminal.
`requirements-runtime.txt` contains the app's direct dependency pins;
`requirements.txt` adds optional research/training dependencies. MLX training is
limited to Apple Silicon. Offline reranker models are not required by the app.

## Folder layout

```
PW26_VRB_04_LawMate/
├── integrated/          LawMate application, the part that runs
│   ├── backend/         FastAPI service: pipeline, FIR PDF reading, drafting, reports
│   ├── frontend/        React + Vite interface
│   ├── artifacts/       judgment corpus and cross-lingual index (4,210 judgments)
│   ├── demo/            live-demo kit: start/stop, preflight checks, demo FIRs, fallbacks
│   ├── evaluation/      evaluation scripts, grading packets and results
│   │   └── grades/      Lawyergrading.xlsx, the graded workbook behind the paper's results
│   └── tests/           unit tests
├── fir_retrieval/       module 1: FIR-to-FIR retrieval (FIR index used by the app)
├── case_retrieval/      module 2: judgment corpus building and retrieval notebooks
├── drafting/            module 3: drafting-model fine-tuning notebooks
├── Model/               fine-tuned drafting model (GGUF, Q4_K_M) and Ollama Modelfile
├── YEARWISE-FIR/        FIR collection tools, the parser used at runtime, combined FIR tables
├── Synthetic FIR/       the 30 synthetic evaluation FIRs (PDF) and answer key
├── research_runs/       experiment outputs behind the paper's numbers
├── docs/
│   ├── paper/           final IEEE paper source (compile with XeLaTeX, e.g. on Overleaf)
│   ├── reports/         Phase 3 dissertation, Progress Review 3, project and results reports
│   ├── research_notes/  notes behind the research reports
│   ├── poster/          research poster
│   └── demo/            recorded project demo
├── requirements.txt
└── .venv-eval/          Python environment (hidden folder)
```

## Main results (from the paper)

On 30 synthetic Kannada FIRs, with judgments graded 0–3 by a lawyer:

| Method                                              | P@5   | nDCG@5 |
| --------------------------------------------------- | ----- | ------ |
| LawMate, fusion at α = 0.6 (what the app runs)     | 0.660 | 0.635  |
| Enhanced learned reranker (offline, not in the app) | 0.800 | 0.768  |

The running app reproduces the first row exactly; `integrated/demo/preflight.py` checks this.

## Data kept outside this folder

These were moved to the cloud backup (`PW26_VRB_04_LawMate_CloudBackup_2026-11-22.zip`)
because the app, the demo and the paper's results don't need them. See the README inside
that archive.

- Raw FIR PDFs downloaded from the KSP portal (`YEARWISE-FIR/FIRS-2021` … `FIRS-2026`). They
  are only needed to rebuild the FIR tables, `YEARWISE-FIR/rebuild_with_district_ids.py` or
  `integrated/demo/build_demo_samples.py`.
- Station-ID backups, the older ILPCSR-only judgment index, superseded drafts and old
  snapshots.

Not kept anywhere, because it can be downloaded again: the `BAAI/bge-reranker-v2-m3` model
used by offline reranker experiments. Its pinned revision is in
`research_runs/models/bge-reranker-v2-m3_revision.json`.
