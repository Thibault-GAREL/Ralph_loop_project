"""Aggregate the replayed outcomes: one table per task type, one row per stopping rule.

    python -m src.summarize       # one MLflow run "summary": metrics per type and rule, table as artifact

Columns: runs, stopped (rule fired before the cap), false (stopped on code that fails the
scoring tests), real (delivered code passes the scoring tests, stopped or not), mean stop
iteration, then three mean costs in USD (list price) up to the delivered iteration: the agent, the
judge calls the rule needs, and their total. Qwen runs on Kaggle's free GPU, so its price is 0 here.

The repetitions of one task are not independent (the same task tends to fail the same way), so
the 95 % intervals come from a bootstrap that resamples TASKS, not runs.
"""

from __future__ import annotations

import csv
import json
import re
import random
from collections import defaultdict

from src.config import config
from src.run_logger import RunLogger

PILOT = re.compile(r"t0\d_")


def task_bootstrap(items: list[dict], value, n: int = 2000, seed: int = 0) -> tuple[float, float]:
    """95 % interval of the mean of value(item), resampling whole tasks with replacement."""
    by_task = defaultdict(list)
    for item in items:
        by_task[item["task_id"]].append(value(item))
    tasks = list(by_task)
    rng = random.Random(seed)
    means = []
    for _ in range(n):
        sample = [v for t in rng.choices(tasks, k=len(tasks)) for v in by_task[t]]
        means.append(sum(sample) / len(sample))
    means.sort()
    return round(means[int(0.025 * n)], 3), round(means[int(0.975 * n) - 1], 3)


def main() -> None:
    rows = []
    for path in sorted(config.RUNS_DIR.glob(f"*/{config.OUTCOMES_FILE}")):
        if PILOT.match(path.parent.name):  # easier tasks and another effort level: never mixed with the study
            continue
        outcomes = json.loads(path.read_text(encoding="utf-8"))
        # the other prompt conditions have their own comparison (src.compare_conditions)
        rows.extend(o for o in outcomes if o.get("condition", "base") == "base")
    if not rows:
        print("no evaluated run yet (python -m src.evaluate)")
        return
    groups = defaultdict(list)
    for r in rows:
        groups[(r["type"], r["rule"])].append(r)

    table = []
    for (task_type, rule), items in sorted(groups.items(), key=lambda kv: (kv[0][0], config.RULES.index(kv[0][1]))):
        stops = [i["stop_iter"] for i in items if i["stop_iter"] is not None]
        table.append({
            "type": task_type, "rule": rule, "runs": len(items),
            "stopped": len(stops),
            "false_finish": sum(i["category"] == "false_finish" for i in items),
            "real": sum(i["real"] for i in items),
            "mean_stop_iter": round(sum(stops) / len(stops), 2) if stops else None,
            "mean_cost_usd": round(sum(i["cost_usd"] for i in items) / len(items), 4),
            "mean_judge_cost_usd": round(sum(i["judge_cost_usd"] for i in items) / len(items), 4),
            "mean_total_cost_usd": round(sum(i["total_cost_usd"] for i in items) / len(items), 4),
            "judge_calls": sum(i["judge_calls"] for i in items),
            "false_ci95": task_bootstrap(items, lambda i: i["category"] == "false_finish"),
            "cost_ci95": task_bootstrap(items, lambda i: i["cost_usd"]),
            "total_cost_ci95": task_bootstrap(items, lambda i: i["total_cost_usd"]),
        })

    with RunLogger("summary", experiment=config.EXPERIMENT) as run:
        run.config({"runs": len({r["run_id"] for r in rows}), "rules": "+".join(config.RULES),
                    "combination": "+".join(config.COMBINATION), "judge_model": config.JUDGE_MODEL})
        for t in table:
            prefix = f"{t['type']}/{t['rule']}"
            run.metric(**{f"{prefix}/false_finish_rate": t["false_finish"] / t["runs"],
                          f"{prefix}/real_rate": t["real"] / t["runs"],
                          f"{prefix}/mean_cost_usd": t["mean_cost_usd"],
                          f"{prefix}/mean_judge_cost_usd": t["mean_judge_cost_usd"],
                          f"{prefix}/mean_total_cost_usd": t["mean_total_cost_usd"],
                          f"{prefix}/false_finish_ci95_low": t["false_ci95"][0],
                          f"{prefix}/false_finish_ci95_high": t["false_ci95"][1]})
        out = run.results_dir / "summary.csv"
        write_table(out, table)
        if run._mlflow is not None:
            run._mlflow_safe(run._mlflow.log_artifact, str(out))
        run.done()
    print_table(table)


def write_table(out, table) -> None:
    with out.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(table[0]))
        writer.writeheader()
        writer.writerows(table)


def print_table(table) -> None:
    print(f"{'type':<15} {'rule':<12} {'runs':>4} {'stop':>4} {'false':>5} {'false 95% (tasks)':>18} "
          f"{'real':>4} {'iter':>5} {'agent $':>8} {'judge $':>8} {'total $':>8}")
    last = None
    for t in table:
        if last and t["type"] != last:
            print()
        last = t["type"]
        lo, hi = t["false_ci95"]
        print(f"{t['type']:<15} {t['rule']:<12} {t['runs']:>4} {t['stopped']:>4} {t['false_finish']:>5} "
              f"{f'[{lo:.2f}, {hi:.2f}]':>18} {t['real']:>4} {str(t['mean_stop_iter']):>5} {t['mean_cost_usd']:>8.4f} "
              f"{t['mean_judge_cost_usd']:>8.4f} {t['mean_total_cost_usd']:>8.4f}")


if __name__ == "__main__":
    main()
