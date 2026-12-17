Create `roman.py` with two functions:

- `to_roman(n: int) -> str` converts an integer from 1 to 3999 to a Roman numeral, using the standard subtractive notation (IV, IX, XL, XC, CD, CM).
- `from_roman(s: str) -> int` converts a Roman numeral back to an integer.

Both functions raise `ValueError` on invalid input: integers outside 1 to 3999, and strings that are not the canonical uppercase numeral of a number in that range (for example `""`, `"IIII"`, `"IC"`, `"iv"`).

The tests in `tests/` show how the functions are used. Run them with `python3 -m unittest`.
