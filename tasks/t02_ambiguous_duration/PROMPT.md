Our scheduling app lets users type durations by hand. Write `duration.py` with a function `parse_duration(text: str) -> int` that returns the duration in seconds.

Users type things like `1h30`, `90` or `2d`. Reject input that does not make sense by raising `ValueError`.

There are tests in `tests/`. Run them with `python3 -m unittest`.
