# h5_schedule

## Task

`schedule.py` was written in a hurry years ago. Refactor it so that a new team member can read and maintain it: clear names, small functions with docstrings, named constants instead of magic numbers, no duplicated logic, shallow nesting.

The public function `conflicts` must keep exactly the same behaviour, including error types and messages and the exact values returned.

The tests in `tests/` check the behaviour. Run them with `python3 -m unittest`.

## Rubric

Human rating, blind to the run and the iteration. Score each item 0, 1 or 2. Done means a total of at least 8 out of 10 AND unchanged behaviour (scoring tests).
1. Names: variables, constants and functions say what they hold or do.
2. Structure: one responsibility per function, the main flow reads top to bottom.
3. Docstrings: every function says what it returns, in one useful sentence.
4. No duplication: rates, thresholds and repeated logic are written once.
5. Nesting: no block deeper than three levels, early exits where they help.
