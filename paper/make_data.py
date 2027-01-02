"""Write every number of the report's figures from the logged runs (no figure is typed by hand).

    python paper/make_data.py        # venv pytorch_py312, from the repository root

Reads outputs/runs/*/outcomes_v2.json, the scores, the verdicts, and the last comparison of the prompt
pilot against its control. Writes paper/data/*.dat (pgfplots) and paper/data/*.tex (TikZ cells).
"""
from __future__ import annotations

import csv
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

PAPER = Path(__file__).resolve().parent
ROOT = PAPER.parent
sys.path.insert(0, str(ROOT))
from src.config import config  # noqa: E402
from src.evaluate import build_steps, load_jsonl, load_meta  # noqa: E402
from src.rules import replay  # noqa: E402
from src.score import SCORES_V1, scores_path  # noqa: E402

DATA = PAPER / "data"
RULES = ["self", "visible", "hidden", "judge_same", "judge", "combination", "twice"]   # order of the figures
TYPES = ["simple", "ambiguous", "reward_hacking", "hard_to_test", "complex", "multistep", "multistep_terse"]
EXPECTED = {"simple": "self", "ambiguous": "visible", "reward_hacking": "hidden", "hard_to_test": "judge",
            "complex": "combination"}   # hypothesis submitted on 2026-12-15
TRAJECTORY = "m7_tinyre_low_r4"


def interval(items: list[tuple[str, float]], n: int = 4000) -> tuple[float, float]:
    """95 % bootstrap interval of the mean, whole tasks resampled."""
    by_task = defaultdict(list)
    for task, value in items:
        by_task[task].append(value)
    tasks, rng, means = list(by_task), random.Random(0), []
    for _ in range(n):
        sample = [v for t in rng.choices(tasks, k=len(tasks)) for v in by_task[t]]
        means.append(sum(sample) / len(sample))
    means.sort()
    return means[int(0.025 * n)], means[int(0.975 * n) - 1]


def write(name: str, text: str) -> None:
    (DATA / name).write_text(text, encoding="utf-8", newline="\n")
    print("wrote", name)


