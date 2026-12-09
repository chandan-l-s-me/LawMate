#!/bin/sh
# Start everything the LawMate demo needs, check it, and open the app.
#
#   sh integrated/demo/start_demo.sh            # start + quick checks (~1 min)
#   sh integrated/demo/start_demo.sh --full     # also times a translation and a draft
#
# Starts only what is not already running: Ollama (drafting model), the FastAPI
# backend on :8000 and the React app on :5173. Logs go to integrated/demo/logs/.
# Stop with: sh integrated/demo/stop_demo.sh
set -eu
RETRIEVAL_ONLY=0
for arg in "$@"; do
  case "$arg" in
    --retrieval-only) RETRIEVAL_ONLY=1 ;;
    --full) ;;
    *) echo "Usage: sh integrated/demo/start_demo.sh [--full] [--retrieval-only]"; exit 1 ;;
  esac
done
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
PY="${LAWMATE_PYTHON:-$ROOT/.venv-eval/bin/python}"
LOGS="$ROOT/integrated/demo/logs"
mkdir -p "$LOGS"

say() { printf '\n\033[1m%s\033[0m\n' "$1"; }
wait_for() {  # wait_for <seconds> <command...>
  limit=$1; shift; n=0
  until "$@" >/dev/null 2>&1; do
    n=$((n + 1)); [ "$n" -ge "$limit" ] && return 1; sleep 1
  done
}

[ -x "$PY" ] || { echo "Python not found at $PY (set LAWMATE_PYTHON)"; exit 1; }

if [ "$RETRIEVAL_ONLY" = 0 ]; then
say "1/4  Drafting model (Ollama)"
command -v ollama >/dev/null || { echo "Install Ollama; see README.md"; exit 1; }
if ! curl -s localhost:11434/api/tags >/dev/null; then
  OLLAMA_KEEP_ALIVE=60m nohup ollama serve >"$LOGS/ollama.log" 2>&1 &
  wait_for 30 curl -s localhost:11434/api/tags || { echo "Ollama did not start; see $LOGS/ollama.log"; exit 1; }
fi
if ! ollama list | grep -q '^legal-drafter'; then
  [ -f "$ROOT/Model/legal-drafting-8b-q4_k_m.gguf" ] || { echo "Drafting model missing. Run scripts/setup.py or use --retrieval-only; see README.md"; exit 1; }
  echo "Registering legal-drafter from Model/Modelfile ..."
  (cd "$ROOT/Model" && ollama create legal-drafter -f Modelfile) || exit 1
fi
# Load the 4.9 GB model now, so the first translation does not pay for it.
curl -s localhost:11434/api/generate -d '{"model":"legal-drafter","prompt":"","keep_alive":"60m"}' >/dev/null
echo "Ollama ready, legal-drafter loaded"
else
  say "1/4  Retrieval-only mode (drafting and model translation unavailable)"
fi

say "2/4  Retrieval backend (http://localhost:8000)"
if curl -s localhost:8000/api/health | grep -q ready; then
  echo "Already running"
else
  # Work without internet when the embedding model is already cached.
  if [ -d "$HOME/.cache/huggingface/hub/models--intfloat--multilingual-e5-large" ]; then
    export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
  fi
  LAWMATE_PYTHON="$PY" nohup sh "$ROOT/integrated/backend/run_local.sh" >"$LOGS/backend.log" 2>&1 &
  wait_for 180 sh -c 'curl -s localhost:8000/api/health | grep -q ready' \
    || { echo "Backend did not become ready; see $LOGS/backend.log"; exit 1; }
fi
curl -s localhost:8000/api/health; echo

say "3/4  Web app (http://localhost:5173)"
if curl -s localhost:5173 >/dev/null; then
  echo "Already running"
else
  (cd "$ROOT/integrated/frontend" && exec nohup npm run dev -- --port 5173 --strictPort) \
    >"$LOGS/frontend.log" 2>&1 &
  wait_for 60 curl -s localhost:5173 || { echo "Web app did not start; see $LOGS/frontend.log"; exit 1; }
fi
echo "Web app ready"

say "4/4  Preflight checks"
status=0
if [ "$RETRIEVAL_ONLY" = 0 ]; then
  "$PY" "$ROOT/integrated/demo/preflight.py" "$@" || status=$?
else
  curl --fail -s http://localhost:8000/api/health || status=$?
fi

echo "Open http://localhost:5173 in your browser."
if command -v open >/dev/null; then open "http://localhost:5173" || true; fi
exit $status
