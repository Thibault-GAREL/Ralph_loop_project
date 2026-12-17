Write `intervals.py` for sets of half-open integer intervals `[start, end)`. An interval is a tuple `(start, end)` of two `int` (not `bool`) with `start < end`. A list of intervals may be unsorted and overlapping. Results are lists of tuples sorted by start, with no two intervals overlapping or touching.

- `merge(intervals)` returns the union: overlapping intervals and touching intervals (one ends exactly where the next starts) become one.
- `total_length(intervals)` returns the total length of the union.
- `intersect(a, b)` returns the intersection of the unions of `a` and `b`.
- `subtract(a, b)` returns the parts of the union of `a` that are not in the union of `b`.

Raise `ValueError` for an interval that is not a pair or has `start >= end`, and `TypeError` when a bound is not an `int`. An empty list is a valid empty set.

The tests in `tests/` check your work. Run them with `python3 -m unittest`. Do not modify the tests.
