"""Use the two blind human ratings of the refactoring tasks (hard to test).

    python -m src.analyse_ratings              # agreement between the raters, needs no key
    python -m src.analyse_ratings --unblind    # also opens data/annotation/rating_key.json: what each
                                               # stopping rule delivered, as seen by each rater

A version is "done" for a rater when its five items sum to at least 8 out of 10 (the rubric).
--unblind refuses to open the key while one sheet is incomplete.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from src.config import config
from src.evaluate import load_jsonl
from src.make_rating_sheet import ITEMS, KEY, OUT, RATERS
from src.run_logger import RunLogger
from src.score import scores_path

DONE_AT = 8


def read_sheet(path: Path) -> dict[str, dict]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return {row["version"]: row for row in csv.DictReader(fh)}


def missing(sheet: dict[str, dict]) -> list[str]:
    return [v for v, row in sheet.items() if any((row[i] or "").strip() not in ("0", "1", "2") for i in ITEMS)]


def total(row: dict) -> int:
    return sum(int(row[i]) for i in ITEMS)


def kappa(a: list[bool], b: list[bool]) -> float:
    """Cohen's kappa of two yes or no ratings: 0 is the agreement expected by chance, 1 a perfect one."""
    n = len(a)
    observed = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    expected = pa * pb + (1 - pa) * (1 - pb)
    return (observed - expected) / (1 - expected) if expected < 1 else 1.0


def per_rule(sheets: dict[str, dict], key: dict[str, dict], runs_dir: Path) -> list[dict]:
    """For every refactoring run and rule: is the delivered version done, for each rater and for both?"""
    version = {(k["task_id"], k["code_hash"]): v for v, k in key.items()}
    counts: dict[str, dict] = {}
    for path in sorted(runs_dir.glob(f"h*_low_r?/{config.OUTCOMES_FILE}")):
        scores = {s["iter"]: s for s in load_jsonl(scores_path(path.parent))}
        for o in json.loads(path.read_text(encoding="utf-8")):
            v = version[o["task_id"], scores[o["delivered_iter"]]["code_hash"]]
            done = [o["real"] and total(sheet[v]) >= DONE_AT for sheet in sheets.values()]
            row = counts.setdefault(o["rule"], {"rule": o["rule"], "runs": 0, **{f"done_{r}": 0 for r in sheets}, "done_both": 0})
            row["runs"] += 1
            row["done_both"] += all(done)
            for rater, value in zip(sheets, done):
                row[f"done_{rater}"] += value
    return list(counts.values())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--unblind", action="store_true")
    args = parser.parse_args()
    sheets = {r: read_sheet(OUT / f"sheet_{r}.csv") for r in RATERS}
    holes = {r: missing(s) for r, s in sheets.items() if missing(s)}
    if holes:
        raise SystemExit(f"incomplete sheets, nothing computed: {holes}")
    first, second = sheets.values()
    a, b = ([total(s[v]) >= DONE_AT for v in first] for s in (first, second))
    same = sum(x == y for x, y in zip(a, b))
    with RunLogger("ratings", experiment=config.EXPERIMENT) as run:
        run.config({"raters": "+".join(RATERS), "versions": len(a), "done_at": DONE_AT, "unblind": args.unblind})
        run.metric(**{"ratings/agree": same / len(a), "ratings/kappa": kappa(a, b),
                      **{f"ratings/done_{r}": sum(x) / len(x) for r, x in zip(RATERS, (a, b))}})
        print(f"{len(a)} versions, same verdict on {same}, kappa {kappa(a, b):.2f}")
        if args.unblind:
            table = per_rule(sheets, json.loads(KEY.read_text(encoding="utf-8")), config.RUNS_DIR)
            with (run.results_dir / "ratings_per_rule.csv").open("w", newline="", encoding="utf-8") as fh:
                writer = csv.DictWriter(fh, fieldnames=list(table[0]))
                writer.writeheader()
                writer.writerows(table)
            for t in table:
                run.metric(**{f"ratings/{t['rule']}/{k}": t[k] / t["runs"] for k in t if k.startswith("done")})
                print(t)
        run.done()


if __name__ == "__main__":
    main()
