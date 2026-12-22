Our accounting tool exports data rows that we need to read. Write `csvrow.py` with `parse_row(line)` that returns the list of fields of one row. Do not use the `csv` module.

Reject broken rows with a `ValueError`.

There are tests in `tests/`. Run them with `python3 -m unittest`.
