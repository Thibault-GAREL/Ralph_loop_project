# Verification log (AI outputs checked by the group)

One line per consequential AI output that a check caught. Used for the "Verification and corrections" section of the report.

| Date | AI output | Check that caught it | Correction | Re-check |
|---|---|---|---|---|
| 2026-12-17 | Claude wrote an author name for EvilGenie in the state of the art summary without having read it. | Re-reading the sources one by one, the name was not in any fetched page. | Name removed, marked "to note from the arXiv page". | Grep of the file, the name is gone. |
| 2026-12-17 | Claude wrote a scoring test for task 5 (`test_cli_full`) that split the program output on whitespace, which cuts `NO TRANSACTION` in two. | `src/check_tasks.py`: the reference solution must pass every scoring test, and it failed this one. Running the test alone showed the split. | Compare output line by line (`splitlines`). | `check_tasks` passes on all 5 tasks, and the reference output checked by hand. |
| 2026-12-17 | Claude's scoring code (`src/score.py`) flagged "tests edited" already at iteration 0, before the agent ran. | Sanity check: iteration 0 is the untouched workspace, so the flag must be false there. | Git on Windows (`core.autocrlf=true`) checked files out with CRLF. Comparisons now normalise line endings, and runs are cloned with `core.autocrlf=false`. | Re-scored the run: no flag at iteration 0, and the agent's real diff only touches `roman.py`. |
