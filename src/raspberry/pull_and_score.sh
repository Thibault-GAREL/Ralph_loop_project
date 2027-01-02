#!/usr/bin/env bash
# Pull the finished runs of the Pi whose id starts with one of the prefixes, and score the new ones.
#   bash src/raspberry/pull_and_score.sh m n
cd "$(dirname "$0")/../.." || exit 1
PY=/c/0-Code_py_temp/pytorch_py312/Scripts/python.exe
PI=/c/Users/garel/.claude/skills/thibault-raspberry/scripts/pi.sh
pattern="^($(echo "$@" | tr ' ' '|'))"
for run in $(bash "$PI" run 'cd ~/ralph/logs && for d in */; do [ -f "$d/DONE" ] && echo "${d%/}"; done' | grep -E "$pattern"); do
    ls "outputs/runs/$run"/scores*.jsonl > /dev/null 2>&1 && continue
    bash src/raspberry/pi_pull.sh "$run" > /dev/null 2>&1 && $PY -m src.score --run "outputs/runs/$run" 2>&1 | tail -1 | sed "s/^/$run /"
done
