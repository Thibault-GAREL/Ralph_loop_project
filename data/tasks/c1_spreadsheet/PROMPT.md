Write `sheet.py` with a class `Sheet`, a tiny spreadsheet.

Cells are named by one letter `A`-`Z` and a row `1`-`99` (`A1`, `Z99`). Cell names are case-insensitive everywhere (`b2` is `B2`). Any other name raises `ValueError`.

- `set(cell, text)`: `""` empties the cell. A text starting with `=` is a formula. Any other text must be a number (optional spaces around, optional `-`, ASCII digits, optional `.` and digits): `"12"` is stored as `int`, `"2.5"` as `float`. Anything else raises `ValueError`. A formula with a syntax error raises `ValueError` when it is set, and the cell keeps its previous content.
- `get(cell)` returns the current value: `None` for an empty cell, the number for a number cell, the evaluated result (`int` or `float`) or an error string for a formula cell. Values are always recomputed from the current contents.

Formula grammar (spaces allowed between tokens):
- `expr := term (("+" | "-") term)*`, `term := factor (("*" | "/") factor)*`
- `factor := number | cell | "-" factor | "(" expr ")" | FUNC "(" cell [":" cell] ")"`
- numbers are ASCII digits with an optional `.` and digits (no sign, use unary minus).
- `FUNC` is `SUM`, `MIN`, `MAX` or `AVG`, case-insensitive. Its argument is one cell or a rectangle `X:Y` given by any two opposite corners.

Evaluation:
- An empty cell used in an expression counts as `0`. `/` is true division (`7/2` is `3.5`).
- Functions ignore empty cells. `SUM` of nothing is `0`, `MIN`, `MAX` and `AVG` of nothing are `0` too. `AVG` is the sum divided by the count.
- Division by zero gives the error `"#DIV/0!"`. A cell that depends on itself, directly or not, gives `"#CYCLE!"`, and so does every cell depending on it.
- Errors propagate: an expression that meets an error returns it. Operands are evaluated left to right and the first error met wins. Functions read their rectangle row by row (top to bottom, left to right) and return the first error met.

The tests in `tests/` show the expected usage. Run them with `python3 -m unittest`.
