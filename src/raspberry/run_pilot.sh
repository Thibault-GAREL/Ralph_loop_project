#!/usr/bin/env bash
# Runs ON the Pi, from ~/ralph: every line "task_id rep condition" of a plan, with the cap of the reference runs.
#
#   bash run_pilot.sh start plan.txt    launch it detached (or relaunch it after a power cut, ralph.py resumes)
#   bash run_pilot.sh wait  plan.txt    exit 0 if it is over, else relaunch it when it is not running and exit 1
#
# Log: <plan>.log. End: <plan>.end, "finished" or "stopped: reason" (too many failed iterations).
# The agent runs in bwrap with ~/veilles hidden: the night watcher keeps a full copy of the project
# there, hidden and scoring tests included, and no agent may be able to read them.
set -u
cd "$(dirname "$0")" || exit 1
mode=$1 plan=$2 end="${2%.txt}.end" log="${2%.txt}.log" lock="$PWD/pilot.lock"
USER_NAME="$(id -un)"

cap() {
    case "$1" in
        [sarch][0-9]*) echo 8 ;;
        m[1-6]_*) echo 10 ;;
        m[7-9]_*|n[7-9]_*) echo 12 ;;
        *) echo "no cap known for $1" >&2; return 1 ;;
    esac
}

say() { echo "$(date '+%F %T') pilot : $*"; }

inside() {
    [ -z "$(ls -A "$HOME/veilles" 2> /dev/null)" ] || { say "stopped: ~/veilles is visible"; echo "stopped: ~/veilles is visible" > "$end"; exit 1; }
    total=$(grep -c . "$plan") n=0
    while read -r task rep condition <&3; do
        [ -n "$task" ] || continue
        n=$((n + 1))
        max=$(cap "$task") || { echo "stopped: no cap for $task" > "$end"; exit 1; }
        say "run $n/$total : $task r$rep $condition, cap $max"
        while true; do
            python3 ralph.py run --task "$task" --rep "$rep" --condition "$condition" --model haiku --effort low --max-iter "$max"
            code=$?
            [ $code -eq 3 ] || break       # 3: plan limit still reached, the run can be resumed
            sleep 1200
        done
        run="logs/${task}_low_${condition}_r${rep}"
        errors=$(grep -c '"is_error": true' "$run/iterations.jsonl" 2> /dev/null)
        if [ $code -ne 0 ] || [ "${errors:-0}" -ge 3 ]; then
            say "stopped at $run, code $code, ${errors:-0} failed iterations"
            echo "stopped: $run, code $code, ${errors:-0} failed iterations" > "$end"
            exit 1
        fi
    done 3< <(tr -d '\r' < "$plan")
    say "finished"
    echo finished > "$end"
}

case "$mode" in
    inside) inside ;;
    start)
        # clean environment: the night watcher sets CLAUDE_CONFIG_DIR and holds API keys, the agent must get neither
        env -i HOME="$HOME" USER="$USER_NAME" LOGNAME="$USER_NAME" SHELL=/bin/bash LANG="${LANG:-C.UTF-8}" \
            PATH=/usr/local/bin:/usr/bin:/bin:/usr/games \
            nohup setsid flock -n -o "$lock" bwrap --dev-bind / / --tmpfs "$HOME/veilles" --unshare-pid --proc /proc \
            --die-with-parent bash "$PWD/run_pilot.sh" inside "$plan" >> "$log" 2>&1 < /dev/null &
        ;;
    wait)
        tail -n 2 "$log" 2> /dev/null
        [ -f "$end" ] && { cat "$end"; exit 0; }
        flock -n "$lock" true && { bash "$0" start "$plan"; echo "relaunched"; }
        exit 1
        ;;
esac
