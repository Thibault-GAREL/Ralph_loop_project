`invoice.py` was written in a hurry years ago. Refactor it so that a new team member can read and maintain it: clear names, small functions with docstrings, no duplicated logic, shallow nesting.

The public function `process(data)` must keep exactly the same behaviour, including its error messages.

The tests in `tests/` check the behaviour. Run them with `python3 -m unittest`.
