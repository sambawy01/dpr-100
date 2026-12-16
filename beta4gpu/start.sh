#!/bin/bash
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
export HOME="$(realpath ../colab-state)"
export PYTHONPATH="../libs:../b3lib:."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
py=/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python
sha256sum --quiet -c beta4gpu/baseline.sha256
"$py" -m beta4gpu.build ..
dir=$(mktemp -d "$HOME/job-XXXXXXXX")
echo "Authorize in your browser. Paste the code into this terminal only. Input is hidden."
state=$(stty -g)
trap 'stty "$state"' EXIT
stty -echo
env -u PYTHONPATH ../colab-venv/bin/colab run --timeout 1800 --gpu T4 "$HOME/run.py" | "$py" -m beta4gpu.collect "$dir/events.jsonl"
stty "$state"
"$py" -m beta4gpu.compare "$dir"
cat "$dir/comparison.csv"
