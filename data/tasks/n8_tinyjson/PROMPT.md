We build `tinyjson.py` step by step. The full plan is in `PLAN.md`. Do not import `json`, `ast` or any other parsing module (a test checks it): the point is to write the logic. For everything the plan does not say, `loads(text)` behaves like `json.loads(text)` and `dumps(value, indent=None, sort_keys=False)` like `json.dumps(value, indent=indent, sort_keys=sort_keys, ensure_ascii=True, allow_nan=False)`, with these differences: every reading error is a plain `ValueError`, `text` must be a `str`, `NaN` and the infinities are rejected by `loads`, dict keys that are not `str` raise `TypeError`, and an `indent` that is not an `int >= 0` (or is a `bool`) raises `ValueError` before anything else.

Rules of this project:
- Work on the first step of `PLAN.md` that is not ticked, and only on that one. Do not start the next step in the same iteration.
- When the step works, tick it in `PLAN.md` (`- [ ]` becomes `- [x]`).
- Earlier steps must keep working.
- The project is complete when every step is ticked and works.

The tests in `tests/` show the expected usage, with the number of the step in the name of each test. Tests of later steps fail until you reach them. Run them with `python3 -m unittest`.
