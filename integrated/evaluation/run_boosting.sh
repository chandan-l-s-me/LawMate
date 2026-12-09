#!/bin/sh
project_root=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd) || exit 1
cd "$project_root" || exit 1
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
if [ "$(uname -s)" = Darwin ]; then
    omp_dir=$("$project_root/.venv-eval/bin/python" -c 'import sklearn,pathlib; print(pathlib.Path(sklearn.__file__).parent/".dylibs")') || exit 1
    export DYLD_LIBRARY_PATH="$omp_dir"
fi
exec "$project_root/.venv-eval/bin/python" "$@"
