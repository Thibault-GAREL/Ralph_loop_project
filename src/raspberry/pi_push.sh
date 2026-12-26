#!/usr/bin/env bash
# Send the agent-visible part of the tasks and the loop runner to the Raspberry Pi.
# Only PROMPT.md and workspace/ leave the PC: hidden tests, scoring tests, references,
# mutants, rubrics and task.json (which describes the traps) never reach the Pi.
#
#   bash src/raspberry/pi_push.sh [plan lines...]      e.g.  bash src/raspberry/pi_push.sh "t01_simple_roman 1"
#   a plan line is "task_id rep [condition]", see ralph.py for the conditions
set -euo pipefail
PI=/c/Users/garel/.claude/skills/thibault-raspberry/scripts/pi.sh
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
STAGE="$(mktemp -d)"
mkdir -p "$STAGE/ralph/tasks"
for task in "$ROOT"/data/tasks/*/; do
    [ -f "$task/PROMPT.md" ] && [ -d "$task/workspace" ] || continue
    id="$(basename "$task")"
    mkdir -p "$STAGE/ralph/tasks/$id"
    cp "$task/PROMPT.md" "$STAGE/ralph/tasks/$id/"
    cp -r "$task/workspace" "$STAGE/ralph/tasks/$id/"
done
cp "$ROOT/src/raspberry/ralph.py" "$ROOT/src/judge_prompt.py" "$ROOT/src/raspberry/run_pilot.sh" "$STAGE/ralph/"
: > "$STAGE/ralph/plan.txt"
for line in "$@"; do echo "$line" >> "$STAGE/ralph/plan.txt"; done
find "$STAGE" -name __pycache__ -prune -o -type f -print | sed "s|$STAGE/||" | sort
tar -C "$STAGE" -czf "$STAGE/ralph_bundle.tgz" ralph
bash "$PI" push "$STAGE/ralph_bundle.tgz" ralph_inbox
bash "$PI" run 'cd ~ && tar xzf ralph_inbox/ralph_bundle.tgz && echo "extrait dans ~/ralph" && cat ~/ralph/plan.txt'
