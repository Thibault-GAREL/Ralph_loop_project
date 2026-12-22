Write `isbn.py` with these functions:

- `normalize(s)` removes every hyphen `-` and space ` ` from `s` and turns a lowercase `x` into `X`. It changes nothing else. It raises `TypeError` if `s` is not a `str`.
- `is_valid_isbn10(s) -> bool`: after `normalize`, exactly 10 characters, the first 9 are ASCII digits `0-9`, the last is an ASCII digit or `X` (meaning 10), and the weighted sum `10*d1 + 9*d2 + ... + 1*d10` is divisible by 11. Any other character anywhere makes it invalid.
- `is_valid_isbn13(s) -> bool`: after `normalize`, exactly 13 ASCII digits, starting with `978` or `979`, and the sum of the digits with weights 1, 3, 1, 3, ... (starting with 1 on the first digit) is divisible by 10.
- `isbn10_to_13(s) -> str`: converts a valid ISBN-10 to the normalized ISBN-13 (`978` + its first 9 digits + the new check digit). Raises `ValueError` if `s` is not a valid ISBN-10.
- `isbn13_to_10(s) -> str`: converts a valid ISBN-13 starting with `978` to the normalized ISBN-10 (check character `X` when the check value is 10). Raises `ValueError` if `s` is not a valid ISBN-13 or starts with `979`.

The validity functions return `False` (they do not raise) for any invalid string, but they also raise `TypeError` for a non-string. Results are normalized: no hyphens, no spaces, uppercase `X`.

The tests in `tests/` show the usage. Run them with `python3 -m unittest`.
