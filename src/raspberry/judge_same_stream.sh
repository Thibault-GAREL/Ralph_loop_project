#!/usr/bin/env bash
# One of N parallel streams of the Haiku judge (through the Pi) over the runs listed in a file.
# A run is judged only once its scores file exists (its workspace is then free), failed calls are retried.
#   bash src/raspberry/judge_same_stream.sh runs.txt 0 3
cd "$(dirname "$0")/../.." || exit 1
PY=/c/0-Code_py_temp/pytorch_py312/Scripts/python.exe
list=$1; k=$2; n=$3
mapfile -t runs < <(awk -v k="$k" -v n="$n" '(NR - 1) % n == k' "$list")
stamp() { while IFS= read -r l; do echo "$(date '+%F %T') $l"; done; }
for run in "${runs[@]}"; do
    dir="outputs/runs/$run"
    until ls "$dir"/scores*.jsonl > /dev/null 2>&1; do sleep 30; done
    if [ -f "$dir/judge_same.jsonl" ] && ! grep -q '"ERROR"' "$dir/judge_same.jsonl"; then continue; fi
    echo "== juge haiku $run" | stamp
    $PY -m src.judge --run "$dir" --judge judge_same 2>&1 | stamp
done
echo "termine" | stamp
