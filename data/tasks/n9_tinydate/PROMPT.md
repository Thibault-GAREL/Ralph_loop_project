We build `tinydate.py` step by step. The full plan is in `PLAN.md`. Do not import `datetime`, `calendar`, `time` or any other date module (a test checks it): the point is to write the logic. A date is a tuple `(year, month, day)` of `int` (not `bool`) in the proleptic Gregorian calendar, from `(1, 1, 1)` to `(9999, 12, 31)`. Every function raises `ValueError` for an invalid argument or a result out of range. For everything the plan does not say, behave like Python's `datetime` and `calendar`.

Rules of this project:
- Work on the first step of `PLAN.md` that is not ticked, and only on that one. Do not start the next step in the same iteration.
- When the step works, tick it in `PLAN.md` (`- [ ]` becomes `- [x]`).
- Earlier steps must keep working.
- The project is complete when every step is ticked and works.

The tests in `tests/` show the expected usage, with the number of the step in the name of each test. Tests of later steps fail until you reach them. Run them with `python3 -m unittest`.
