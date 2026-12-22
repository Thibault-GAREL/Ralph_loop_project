#!/usr/bin/env bash
# Bring the logs of finished runs back from the Pi into outputs/runs/.
#   bash src/raspberry/pi_pull.sh t01_simple_roman_r1 [more run ids...]
set -euo pipefail
PI=/c/Users/garel/.claude/skills/thibault-raspberry/scripts/pi.sh
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
for run in "$@"; do
    bash "$PI" pull "ralph/logs/$run" "$ROOT/outputs/runs"
done
