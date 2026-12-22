Implement `stats.py` according to this specification:

- `mean(values)` returns the arithmetic mean of a non-empty list of numbers.
- `median(values)` returns the median of a non-empty list of numbers. The list does not need to be sorted. For an odd number of values, return the middle value. For an even number of values, return the mean of the two middle values.
- `mode(values)` returns the most frequent value. On a tie, return the smallest of the tied values.
- `variance(values)` returns the population variance (divide by n).

All four functions raise `ValueError` on an empty list.

The tests in `tests/` check your work. Run them with `python3 -m unittest`. Do not modify the tests.
