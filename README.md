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

## Run the demo

```bash
cd ~/Projects/PW26_VRB_04_LawMate
sh integrated/demo/start_demo.sh --full   # model, backend :8000, web app :5173, 16 checks
sh integrated/demo/stop_demo.sh           # stop (add --all to stop Ollama too)
```

Then set **Retrieval settings → "Use the evaluated setting (α = 0.6)"** in the app. The
step-by-step demo guide is [integrated/demo/README.md](integrated/demo/README.md).

**Needs on the machine:** Ollama (holds the `legal-drafter` model; registered from
`Model/` on first run), Tesseract with Kannada (`kan`) data, poppler (`pdftoppm`,
`pdftotext`), Node.js, and the `multilingual-e5-large` embedding model in the Hugging Face
cache. The Python environment is `.venv-eval/` (Python 3.11).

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
