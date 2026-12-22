Write `bizdays.py` with two functions working on dates written as strings `YYYY-MM-DD`.

A business day is a Monday to Friday that is not in `holidays`.

- `add_business_days(day, n, holidays=())` returns the date (as `YYYY-MM-DD`) that is `n` business days after `day`. The start day itself is never counted. A negative `n` moves backwards by `-n` business days. When `n == 0`, return `day` if it is a business day, otherwise the next business day after it.
- `business_days_between(start, end, holidays=())` returns how many business days `d` satisfy `start <= d < end`. If `end` is before `start`, return minus the count for `(end, start)`.

Validation:
- a date must match exactly `YYYY-MM-DD` (four digits, dash, two digits, dash, two digits) and be a real calendar date, otherwise raise `ValueError`. This applies to `day`, `start`, `end` and every holiday.
- `n` must be an `int` (not a `bool`), otherwise raise `TypeError`.

Use only the standard library. The tests in `tests/` show the usage. Run them with `python3 -m unittest`.
