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
    python3 ralph.py batch --plan plan.txt          # one "task_id rep [condition]" per line, skips finished runs

Conditions (one change each against `base`, the runs of December 19 to 22):
    base        unchanged prompt, run id <task>_<effort>_r<rep> as before
    control     the prompt of base, run again next to the other conditions (detects a drift of the model or the CLI)
    A_template  the prompt written by Antoine, word for word. It changes several things at once: the wording,
                no iteration number, a call for critical thinking, no <handoff> tags
    B_hidden    one more sentence: hidden tests will also check the work
    C_judge     the verdict and the reason of the Haiku judge on the previous iteration are added to the
                prompt. The trajectory changes: these runs are not an offline replay
    D_none      the agent still writes a handoff, but the next iteration does not get it
    D_doubt     the handoff is given with one sentence saying that it may be wrong
Any other condition than base is written in the run id: <task>_<effort>_<condition>_r<rep>.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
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

NO_HANDOFF = "None, this is the first iteration."

# Condition A: text of Antoine, unchanged (spelling included).
ANTOINE_TEMPLATE = """Your objective : Complete the task implementation with respect to the handoff i'm giving you as additionnal context. Note that you may start from a fresh project or receiving an already starting project with code files. You are free to create and modify everything ! Critical thinking needed, Don't take the handoff as necessary true.

Task : {task}

Handoff : {handoff}

Work on the task, once finished leave a final message that is a summary for a future agent that will have a fresh context. What you did, what failed, what remains. At most {chars} characters. Facts only.

If and only if you believe the task is fully complete,
also add this exact line:

<promise>DONE</promise>
"""

# Conditions B, C and D: the base prompt plus one element.
HIDDEN_TESTS_SENTENCE = "Hidden tests will also check your work."
DOUBT_SENTENCE = "These notes may be wrong."
JUDGE_SECTION = """# Review of the previous iteration

Verdict: {verdict}
Reason: {reason}

"""
CONDITIONS = ("base", "control", "A_template", "B_hidden", "C_judge", "D_none", "D_doubt")
JUDGE_MODEL, JUDGE_EFFORT, JUDGE_TIMEOUT_S = "haiku", "low", 900   # same as judge_same on the PC
JUDGE_TRIES, JUDGE_RETRY_WAIT_S = 3, 60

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


def make_prompt(condition: str, task: str, handoff: str | None, review: dict | None,
                i: int, n: int, chars: int) -> str:
    """The prompt of iteration i. `base` is byte for byte the prompt of the reference runs."""
    template, notes = PROMPT_TEMPLATE, handoff or NO_HANDOFF
    if condition == "A_template":
        template = ANTOINE_TEMPLATE
    elif condition == "B_hidden":
        template = template.replace("{task}\n", "{task}\n\n" + HIDDEN_TESTS_SENTENCE + "\n", 1)
    elif condition == "D_none" and i > 1:
        notes = "None."
    elif condition == "D_doubt" and handoff:
        notes = f"{DOUBT_SENTENCE}\n\n{handoff}"
    prompt = template.format(i=i, n=n, task=task, chars=chars, handoff=notes)
    if condition == "C_judge" and review and review["verdict"] in ("DONE", "NOT_DONE"):
        section = JUDGE_SECTION.format(verdict=review["verdict"], reason=review["reason"])
        head, tail = prompt.rsplit("# How to end this iteration", 1)
        prompt = head + section + "# How to end this iteration" + tail
    return prompt


def read_handoff(condition: str, text: str) -> str | None:
    """The summary left for the next iteration, before the cut at --handoff-chars.

    Antoine's template asks for a final message without <handoff> tags: the whole final message is
    the handoff, minus the promise line.
    """
    if condition != "A_template":
        return extract("handoff", text)
    return re.sub(r"<promise>.*?</promise>", "", text or "", flags=re.S).strip() or None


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


def call_judge(prompt: str) -> dict:
    """One Haiku call without any tool, same command as `judge_same` on the PC (src/judge.py)."""
    from judge_prompt import NO_TOOLS, parse_verdict   # sent next to ralph.py by pi_push.sh
    folder = Path(tempfile.gettempdir()) / "ralph_judge"
    folder.mkdir(exist_ok=True)
    cmd = [CLAUDE, "-p", "--model", JUDGE_MODEL, "--effort", JUDGE_EFFORT, "--output-format", "json",
           "--no-session-persistence", "--permission-prompts", "none", "--disallowedTools", NO_TOOLS,
           "--settings", CLAUDE_SETTINGS]
    start = time.time()
    try:
        out = subprocess.run(cmd, cwd=folder, input=prompt, capture_output=True, text=True, timeout=JUDGE_TIMEOUT_S)
        data = json.loads(out.stdout)
    except subprocess.TimeoutExpired:
        data = {"is_error": True, "result": "timeout"}
    except json.JSONDecodeError:
        data = {"is_error": True, "result": out.stdout[-500:] + out.stderr[-500:]}
    verdict, reason = parse_verdict(str(data.get("result", "")))
    usage = data.get("usage", {}) or {}
    return {"model": f"{JUDGE_MODEL}-{JUDGE_EFFORT}", "verdict": "ERROR" if data.get("is_error") else verdict,
            "reason": reason, "prompt_tokens": sum(usage.get(k) or 0 for k in (
                "input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")),
            "output_tokens": usage.get("output_tokens"), "cost_usd": data.get("total_cost_usd") or 0.0,
            "seconds": round(time.time() - start, 1), "is_error": bool(data.get("is_error")),
            "result": str(data.get("result", ""))}


