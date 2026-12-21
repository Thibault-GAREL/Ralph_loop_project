# Plan: Mini spreadsheet, built in six steps

- [ ] Step 1: cells and numbers

`Sheet()` starts empty. Cells are named by one letter `A`-`Z` and a row `1`-`99` (`A1`, `Z99`). Cell names are case-insensitive everywhere (`b2` is `B2`). Any other name raises `ValueError`.
`set(cell, text)`: `""` empties the cell. Any text not starting with `=` must be a number (optional spaces around, optional `-`, ASCII digits, optional `.` and digits): `"12"` is stored as `int`, `"2.5"` as `float`. Anything else raises `ValueError`.
`get(cell)` returns `None` for an empty cell and the number for a number cell.

- [ ] Step 2: formulas with numbers

A text starting with `=` is a formula. `get` returns its evaluated result (`int` or `float`), always recomputed from the current contents.
Grammar (spaces allowed between tokens): `expr := term (("+" | "-") term)*`, `term := factor (("*" | "/") factor)*`, `factor := number | "-" factor | "(" expr ")"`. Numbers are ASCII digits with an optional `.` and digits (no sign, use unary minus). `/` is true division (`7/2` is `3.5`).
A formula with a syntax error raises `ValueError` when it is set, and the cell keeps its previous content.

- [ ] Step 3: cell references

A formula may use cells: `factor := number | cell | "-" factor | "(" expr ")"`. A cell name in a formula is case-insensitive too, a bad name is a syntax error. An empty cell used in an expression counts as `0`. Changing a cell changes every formula that uses it.

- [ ] Step 4: functions over ranges

`factor` also accepts `FUNC "(" cell [":" cell] ")"`. `FUNC` is `SUM`, `MIN`, `MAX` or `AVG`, case-insensitive, any other name is a syntax error. Its argument is one cell or a rectangle `X:Y` given by any two opposite corners.
Functions ignore empty cells. `SUM` of nothing is `0`, `MIN`, `MAX` and `AVG` of nothing are `0` too. `AVG` is the sum divided by the count.

- [ ] Step 5: division by zero and errors

Division by zero gives the error string `"#DIV/0!"` as the value of the cell.
Errors propagate: an expression that meets an error returns it. Operands are evaluated left to right and the first error met wins. Functions read their rectangle row by row (top to bottom, left to right) and return the first error met.

- [ ] Step 6: cycles

A cell that depends on itself, directly or not, gives the error string `"#CYCLE!"`, and so does every cell depending on it. A cycle error propagates like any other error (first error met wins).
