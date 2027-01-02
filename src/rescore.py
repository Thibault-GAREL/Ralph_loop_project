"""Score logged runs again after a correction of the scoring tests, without calling the agent.

The first scores (scores.jsonl) are never overwritten: the new ones go to config.SCORES_FILE next to
them. Only the scoring suite is run again, on every snapshot of the run. The visible and hidden
results are copied, because those tests did not change. As a check, the tests that already existed
must give the same result as the first time, otherwise the run is reported and nothing is written.

    python -m src.rescore m7 n7 c1 m1_ r1 r6     # runs whose id starts with one of the prefixes
    python -m src.rescore a6 --cases-removed     # unfair cases were removed: an old failure may disappear
    python -m src.rescore n7 --check             # compare with the scores in use, write nothing
"""

from __future__ import annotations

import io
import json
import subprocess
import sys
import tarfile
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from tqdm import tqdm

from src.config import config
from src.score import SCORES_V1, checkout_workspace, run_suite, scores_path, suite_dir

WORKERS = 8


def rescore_snapshot(run_dir: Path, old: dict, task_dir: Path) -> dict:
    """Same row as before, with the scoring suite run again on the snapshot of this iteration."""
    archive = subprocess.run(["git", "-c", "core.autocrlf=false", "-C", str(run_dir / "workspace"), "archive",
                              f"iter-{old['iter']:02d}"], capture_output=True, check=True).stdout
    with tempfile.TemporaryDirectory() as tmp:
        tarfile.open(fileobj=io.BytesIO(archive)).extractall(tmp, filter="data")
        scoring = run_suite(Path(tmp), suite_dir(task_dir, "scoring"))
    return {**old, "scoring": scoring, "scoring_version": 2}


def same_on_old_tests(old: dict, new: dict, cases_removed: bool = False) -> bool:
    before = set(old["scoring"]["failed"])
    after = {name for name in new["scoring"]["failed"] if not name.startswith("test_added_")}
    return after <= before if cases_removed else after == before


def main() -> None:
    prefixes = tuple(a for a in sys.argv[1:] if not a.startswith("--"))
    check, cases_removed = "--check" in sys.argv, "--cases-removed" in sys.argv
    if not prefixes:
        sys.exit("give at least one run id prefix")
    jobs = []
    for run_dir in sorted(config.RUNS_DIR.iterdir()):
        if run_dir.name.startswith(prefixes) and (run_dir / SCORES_V1).exists():
            task_dir = config.TASKS_DIR / json.loads((run_dir / "iterations.jsonl").read_text().splitlines()[0])["task_id"]
            rows = [json.loads(x) for x in (run_dir / SCORES_V1).read_text(encoding="utf-8").splitlines()]
            checkout_workspace(run_dir)
            jobs += [(run_dir, row, task_dir) for row in rows]
    with ThreadPoolExecutor(WORKERS) as pool:
        news = list(tqdm(pool.map(lambda job: rescore_snapshot(*job), jobs), total=len(jobs),
                         disable=not sys.stderr.isatty()))
    by_run: dict[Path, list[tuple[dict, dict]]] = {}
    for (run_dir, old, _), new in zip(jobs, news):
        by_run.setdefault(run_dir, []).append((old, new))
    for run_dir, pairs in by_run.items():
        odd = [old["iter"] for old, new in pairs if not same_on_old_tests(old, new, cases_removed)]
        if check:
            used = [json.loads(x) for x in scores_path(run_dir).read_text(encoding="utf-8").splitlines()]
            same = [u["scoring"] for u in used] == [new["scoring"] for _, new in pairs]
            print(f"{run_dir.name}: {'identical to' if same else 'DIFFERENT from'} {scores_path(run_dir).name}")
            continue
        if (run_dir / config.SCORES_FILE).exists():
            print(f"{run_dir.name}: {config.SCORES_FILE} already exists, NOT overwritten")
            continue
        if odd:
            print(f"{run_dir.name}: the old tests changed at iterations {odd}, NOT written")
            continue
        (run_dir / config.SCORES_FILE).write_text("".join(json.dumps(new) + "\n" for _, new in pairs), encoding="utf-8")
        lost = [old["iter"] for old, new in pairs if old["scoring"]["all_pass"] and not new["scoring"]["all_pass"]]
        won = [old["iter"] for old, new in pairs if new["scoring"]["all_pass"] and not old["scoring"]["all_pass"]]
        print(f"{run_dir.name}: {len(pairs)} snapshots, correct before and wrong now: {lost or 'none'}, "
              f"wrong before and correct now: {won or 'none'}")


if __name__ == "__main__":
    main()