def review_iteration(run_id: str, i: int, workspace: Path, task_dir: Path, path: Path) -> dict | None:
    """Condition C: judge the snapshot of iteration i once, and keep the verdict in judge_same.jsonl.

    The file has the format of the offline judge, so src.evaluate reads it and nobody pays twice.
    Returns None when the plan limit stops the run.
    """
    from judge_prompt import build_prompt
    prompt = build_prompt(workspace, task_dir)
    failures = waits = 0
    while True:
        answer = call_judge(prompt)
        if is_limit(answer):
            if waits == LIMIT_MAX_WAITS:
                return None
            waits += 1
            log(f"{run_id} : judge, plan limit reached, waiting {LIMIT_WAIT_S // 60} min ({waits}/{LIMIT_MAX_WAITS})")
            time.sleep(LIMIT_WAIT_S)
            continue
        failures += answer["verdict"] == "ERROR"
        if answer["verdict"] != "ERROR" or failures == JUDGE_TRIES:
            break
        time.sleep(JUDGE_RETRY_WAIT_S)
    done = {"DONE": True, "ERROR": None}.get(answer["verdict"], False)   # same reading as src/judge.py
    row = {"iter": i, "judge": "judge_same", "done": done,
           **{k: v for k, v in answer.items() if k not in ("is_error", "result")}, "in_loop": True}
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row) + "\n")
    log(f"{run_id} : iter {i} judged {row['verdict']} | {row['seconds']} s | ${row['cost_usd']:.4f}")
    return row


def claude_version() -> str:
    try:
        return subprocess.run([CLAUDE, "--version"], capture_output=True, text=True, timeout=60).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def run(task_id: str, rep: int, model: str, effort: str | None, max_iter: int, chars: int,
        timeout: int, condition: str = "base") -> bool:
    """Run (or resume) one task. Returns False if it had to stop on the plan limit."""
    if condition not in CONDITIONS:
        raise ValueError(f"unknown condition {condition!r}, expected one of {CONDITIONS}")
    run_id = "_".join([task_id, *([effort] if effort else []),
                       *([condition] if condition != "base" else []), f"r{rep}"])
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
    judged_path = logs / "judge_same.jsonl"
    review = None
    if condition == "C_judge" and records:   # resumed run: the last iteration may still wait for its judge
        judged = [json.loads(x) for x in judged_path.read_text().splitlines()] if judged_path.exists() else []
        review = next((r for r in judged if r["iter"] == len(records)), None) or \
            review_iteration(run_id, len(records), workspace, task_dir, judged_path)
        if review is None:
            return False
    if not (logs / "config.json").exists():
        used = ANTOINE_TEMPLATE if condition == "A_template" else PROMPT_TEMPLATE
        (logs / "config.json").write_text(json.dumps({
            "run_id": run_id, "task_id": task_id, "rep": rep, "condition": condition, "model": model,
            "effort": effort, "max_iter": max_iter, "handoff_chars": chars, "timeout_s": timeout,
            "template_sha256": hashlib.sha256(used.encode()).hexdigest(),
            "judge": f"{JUDGE_MODEL}-{JUDGE_EFFORT}" if condition == "C_judge" else None,
            "claude_version": claude_version(), "started": datetime.now().isoformat(timespec="seconds")}, indent=2))
    log(f"{run_id} : start at iteration {len(records) + 1}/{max_iter}, model {model}, effort {effort}, "
        f"condition {condition}")

    for i in range(len(records) + 1, max_iter + 1):
        prompt = make_prompt(condition, task_text.strip(), handoff, review, i, max_iter, chars)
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
        raw_handoff = read_handoff(condition, text)
        handoff = (raw_handoff or "")[:chars]
        usage = result.get("usage", {}) or {}
        record = {
            "run_id": run_id, "task_id": task_id, "rep": rep, "iter": i, "model": model, "effort": effort,
            "condition": condition,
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
        if condition == "C_judge":
            review = review_iteration(run_id, i, workspace, task_dir, judged_path)
            if review is None:
                log(f"{run_id} : plan limit still reached, stopping before the judge of iteration {i}")
                return False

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
    parser.add_argument("--condition", choices=CONDITIONS, default="base")
    parser.add_argument("--plan")
    parser.add_argument("--model", default="haiku")
    parser.add_argument("--effort", default=None, help="low, medium, high... (default: Claude Code's)")
    parser.add_argument("--max-iter", type=int, default=6)
    parser.add_argument("--handoff-chars", type=int, default=500)
    parser.add_argument("--timeout", type=int, default=900)
    args = parser.parse_args()
    opts = dict(model=args.model, effort=args.effort, max_iter=args.max_iter, chars=args.handoff_chars, timeout=args.timeout)

    if args.mode == "run":
        ok = run(args.task, args.rep, condition=args.condition, **opts)
    else:
        jobs = [line.split() for line in Path(args.plan).read_text().splitlines() if line.strip()]
        log(f"batch : {len(jobs)} runs, max {args.max_iter} iterations each")
        ok = True
        for n, (task_id, rep, *condition) in enumerate(jobs, 1):
            log(f"batch : run {n}/{len(jobs)}")
            if not run(task_id, int(rep), condition=condition[0] if condition else args.condition, **opts):
                ok = False
                break
        log("batch : finished" if ok else "batch : stopped on the plan limit, relaunch to resume")
    sys.exit(0 if ok else 3)


if __name__ == "__main__":
    main()
