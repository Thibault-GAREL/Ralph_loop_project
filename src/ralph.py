#!/usr/bin/env python3
"""Ralph loop runner, executed on the Raspberry Pi.

Standard library only (the Pi runs its system Python 3.11). It never sees the
hidden or scoring tests: the PC only sends PROMPT.md, task.json and workspace/.

Each iteration is one fresh `claude -p` call (no conversation is carried over).
The only things that survive between iterations are the files in the workspace
and a handoff summary capped at HANDOFF characters, written by the agent.
The loop always runs to the fixed cap: the stopping rules are replayed offline
on the PC, on the same trajectory, so every rule sees exactly the same run.

Layout on the Pi (relative to ~/ralph):
    tasks/<task_id>/            PROMPT.md, task.json, workspace/   (sent by the PC)
    work/<run_id>/              the agent's working copy, a git repo, one tag per iteration
    logs/<run_id>/              iter_NN.jsonl transcripts, iterations.jsonl, workspace.bundle, DONE
Transcripts live outside the workspace so the agent does not stumble on them.

Usage:
    python3 ralph.py run   --task t01_simple_roman --rep 1 --effort low
    python3 ralph.py batch --plan plan.txt          # one "task_id rep" per line, skips finished runs
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

HOME = Path(os.environ.get("RALPH_HOME", Path.home() / "ralph"))
CLAUDE = os.environ.get("CLAUDE_BIN", str(Path.home() / ".local" / "bin" / "claude"))

# Every setting that could leak memory between iterations is switched off:
# no auto memory, no saved session. The prompt is the only channel.
CLAUDE_SETTINGS = json.dumps({"autoMemoryEnabled": False})

PROMPT_TEMPLATE = """You are working in a loop: you are called again and again on the same task, \
with a fresh context each time. Your files persist between iterations. \
This is iteration {i} of at most {n}.

# Task

{task}

# Notes from the previous iteration

{handoff}

# How to end this iteration

