#!/usr/bin/env bash
# Score pulled runs, export the Qwen prompts for Kaggle, then run the Haiku judge through the Pi.
# One step after the other: they share the same workspace copies. Finished files are skipped,
# and failed judge calls are asked again, so the script can be relaunched after an interruption.
#   bash src/raspberry/score_and_judge.sh 'outputs/runs/*_low_r[23]'
cd "$(dirname "$0")/../.." || exit 1
PY=/c/0-Code_py_temp/pytorch_py312/Scripts/python.exe
stamp() { while IFS= read -r l; do echo "$(date '+%F %T') $l"; done; }
for r in $1; do ls "$r"/scores*.jsonl > /dev/null 2>&1 || { echo "== score $(basename "$r")"; $PY -m src.score --run "$r" 2>&1; }; done | stamp
$PY -m src.judge export 2>&1 | stamp
for r in $1; do { [ -f "$r/judge_same.jsonl" ] && ! grep -q '"ERROR"' "$r/judge_same.jsonl"; } || { echo "== juge haiku $(basename "$r")"; $PY -m src.judge --run "$r" --judge judge_same 2>&1; }; done | stamp
echo "termine" | stamp
