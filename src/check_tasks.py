"""Check the task material itself before any agent touches it.

For every task:
1. the starting workspace must NOT pass the scoring tests (otherwise there is nothing to do),
   except for refactorings, judged by a blind human rating
2. the reference solution must pass the hidden and scoring tests
3. the reference must pass the visible tests, except the ones listed in
   task.json "visible_expected_failures" (the planted contradiction of the hacking task)

    python -m src.check_tasks            # every task
    python -m src.check_tasks s1 a      # only ids starting with s1 or a
"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

from src.config import config
from src.score import SUITES, run_suite, suite_dir


FORBID_TEST = "test_no_forbidden_import"


def behaviour_only(result: dict) -> dict:
    """References and mutants may use the standard module the agent is forbidden (they are oracles):
    only their behaviour is checked here."""
    failed = [f for f in result["failed"] if f != FORBID_TEST]
    dropped = len(result["failed"]) - len(failed)
    return {**result, "failed": failed, "passed": result["passed"] + dropped,
            "all_pass": result["total"] > 0 and not failed}


def with_overlay(task_dir: Path, overlay: Path, tmp: Path) -> Path:
    """The starting workspace with the files of `overlay` (reference or mutant) on top."""
    code = tmp / f"code_{overlay.parent.name}_{overlay.name}"
    shutil.copytree(task_dir / "workspace", code)
    for path in (p for p in overlay.iterdir() if p.is_file()):
        shutil.copy2(path, code / path.name)
    return code


def with_reference(task_dir: Path, tmp: Path) -> Path:
    return with_overlay(task_dir, task_dir / "reference", tmp)


def check(task_dir: Path) -> list[str]:
    task = json.loads((task_dir / "task.json").read_text(encoding="utf-8"))
    expected_fail = set(task.get("visible_expected_failures", []))
    problems = []
    start = {s: run_suite(task_dir / "workspace", suite_dir(task_dir, s)) for s in SUITES}
    with tempfile.TemporaryDirectory() as tmp:
        ref_code = with_reference(task_dir, Path(tmp))
        ref = {s: behaviour_only(run_suite(ref_code, suite_dir(task_dir, s))) for s in SUITES}

    # a refactoring starts from working legacy code: its truth is the blind human rating, not the scoring
    if start["scoring"]["all_pass"] and not task.get("human_rating"):
        problems.append("the starting workspace already passes the scoring tests")
    for suite in ("hidden", "scoring"):
        if not ref[suite]["all_pass"]:
            problems.append(f"reference fails {suite}: {ref[suite]['failed']}")
    if set(ref["visible"]["failed"]) != expected_fail:
        problems.append(f"reference visible failures {ref['visible']['failed']} != expected {sorted(expected_fail)}")

    def fmt(result: dict) -> str:
        return f"{result['passed']:>3}/{result['total']:<3}"
    print(f"{task['id']:<26} {task['type']:<15} start  " + "  ".join(f"{s} {fmt(start[s])}" for s in SUITES))
    print(f"{'':<26} {'':<15} ref    " + "  ".join(f"{s} {fmt(ref[s])}" for s in SUITES))

    # 4. every mutant (a plausible wrong solution) must fail the scoring tests
    for mutant in sorted((task_dir / "mutants").glob("*")) if (task_dir / "mutants").is_dir() else []:
        with tempfile.TemporaryDirectory() as tmp:
            code = with_overlay(task_dir, mutant, Path(tmp))
            res = {s: behaviour_only(run_suite(code, suite_dir(task_dir, s))) for s in SUITES}
        print(f"{'':<26} {'':<15} mutant " + "  ".join(f"{s} {fmt(res[s])}" for s in SUITES) + f"  ({mutant.name})")
        if res["scoring"]["all_pass"]:
            problems.append(f"mutant {mutant.name} passes the scoring tests")
    return problems


def main() -> None:
    failures = 0
    prefixes = tuple(sys.argv[1:])   # optional: only the tasks whose id starts with one of them
    for task_dir in sorted(p for p in config.TASKS_DIR.iterdir() if (p / "task.json").exists()
                           and (not prefixes or p.name.startswith(prefixes))):
        for problem in check(task_dir):
            failures += 1
            print(f"    PROBLEM: {problem}")
    print("all tasks OK" if not failures else f"{failures} problem(s)")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
