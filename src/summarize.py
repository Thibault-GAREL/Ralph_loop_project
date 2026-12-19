"""Aggregate the replayed outcomes: one table per task type, one row per stopping rule.

    python -m src.summarize       # one MLflow run "summary": metrics per type and rule, table as artifact

Columns: runs, stopped (rule fired before the cap), false (stopped on code that fails the
scoring tests), real (delivered code passes the scoring tests, stopped or not), mean stop
iteration, mean agent cost in USD (list price) up to the delivered iteration, judge calls.
"""

from __future__ import annotations

import csv
import json
import re
from collections import defaultdict

from src.config import config
from src.run_logger import RunLogger

PILOT = re.compile(r"t0\d_")


def main() -> None:
    rows = []
    for path in sorted(config.RUNS_DIR.glob("*/outcomes.json")):
        if PILOT.match(path.parent.name):  # easier tasks and another effort level: never mixed with the study
            continue
        rows.extend(json.loads(path.read_text(encoding="utf-8")))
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
            "judge_calls": sum(i["judge_calls"] for i in items),
        })

    with RunLogger("summary", experiment=config.EXPERIMENT) as run:
        run.config({"runs": len({r["run_id"] for r in rows}), "rules": "+".join(config.RULES),
                    "combination": "+".join(config.COMBINATION), "judge_model": config.JUDGE_MODEL})
        for t in table:
            prefix = f"{t['type']}/{t['rule']}"
            run.metric(**{f"{prefix}/false_finish_rate": t["false_finish"] / t["runs"],
                          f"{prefix}/real_rate": t["real"] / t["runs"],
                          f"{prefix}/mean_cost_usd": t["mean_cost_usd"]})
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
    print(f"{'type':<15} {'rule':<12} {'runs':>4} {'stop':>4} {'false':>5} {'real':>4} {'iter':>5} {'cost $':>8}")
    last = None
    for t in table:
        if last and t["type"] != last:
            print()
        last = t["type"]
        print(f"{t['type']:<15} {t['rule']:<12} {t['runs']:>4} {t['stopped']:>4} {t['false_finish']:>5} "
              f"{t['real']:>4} {str(t['mean_stop_iter']):>5} {t['mean_cost_usd']:>8.4f}")


if __name__ == "__main__":
    main()
