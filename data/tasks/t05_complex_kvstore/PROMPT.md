Write `kvstore.py`, an in-memory key-value store.

Class `KVStore(clock=time.monotonic)`:

- `set(key, value, ttl=None)` stores a string value. With `ttl` (seconds), the key expires at `clock() + ttl`. Setting a key again replaces its value and its expiry.
- `get(key)` returns the value, or `None` if the key is missing or expired.
- `delete(key)` removes the key and returns `True`, or returns `False` if it was missing or expired.
- `count(value)` returns how many live keys currently hold `value`.
- `begin()` opens a transaction. Transactions can be nested.
- `rollback()` undoes every change made since the matching `begin()`, values and expiries included, and closes that transaction.
- `commit()` closes the innermost transaction and keeps its changes, which then belong to the enclosing transaction if there is one.
- `rollback()` and `commit()` raise `RuntimeError` when no transaction is open.

An expired key behaves exactly like a missing key everywhere.

Command line: `python3 kvstore.py` reads one command per line on stdin and prints results on stdout:

- `SET key value` or `SET key value ttl`, prints nothing
- `GET key` prints the value or `NULL`
- `DELETE key` prints nothing
- `COUNT value` prints the number
- `BEGIN`, `ROLLBACK`, `COMMIT` print nothing, except `NO TRANSACTION` when none is open
- `END` stops the program (end of input stops it too)

The tests in `tests/` show the expected usage. Run them with `python3 -m unittest`.
