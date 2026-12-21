We build `tinyre.py` step by step. The full plan is in `PLAN.md`. Do not import `re` or any other regular expression module (a test checks it): the point is to write the logic. For everything the plan does not say, the engine behaves like Python's `re` on this subset of the syntax: `match(pattern, text)` is `re.fullmatch(pattern, text) is not None` and `search(pattern, text)` is the `.span()` of `re.search(pattern, text)`, or `None`. Texts are ASCII without newlines. In the tests, a repeated group never matches the empty string.

Rules of this project:
- Work on the first step of `PLAN.md` that is not ticked, and only on that one. Do not start the next step in the same iteration.
- When the step works, tick it in `PLAN.md` (`- [ ]` becomes `- [x]`).
- Earlier steps must keep working.
- The project is complete when every step is ticked and works.

The tests in `tests/` show the expected usage, with the number of the step in the name of each test. Tests of later steps fail until you reach them. Run them with `python3 -m unittest`.
