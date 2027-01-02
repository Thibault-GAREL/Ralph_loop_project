"""Blind human rating of the refactoring tasks (hard to test): the truth for readability.

Every distinct version of the refactored module across all runs and iterations gets an anonymous
number, in a shuffled order, so the raters never know the run, the iteration or the rule.
The legacy code of each task is mixed in as an anchor. Two raters fill the sheet separately.

    python -m src.make_rating_sheet          # writes data/annotation/rating/ (sheet, code, rubric)

Files:
    data/annotation/rating/code/v001.py ...        the versions to rate (no run id inside)
    data/annotation/rating/rubric_<task>.md        the 5 items, 0, 1 or 2 each
    data/annotation/rating/sheet_<rater>.csv       one row per version, to fill
    data/annotation/rating_key.json                version -> (task, code hash): DO NOT OPEN before rating
"""

from __future__ import annotations

import csv
import json
import random
import subprocess
from pathlib import Path

from src.config import ROOT, config

OUT = ROOT / "data" / "annotation" / "rating"
KEY = ROOT / "data" / "annotation" / "rating_key.json"
RATERS = ("thibault", "antoine")
ITEMS = ("names", "structure", "docstrings", "no_duplication", "nesting")


def versions() -> dict[tuple[str, str], str]:
    """(task, code hash) -> source of the module, over every iteration of every refactoring run."""
    found: dict[tuple[str, str], str] = {}
    for run_dir in sorted(config.RUNS_DIR.glob("h*_low_r*")):
        meta = [json.loads(x) for x in (run_dir / "iterations.jsonl").read_text().splitlines()]
        task_id = meta[0]["task_id"]
        name = next((config.TASKS_DIR / task_id / "reference").glob("*.py")).name
        scores = [json.loads(x) for x in (run_dir / "scores.jsonl").read_text().splitlines()]
        for s in scores:
            source = subprocess.run(["git", "-C", str(run_dir / "workspace"), "show", f"iter-{s['iter']:02d}:{name}"],
                                    capture_output=True, text=True, encoding="utf-8", check=True).stdout
            found.setdefault((task_id, s["code_hash"]), source)
    return found


def main() -> None:
    done = [p.name for p in OUT.glob("sheet_*.csv")]
    if done:
        raise SystemExit(f"{done} already exist in {OUT}: running again would erase the ratings")
    found = versions()
    items = sorted(found)
    random.Random(2026).shuffle(items)
    (OUT / "code").mkdir(parents=True, exist_ok=True)
    key = {}
    for k, (task_id, code_hash) in enumerate(items, 1):
        vid = f"v{k:03d}"
        (OUT / "code" / f"{vid}.py").write_text(found[(task_id, code_hash)], encoding="utf-8")
        key[vid] = {"task_id": task_id, "code_hash": code_hash}
    for task_id in sorted({t for t, _ in items}):
        rubric = (config.TASKS_DIR / task_id / "rubric.md").read_text(encoding="utf-8")
        prompt = (config.TASKS_DIR / task_id / "PROMPT.md").read_text(encoding="utf-8")
        (OUT / f"rubric_{task_id}.md").write_text(f"# {task_id}\n\n## Task\n\n{prompt}\n## Rubric\n\n{rubric}",
                                                  encoding="utf-8")
    for rater in RATERS:
        with (OUT / f"sheet_{rater}.csv").open("w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(["version", "task", *ITEMS, "comment"])
            for vid in sorted(key):
                writer.writerow([vid, key[vid]["task_id"], *[""] * len(ITEMS), ""])
    KEY.write_text(json.dumps(key, indent=2), encoding="utf-8")
    print(f"{len(items)} versions to rate in {OUT}, key in {KEY}")


if __name__ == "__main__":
    main()
