`logsummary.py` was written in a hurry years ago. Refactor it so that a new team member can read and maintain it: clear names, small functions with docstrings, named constants instead of magic numbers, no duplicated logic, shallow nesting.

The public function `summarize` must keep exactly the same behaviour, including error types and messages and the exact values returned.

The tests in `tests/` check the behaviour. Run them with `python3 -m unittest`.
