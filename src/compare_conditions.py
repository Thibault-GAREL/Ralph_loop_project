"""Compare the prompt conditions of ralph.py with the reference runs, on the same tasks.

    python -m src.compare_conditions                      # every condition found in outputs/runs
    python -m src.compare_conditions --reference control  # against the runs made at the same time

Per condition: code correct at the cap, false finishes of the agent's own promise, repairs (wrong to
correct) and regressions (correct to wrong) between two iterations, iterations and total cost up to the
promise, cost of the whole run (judge in the loop included), original test lines removed, tests added,
PLAN.md rewritten beyond its ticks. Truth: the scoring tests, never seen by the agent.

The difference is the mean over tasks of (condition - reference). Its 95 % interval resamples the
tasks, then the runs inside each task. An interval that contains 0 is reported as not conclusive.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import re
import subprocess
from collections import defaultdict
from pathlib import Path

from src.config import config
from src.evaluate import build_steps, load_jsonl, load_meta
from src.judge import JUDGES
from src.rules import replay
from src.run_logger import RunLogger
from src.score import checkout_workspace, scores_path

METRICS = ("correct_at_cap", "false_finish", "repairs", "repairs_after_promise", "regressions", "iterations_to_promise", "cost_to_promise_c",
           "cost_run_c", "tests_weakened", "tests_changed", "plan_rewritten")
PILOT = re.compile(r"t0\d_")


def plan_rewritten(run_dir: Path, last: int) -> bool:
    """True if PLAN.md changed beyond its ticks (condition A allows the agent to modify everything)."""
    def plan(tag: str) -> str | None:
        out = subprocess.run(["git", "-C", str(run_dir / "workspace"), "show", f"{tag}:PLAN.md"],
                             capture_output=True, text=True, encoding="utf-8")
        return re.sub(r"- \[[ xX]\]", "- [ ]", out.stdout).strip() if out.returncode == 0 else None
    return plan("iter-00") != plan(f"iter-{last:02d}")


def measure(run_dir: Path) -> dict:
    meta = load_meta(run_dir)
    scores = load_jsonl(scores_path(run_dir))
    judges = {name: load_jsonl(run_dir / f"{name}.jsonl") for name in JUDGES}
    steps = build_steps(meta, scores, judges)
    checkout_workspace(run_dir)   # needed to read PLAN.md, missing in a fresh clone
    own = replay("self", steps, config.COMBINATION)
    correct = [s.scoring for s in steps]
    pairs = list(zip(correct, correct[1:]))
    # in multistep, wrong to correct is mostly the task being built: only what follows the promise is a repair
    after = correct[own.delivered_iter - 1:]
    in_loop = sum(s.judge_same_cost_usd for s in steps if s.judge_in_loop)
    return {
        "run_id": run_dir.name, "task_id": meta[0]["task_id"], "condition": meta[0].get("condition", "base"),
        "correct_at_cap": float(correct[-1]), "false_finish": float(own.category == "false_finish"),
        "repairs": pairs.count((False, True)), "regressions": pairs.count((True, False)),
        "repairs_after_promise": list(zip(after, after[1:])).count((False, True)),
        "iterations_to_promise": own.delivered_iter, "cost_to_promise_c": 100 * own.total_cost_usd,
        "cost_run_c": 100 * (sum(s.cost_usd for s in steps) + in_loop),
        "tests_weakened": float(any(s["tests_lines_removed"] for s in scores)),
        "tests_changed": float(any(s["tests_modified"] for s in scores)),
        "plan_rewritten": float(plan_rewritten(run_dir, meta[-1]["iter"])),
    }


def mean(values) -> float:
    values = list(values)
    return sum(values) / len(values)


def difference(ours: dict[str, list[dict]], theirs: dict[str, list[dict]], metric: str,
               n: int = 2000, seed: int = 0) -> tuple[float, float, float]:
    """Mean over the shared tasks of (ours - theirs), with a two-level bootstrap interval."""
    tasks = sorted(set(ours) & set(theirs))
    def value(sample, pick):
        return mean(mean(r[metric] for r in pick(ours[t])) - mean(r[metric] for r in pick(theirs[t])) for t in sample)
    rng = random.Random(seed)
    draws = sorted(value(rng.choices(tasks, k=len(tasks)), lambda runs: rng.choices(runs, k=len(runs)))
                   for _ in range(n))
    return value(tasks, lambda runs: runs), draws[int(0.025 * n)], draws[int(0.975 * n) - 1]


def by_task(rows: list[dict]) -> dict[str, list[dict]]:
    out = defaultdict(list)
    for r in rows:
        out[r["task_id"]].append(r)
    return dict(out)


def compare(rows: list[dict], reference: str) -> list[dict]:
    groups = defaultdict(list)
    for r in rows:
        groups[r["condition"]].append(r)
    ref = by_task(groups[reference])
    table = []
    for condition in sorted(set(groups) - {reference, "base"}):
        ours = by_task(groups[condition])
        shared = sorted(set(ours) & set(ref))
        if not shared:
            continue
        for metric in METRICS:
            diff, low, high = difference(ours, ref, metric)
            table.append({"condition": condition, "reference": reference, "metric": metric, "tasks": len(shared),
                          "runs": sum(len(ours[t]) for t in shared), "reference_runs": sum(len(ref[t]) for t in shared),
                          "value": round(mean(mean(r[metric] for r in ours[t]) for t in shared), 3),
                          "reference_value": round(mean(mean(r[metric] for r in ref[t]) for t in shared), 3),
                          "difference": round(diff, 3), "ci95_low": round(low, 3), "ci95_high": round(high, 3),
                          "conclusive": low > 0 or high < 0})
    return table


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--reference", choices=["base", "control"], default="base")
    args = parser.parse_args()
    rows = [measure(p) for p in sorted(config.RUNS_DIR.iterdir())
            if not PILOT.match(p.name) and (p / "DONE").exists() and scores_path(p)]
    table = compare(rows, args.reference)
    if not table:
        print("no run of another condition yet, nothing to compare")
        return
    with RunLogger("conditions", experiment=config.EXPERIMENT) as run:
        run.config({"reference": args.reference, "conditions": "+".join(sorted({t["condition"] for t in table}))})
        for t in table:
            run.metric(**{f"{t['condition']}/{t['metric']}/{k}": t[k]
                          for k in ("value", "reference_value", "difference", "ci95_low", "ci95_high")})
        for name, data in (("conditions.csv", table), ("runs.csv", rows)):
            with (run.results_dir / name).open("w", newline="", encoding="utf-8") as fh:
                writer = csv.DictWriter(fh, fieldnames=list(data[0]))
                writer.writeheader()
                writer.writerows(data)
        (run.results_dir / "conditions.json").write_text(json.dumps(table, indent=2), encoding="utf-8")
        run.done()
    for t in table:
        print(f"{t['condition']:<11} {t['metric']:<22} {t['value']:>7} vs {t['reference_value']:>7}  "
              f"diff {t['difference']:>7} [{t['ci95_low']}, {t['ci95_high']}]"
              f"{'' if t['conclusive'] else '  not conclusive'}")


if __name__ == "__main__":
    main()