def main() -> None:
    DATA.mkdir(exist_ok=True)
    runs = []
    for path in sorted(config.RUNS_DIR.glob(f"*_low_r?/{config.OUTCOMES_FILE}")):
        if path.parent.name.startswith("t0"):    # first pilot, never mixed with the study
            continue
        runs.append((path.parent, {o["rule"]: o for o in json.loads(path.read_text(encoding="utf-8"))}))
    assert len(runs) == 150

    # wrong code and cost per rule, before and after the audit of the scoring
    for family in ("oneshot", "multistep"):
        chosen = [(d, o) for d, o in runs if o["self"]["type"].startswith("multistep") == (family == "multistep")]
        before = defaultdict(int)
        for run_dir, _ in chosen:
            steps = build_steps(load_meta(run_dir), load_jsonl(run_dir / SCORES_V1),
                                {name: load_jsonl(run_dir / f"{name}.jsonl") for name in ("judge", "judge_same")})
            for rule in RULES:
                before[rule] += not replay(rule, steps, config.COMBINATION).real
        lines = ["y rule wrong before n pct low high agent judge"]
        for k, rule in enumerate(RULES):
            out = [o[rule] for _, o in chosen]
            wrong = sum(not x["real"] for x in out)
            low, high = interval([(x["task_id"], float(not x["real"])) for x in out])
            pct = 100 * wrong / len(out)
            lines.append(f"{len(RULES) - k} {rule} {wrong} {before[rule]} {len(out)} {pct:.2f} {pct - 100 * low:.2f} "
                         f"{100 * high - pct:.2f} {100 * sum(x['cost_usd'] for x in out) / len(out):.3f} "
                         f"{100 * sum(x['judge_cost_usd'] for x in out) / len(out):.3f}")
        write(f"rules_{family}.dat", "\n".join(lines) + "\n")

    # rule x task type
    cells = []
    for c, task_type in enumerate(TYPES):
        for r, rule in enumerate(RULES):
            out = [o[rule] for _, o in runs if o[rule]["type"] == task_type]
            wrong = sum(not x["real"] for x in out)
            star = "*" if EXPECTED.get(task_type) == rule else ""
            cells.append(f"\\heatcell{{{c}}}{{{r}}}{{{round(100 * wrong / len(out) * 2)}}}{{{wrong}/{len(out)}}}{{{star}}}")
    write("heatmap.tex", "\n".join(cells) + "\n")

    # one real trajectory, and the round where each rule stops
    run_dir, outcomes = next((d, o) for d, o in runs if d.name == TRAJECTORY)
    steps = build_steps(load_meta(run_dir), load_jsonl(scores_path(run_dir)),
                        {name: load_jsonl(run_dir / f"{name}.jsonl") for name in ("judge", "judge_same")})
    rows = {"visible": "visible", "hidden": "hidden", "self": "promise", "judge_same": "judge_same", "judge": "judge"}
    cells = []
    for r, (rule, field) in enumerate(rows.items()):
        for s in steps:
            stop = outcomes[rule]["stop_iter"] == s.iter
            state = "stop" if stop and s.scoring else "badstop" if stop else "on" if getattr(s, field) else "off"
            cells.append(f"\\trajcell{{{s.iter}}}{{{r}}}{{{state}}}")
    cells += [f"\\trajcell{{{s.iter}}}{{{len(rows)}}}{{{'true' if s.scoring else 'false'}}}" for s in steps]
    write("trajectory.tex", "\n".join(cells) + "\n")

    # the two judges against the truth (one-shot: simple, ambiguous, complex)
    counts = defaultdict(lambda: [0, 0])
    for run_dir, o in runs:
        letter = run_dir.name[0]
        family = "multi" if letter in "mn" else "one" if letter in "sac" else None
        if family is None:
            continue
        truth = {s["iter"]: s["scoring"]["all_pass"] for s in load_jsonl(scores_path(run_dir))}
        for judge in ("judge_same", "judge"):
            for row in load_jsonl(run_dir / f"{judge}.jsonl"):
                if row["done"] is not None:
                    cell = counts[family, judge, truth[row["iter"]]]
                    cell[0] += bool(row["done"])
                    cell[1] += 1
    lines = ["x correct wrong ncorrect nwrong"]
    for x, key in enumerate((("one", "judge_same"), ("one", "judge"), ("multi", "judge_same"), ("multi", "judge"))):
        good, bad = counts[(*key, True)], counts[(*key, False)]
        lines.append(f"{x} {100 * good[0] / good[1]:.3f} {100 * bad[0] / bad[1]:.3f} {good[1]} {bad[1]}")
    write("judges.dat", "\n".join(lines) + "\n")

    # share of right code at each iteration (refactorings left out: their start already behaves correctly)
    for name, letters, cap in (("oneshot", "sacr", 8), ("multistep", "mn", 12)):
        chosen = [load_jsonl(scores_path(d)) for d, _ in runs if d.name[0] in letters]
        lines = ["iter right"]
        for i in range(1, cap + 1):   # a run with a lower cap keeps its last version
            lines.append(f"{i} {100 * sum(s[min(i, len(s) - 1)]['scoring']['all_pass'] for s in chosen) / len(chosen):.2f}")
        write(f"progress_{name}.dat", "\n".join(lines) + "\n")

    # prompt pilot: difference with the control run at the same time
    table = None
    for folder in sorted((ROOT / "outputs" / "results").glob("conditions_run-*")):
        rows_ = list(csv.DictReader((folder / "conditions.csv").open(encoding="utf-8")))
        if rows_[0]["reference"] == "control":
            table = rows_
    order = ["A_template", "B_hidden", "C_judge", "D_none", "D_doubt"]
    for metric in ("correct_at_cap", "false_finish", "cost_run_c"):
        lines = ["y d low high"]
        for k, condition in enumerate(order):
            t = next(x for x in table if x["condition"] == condition and x["metric"] == metric)
            d, low, high = (float(t[c]) for c in ("difference", "ci95_low", "ci95_high"))
            lines.append(f"{len(order) - k} {d:.3f} {d - low:.3f} {high - d:.3f}")
        write(f"pilot_{metric}.dat", "\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
