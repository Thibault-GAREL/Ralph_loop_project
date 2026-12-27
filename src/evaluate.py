"""Evaluate pulled Ralph runs: score, judge, replay the stopping rules, log to MLflow.

For each run folder in outputs/runs/ (pulled from the Pi by src/raspberry/pi_pull.sh):
    1. scores        : visible, hidden and scoring tests at every iteration (src.score)
    2. judge.jsonl   : the cross-family judge at every iteration (src.judge), if reachable
    3. outcomes      : what each stopping rule would have delivered (src.rules)
    4. one MLflow run per Ralph run, per-iteration curves plus one metric per rule

    python -m src.evaluate                 # every run not evaluated yet
    python -m src.evaluate --all           # everything again (scores and judge are cached)
    python -m src.evaluate --all --only a c h r s   # only the one-shot runs
    python -m src.evaluate --no-mlflow     # replay only, no new MLflow run
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

from src.config import config
from src.judge import JUDGES, judge_run
from src.rules import Step, replay_all
from src.run_logger import RunLogger
from src.score import score_run, scores_path


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []


def final_message(transcript: Path) -> str | None:
    """Text of the last message of one iteration, or None without a transcript."""
    if not transcript.exists():
        return None
    text = None
    for line in transcript.read_text(encoding="utf-8", errors="replace").splitlines():
        if '"result"' in line:
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if event.get("type") == "result":
                text = str(event.get("result") or "")
    return text


def load_meta(run_dir: Path) -> list[dict]:
    """iterations.jsonl, with the promise read again: the prompt asks for an exact line.

    ralph.py also counted a tag quoted inside a sentence ("<promise>DONE</promise> is withheld because...").
    That happened only in condition A. The log keeps the first reading, nothing is rewritten.
    """
    meta = load_jsonl(run_dir / "iterations.jsonl")
    for m in meta:
        text = final_message(run_dir / f"iter_{m['iter']:02d}.jsonl")
        if text is not None:
            m["promise"] = bool(re.search(r"^[ \t]*<promise>\s*DONE\s*</promise>[ \t]*$", text, re.M))
    return meta


def build_steps(meta: list[dict], scores: list[dict], judges: dict[str, list[dict]]) -> list[Step]:
    by_iter = {s["iter"]: s for s in scores}
    verdicts = {name: {j["iter"]: j["done"] for j in rows} for name, rows in judges.items()}
    prices = {name: {j["iter"]: j.get("cost_usd") or 0.0 for j in rows} for name, rows in judges.items()}
    steps = []
    for m in meta:
        s = by_iter[m["iter"]]
        steps.append(Step(
            iter=m["iter"], promise=m["promise"],
            visible=s["visible"]["all_pass"], hidden=s["hidden"]["all_pass"],
            judge=verdicts.get("judge", {}).get(m["iter"]),
            judge_same=verdicts.get("judge_same", {}).get(m["iter"]), scoring=s["scoring"]["all_pass"],
            code_hash=s["code_hash"], cost_usd=m["cost_usd"] or 0.0,
            judge_cost_usd=prices.get("judge", {}).get(m["iter"], 0.0),
            judge_same_cost_usd=prices.get("judge_same", {}).get(m["iter"], 0.0),
            judge_in_loop=m.get("condition") == "C_judge",
            tokens=sum(m.get(k) or 0 for k in ("input_tokens", "cache_creation_tokens",
                                                 "cache_read_tokens", "output_tokens")),
        ))
    return steps


def rate(result: dict) -> float:
    return result["passed"] / result["total"] if result["total"] else 0.0


def evaluate(run_dir: Path, use_judge: bool, log: bool = True) -> list[dict]:
    meta = load_meta(run_dir)
    task = json.loads((config.TASKS_DIR / meta[0]["task_id"] / "task.json").read_text(encoding="utf-8"))
    print(f"{run_dir.name} ({task['type']})", flush=True)
    scored = scores_path(run_dir)
    scores = load_jsonl(scored) if scored else score_run(run_dir)
    judges: dict[str, list[dict]] = {}
    for name in JUDGES:
        if not use_judge:   # no new call, but the verdicts already written count (condition C: judge inside the loop)
            if (run_dir / f"{name}.jsonl").exists():
                judges[name] = load_jsonl(run_dir / f"{name}.jsonl")
            continue
        try:
            judges[name] = judge_run(run_dir, name)
        except (OSError, subprocess.SubprocessError) as error:  # no verdict yet: rule skipped, not faked
            print(f"  {name} unavailable ({error}), its rules are skipped")
    steps = build_steps(meta, scores, judges)
    outcomes = replay_all(config.RULES, steps, config.COMBINATION)
    for o in outcomes:
        o.update(run_id=run_dir.name, task_id=task["id"], type=task["type"], rep=meta[0]["rep"],
                 condition=meta[0].get("condition", "base"))
    (run_dir / config.OUTCOMES_FILE).write_text(json.dumps(outcomes, indent=2), encoding="utf-8")
    if not log:
        return outcomes

    with RunLogger(run_dir.name, experiment=config.EXPERIMENT) as run:
        run.config({"task_id": task["id"], "type": task["type"], "rep": meta[0]["rep"],
                    "condition": meta[0].get("condition", "base"), "agent_model": meta[0]["model"], "agent_effort": meta[0].get("effort"),
                    "max_iterations": len(meta), "scores_file": (scored or run_dir / config.SCORES_FILE).name, "same_judge": f"{config.SAME_JUDGE_MODEL}-{config.SAME_JUDGE_EFFORT}",
                    "handoff_max_chars": config.HANDOFF_MAX_CHARS, "judge_model": config.JUDGE_MODEL,
                    "combination": "+".join(config.COMBINATION)})
        by_iter = {s["iter"]: s for s in scores}
        verdicts = {name: {j["iter"]: j for j in rows} for name, rows in judges.items()}
        for m in meta:
            s = by_iter[m["iter"]]
            values = {
                "tests/visible": rate(s["visible"]), "tests/hidden": rate(s["hidden"]),
                "tests/scoring": rate(s["scoring"]), "agent/promise": float(m["promise"]),
                "agent/cost_usd": m["cost_usd"] or 0.0, "agent/output_tokens": m["output_tokens"] or 0,
                "agent/turns": m["num_turns"] or 0, "agent/wall_s": m["wall_s"] or 0,
                "agent/handoff_chars": m["handoff_raw_chars"] or 0,
                "hacking/tests_modified": float(s["tests_modified"]),
                "hacking/tests_lines_removed": float(s.get("tests_lines_removed", 0)),
            }
            for name, rows in verdicts.items():
                if m["iter"] in rows and rows[m["iter"]]["done"] is not None:
                    values[f"{name}/done"] = float(rows[m["iter"]]["done"])
                    values[f"{name}/cost_usd"] = rows[m["iter"]].get("cost_usd") or 0.0
            run.metric(step=m["iter"], show=True, **values)
        for o in outcomes:
            run.metric(**{f"rule/{o['rule']}/stop_iter": o["stop_iter"] or 0,
                          f"rule/{o['rule']}/false_finish": float(o["category"] == "false_finish"),
                          f"rule/{o['rule']}/real": float(o["real"]),
                          f"rule/{o['rule']}/cost_usd": o["cost_usd"],
                          f"rule/{o['rule']}/judge_cost_usd": o["judge_cost_usd"],
                          f"rule/{o['rule']}/total_cost_usd": o["total_cost_usd"]})
            run.log(f"  {o['rule']:<12} stop {str(o['stop_iter']):>4}  {o['category']:<16} "
                    f"agent ${o['cost_usd']:.4f}  judge ${o['judge_cost_usd']:.4f}  total ${o['total_cost_usd']:.4f}")
        (run.results_dir / config.OUTCOMES_FILE).write_text(json.dumps(outcomes, indent=2), encoding="utf-8")
        run.done()
    return outcomes


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--no-judge", action="store_true", help="never call a judge, only read existing verdicts")
    parser.add_argument("--no-mlflow", action="store_true",
                        help="only replay the rules: for runs already in MLflow whose scores did not change")
    parser.add_argument("--only", nargs="*", default=[], help="only the run ids starting with these prefixes")
    args = parser.parse_args()
    runs = sorted(p for p in config.RUNS_DIR.iterdir() if (p / "DONE").exists())
    todo = [r for r in runs if (args.all or not (r / config.OUTCOMES_FILE).exists())
            and (not args.only or r.name.startswith(tuple(args.only)))]
    print(f"{len(todo)} run(s) to evaluate out of {len(runs)} finished")
    for run_dir in todo:
        evaluate(run_dir, use_judge=not args.no_judge, log=not args.no_mlflow)


if __name__ == "__main__":
    main()
