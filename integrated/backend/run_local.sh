#!/bin/sh
# The local macOS numeric stack crashed with unrestricted native threading.
export OMP_NUM_THREADS="${OMP_NUM_THREADS:-1}"
export OPENBLAS_NUM_THREADS="${OPENBLAS_NUM_THREADS:-1}"
export TOKENIZERS_PARALLELISM=false
cd "$(dirname "$0")" || exit 1
exec "${LAWMATE_PYTHON:-python3}" -m uvicorn app:app --host 127.0.0.1 --port 8000 "$@"
