# LawMate live demo kit

Everything needed to run the demo on this laptop, offline.

## Start, check, stop

```bash
cd ~/Projects/PW26_VRB_04_LawMate
sh integrated/demo/start_demo.sh --full   # starts Ollama, backend :8000, web app :5173; 16 checks (~2 min)
sh integrated/demo/stop_demo.sh           # stops backend and web app (add --all to stop Ollama too)
```

`start_demo.sh` starts only what is not already running, preloads the drafting model,
runs `preflight.py` and opens http://localhost:5173. Expect **16/16 checks passed**.
Logs: `integrated/demo/logs/`.

After opening the app: **Retrieval settings → "Use the evaluated setting (α = 0.6)"**.
The interface default is 0.5 (as the paper states); the paper's results use 0.6. A page
reload resets it to 0.5. The sidebar header shows the current α.

## What is here

| Path | What it is |
|---|---|
| `firs/` | PDFs to drag into the app: 5 synthetic evaluation FIRs (SYN…) and 3 real FIRs held out of the index (REAL…) |
| `reviewed_facts/` | Corrected English facts for SYN25 and SYN13, to paste into the Draft tab after translating |
| `backup/reports/` | The full case report PDF for every demo FIR (α = 0.6), if the live service fails |
| `backup/drafts/` | Facts-preserving Word drafts (SYN25 complaint with corrected sections, SYN13 anticipatory bail) and one model-written draft |
| `backup/results_alpha_0.6.json` | Top judgments, section weights and similar FIRs for each demo FIR |
| `build_demo_samples.py` | Rebuilds `integrated/data/demo_samples.json` (the sidebar samples) and `firs/` |
| `make_backups.py` | Regenerates `backup/` from the running services |
| `preflight.py` | The 16 checks, including that the evaluation FIRs return the paper's rankings |

## If something fails

| Symptom | Fix |
|---|---|
| "Retrieval service offline" | Run `start_demo.sh` again; see `logs/backend.log` |
| Drafting shows Offline | `ollama serve` (or run `start_demo.sh`); facts-preserving drafts still work if you paste the facts, translation needs the model |
| Results differ from the paper | Check the sidebar shows α 0.60 |
| Upload fails | Click the same FIR in the sidebar, or open its PDF in `backup/reports/` |
| Everything down | Present from `backup/reports/` and `backup/drafts/` |

The pre-demo originals of the files changed for the demo are in the cloud backup (`archive/demo_prep_backup_2026-11-22/`).
