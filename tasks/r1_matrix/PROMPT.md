Write `matrix.py`, a small toolkit for integer matrices. A matrix is a non-empty list of non-empty rows (lists), all of the same length, containing `int` values (a `bool` is not accepted).

- `transpose(m)` returns the transposed matrix.
- `multiply(a, b)` returns the matrix product. The number of columns of `a` must equal the number of rows of `b`.
- `identity(n)` returns the `n x n` identity matrix, `n` an `int` of at least 1.
- `trace(m)` returns the sum of the diagonal of a square matrix.
- `determinant(m)` returns the exact determinant (an `int`) of a square matrix, with the usual mathematical definition.
- `power(m, k)` returns `m` multiplied by itself `k` times, for a square `m` and an `int` `k >= 0`. `power(m, 0)` is the identity.

Raise `ValueError` for a structure that is not a matrix (empty, ragged rows), for incompatible shapes, for a non-square matrix where a square one is needed and for a bad `n` or `k`. Raise `TypeError` when an element is not an `int`. Never modify the input lists.

The tests in `tests/` check your work. Run them with `python3 -m unittest`. Do not modify the tests.
