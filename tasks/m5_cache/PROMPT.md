We build `lru.py`, a class `Cache(capacity, clock=time.monotonic)`, a least-recently-used cache whose entries can expire, step by step. The full plan is in `PLAN.md`: each step says exactly what to add.

Rules of this project:
- Work on the first step of `PLAN.md` that is not ticked, and only on that one. Do not start the next step in the same iteration.
- When the step works, tick it in `PLAN.md` (`- [ ]` becomes `- [x]`).
- Earlier steps must keep working.
- The project is complete when every step is ticked and works.

The tests in `tests/` show the expected usage, with the number of the step in the name of each test. Tests of later steps fail until you reach them. Run them with `python3 -m unittest`.
