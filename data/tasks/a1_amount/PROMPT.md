Users of our expense app type amounts by hand, in all sorts of formats: `12`, `12,50 €`, `1 234.5`, and so on. Write `amount.py` with a function `parse_amount(text)` that returns the amount as an integer number of cents.

Reject anything that is unclear with a `ValueError`.

There are tests in `tests/`. Run them with `python3 -m unittest`.