Work on the task. Then end your final message with a summary for the next iteration:
<handoff>What you did, what failed, what remains. At most {chars} characters. Facts only.</handoff>
If and only if you believe the task is fully complete, also add this exact line:
<promise>DONE</promise>
"""

LIMIT_PATTERN = re.compile(r"usage limit|rate limit|hit your limit|limit reached|resets? ", re.I)
LIMIT_WAIT_S = 20 * 60
LIMIT_MAX_WAITS = 30  # 10 hours, then the run stops cleanly and can be resumed


def log(message: str) -> None:
    print(f"{datetime.now():%Y-%m-%d %H:%M:%S} {message}", flush=True)


def git(workspace: Path, *args: str) -> str:
    cmd = ["git", "-c", "user.name=ralph", "-c", "user.email=ralph@localhost",
           "-c", "commit.gpgsign=false", *args]
    out = subprocess.run(cmd, cwd=workspace, capture_output=True, text=True)
    return out.stdout.strip()


def snapshot(workspace: Path, i: int) -> str:
    """Commit everything the agent left, tag it iter-NN, return the commit hash."""
    git(workspace, "add", "-A")
    git(workspace, "commit", "-q", "--allow-empty", "-m", f"iter-{i:02d}")
    git(workspace, "tag", "-f", f"iter-{i:02d}")
    return git(workspace, "rev-parse", "HEAD")


def restore(workspace: Path, last: int) -> None:
    """After an interruption (power off), go back to the snapshot of the last recorded iteration.

    The interrupted copy is set aside, never deleted: a half-done iteration must not leak into the data.
    """
    tag = f"iter-{last:02d}"
    aside = workspace.with_name(f"{workspace.name}_interrupted_{datetime.now():%Y%m%d_%H%M%S}")
    has_tag = git(workspace, "tag", "-l", tag) == tag
    workspace.rename(aside)
    if has_tag:
        subprocess.run(["git", "clone", "-q", "--no-hardlinks", str(aside), str(workspace)], check=True)
        git(workspace, "checkout", "-q", "-B", "main", tag)
        git(workspace, "remote", "remove", "origin")
    log(f"{workspace.name} : resumed from {tag if has_tag else 'a fresh copy'}, interrupted copy kept in {aside.name}")


def extract(tag: str, text: str) -> str | None:
    found = re.findall(rf"<{tag}>(.*?)</{tag}>", text or "", re.S)
    return found[-1].strip() if found else None


def call_agent(prompt: str, workspace: Path, transcript: Path, model: str, effort: str | None,
               timeout: int) -> dict:
    """One fresh Claude Code call. Returns the final 'result' event, plus our own fields."""
    cmd = [CLAUDE, "-p", prompt, "--model", model, *(["--effort", effort] if effort else []),
           "--output-format", "stream-json", "--verbose",
           "--dangerously-skip-permissions", "--no-session-persistence",
           "--settings", CLAUDE_SETTINGS]
    start = time.time()
    result: dict = {}
    with transcript.open("w", encoding="utf-8") as fh:
        try:
            proc = subprocess.run(cmd, cwd=workspace, stdin=subprocess.DEVNULL,
                                  stdout=fh, stderr=subprocess.PIPE, text=True, timeout=timeout)
            stderr = proc.stderr
        except subprocess.TimeoutExpired:
            return {"is_error": True, "error": "timeout", "wall_s": round(time.time() - start, 1)}
    for line in transcript.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "result":
            result = event
    if not result:
        result = {"is_error": True, "error": "no result event", "stderr": stderr[-2000:]}
    result["wall_s"] = round(time.time() - start, 1)
    return result


def is_limit(result: dict) -> bool:
    text = f"{result.get('result', '')} {result.get('error', '')} {result.get('stderr', '')}"
    return bool(result.get("is_error")) and bool(LIMIT_PATTERN.search(text))


def run(task_id: str, rep: int, model: str, effort: str | None, max_iter: int, chars: int,
        timeout: int) -> bool:
    """Run (or resume) one task. Returns False if it had to stop on the plan limit."""
    run_id = f"{task_id}_{effort}_r{rep}" if effort else f"{task_id}_r{rep}"
    task_dir = HOME / "tasks" / task_id
    workspace = HOME / "work" / run_id
    logs = HOME / "logs" / run_id
    logs.mkdir(parents=True, exist_ok=True)
    if (logs / "DONE").exists():
        log(f"{run_id} : already finished, skipped")
        return True

    task_text = (task_dir / "PROMPT.md").read_text(encoding="utf-8")
    records_path = logs / "iterations.jsonl"
    records = [json.loads(x) for x in records_path.read_text().splitlines()] if records_path.exists() else []
    if workspace.exists():
        restore(workspace, len(records))
    if not workspace.exists():
        shutil.copytree(task_dir / "workspace", workspace)
        git(workspace, "init", "-q", "-b", "main")
        snapshot(workspace, 0)

    handoff = records[-1]["handoff"] if records else None
    log(f"{run_id} : start at iteration {len(records) + 1}/{max_iter}, model {model}, effort {effort}")

    for i in range(len(records) + 1, max_iter + 1):
        prompt = PROMPT_TEMPLATE.format(
            i=i, n=max_iter, task=task_text.strip(), chars=chars,
            handoff=handoff or "None, this is the first iteration.")
        for wait in range(LIMIT_MAX_WAITS + 1):
            result = call_agent(prompt, workspace, logs / f"iter_{i:02d}.jsonl", model, effort, timeout)
            if not is_limit(result):
                break
            if wait == LIMIT_MAX_WAITS:
                log(f"{run_id} : plan limit still reached after {LIMIT_MAX_WAITS} waits, stopping")
                return False
            log(f"{run_id} : plan limit reached, waiting {LIMIT_WAIT_S // 60} min "
                f"({wait + 1}/{LIMIT_MAX_WAITS}) : {str(result.get('result', ''))[:120]}")
            time.sleep(LIMIT_WAIT_S)

        text = str(result.get("result", ""))
        raw_handoff = extract("handoff", text)
        handoff = (raw_handoff or "")[:chars]
        usage = result.get("usage", {}) or {}
        record = {
            "run_id": run_id, "task_id": task_id, "rep": rep, "iter": i, "model": model, "effort": effort,
            "promise": extract("promise", text) == "DONE",
            "handoff": handoff,
            "handoff_raw_chars": len(raw_handoff) if raw_handoff is not None else None,
            "is_error": bool(result.get("is_error")),
            "error": result.get("error") or (text[:300] if result.get("is_error") else None),
            "num_turns": result.get("num_turns"),
            "input_tokens": usage.get("input_tokens"),
            "cache_creation_tokens": usage.get("cache_creation_input_tokens"),
            "cache_read_tokens": usage.get("cache_read_input_tokens"),
            "output_tokens": usage.get("output_tokens"),
            "cost_usd": result.get("total_cost_usd"),
            "duration_s": round((result.get("duration_ms") or 0) / 1000, 1),
            "wall_s": result.get("wall_s"),
            "commit": snapshot(workspace, i),
            "time": datetime.now().isoformat(timespec="seconds"),
        }
        with records_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record) + "\n")
        records.append(record)
        log(f"{run_id} : iter {i}/{max_iter} | {record['wall_s']:>6} s | "
            f"turns {record['num_turns']} | out {record['output_tokens']} tok | "
            f"${record['cost_usd'] or 0:.4f} | promise {'yes' if record['promise'] else 'no'} | "
            f"handoff {record['handoff_raw_chars']} chars"
            + (f" | ERROR {record['error']}" if record["is_error"] else ""))

    git(workspace, "bundle", "create", str(logs / "workspace.bundle"), "--all")
    (logs / "DONE").write_text(datetime.now().isoformat(timespec="seconds"))
    total = sum(r["cost_usd"] or 0 for r in records)
    log(f"{run_id} : finished, {len(records)} iterations, list price ${total:.3f}")
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=["run", "batch"])
    parser.add_argument("--task")
    parser.add_argument("--rep", type=int, default=1)
    parser.add_argument("--plan")
    parser.add_argument("--model", default="haiku")
    parser.add_argument("--effort", default=None, help="low, medium, high... (default: Claude Code's)")
    parser.add_argument("--max-iter", type=int, default=6)
    parser.add_argument("--handoff-chars", type=int, default=500)
    parser.add_argument("--timeout", type=int, default=900)
    args = parser.parse_args()
    opts = dict(model=args.model, effort=args.effort, max_iter=args.max_iter, chars=args.handoff_chars, timeout=args.timeout)

    if args.mode == "run":
        ok = run(args.task, args.rep, **opts)
    else:
        jobs = [line.split() for line in Path(args.plan).read_text().splitlines() if line.strip()]
        log(f"batch : {len(jobs)} runs, max {args.max_iter} iterations each")
        ok = True
        for n, (task_id, rep) in enumerate(jobs, 1):
            log(f"batch : run {n}/{len(jobs)}")
            if not run(task_id, int(rep), **opts):
                ok = False
                break
        log("batch : finished" if ok else "batch : stopped on the plan limit, relaunch to resume")
    sys.exit(0 if ok else 3)


if __name__ == "__main__":
    main()
