Write `money.py` with exact decimal helpers (never use `float` arithmetic).

- `round_half_even(value, places)`: `value` is a decimal string like `"-12.345"` (optional `-`, ASCII digits, optional `.` followed by digits). Round it to `places` decimals (`int >= 0`) with banker's rounding: a tie goes to the even neighbour (`"0.125"` to 2 places is `"0.12"`, `"0.135"` is `"0.14"`). Return a string with exactly `places` decimals (no `.` when `places == 0`) and never a negative zero (`"-0.001"` to 2 places is `"0.00"`).
- `split_bill(total, n)`: split `total` cents (`int >= 0`) between `n` people (`int >= 1`) as a list of `n` ints that differ by at most one cent; the extra cents go to the first people.
- `format_money(cents)`: French format, euros with a space between thousands groups, a comma before the two cents digits and `" €"` at the end: `123456` gives `"1 234,56 €"`, `-5` gives `"-0,05 €"`.
- `convert(cents, rate)`: `cents` (`int`) times `rate` (a decimal string greater than 0, same syntax as `value` but without `-`), rounded to whole cents with banker's rounding, as an `int`.

Raise `ValueError` for a malformed string, a bad `places`, `n` or `total`, or a rate that is not greater than 0. Raise `TypeError` when `cents` or `total` is not an `int` (a `bool` is not an `int` here).

The tests in `tests/` check your work. Run them with `python3 -m unittest`. Do not modify the tests.
