Write `bank.py` with a class `Bank`. Amounts are `int` cents (a `bool` is never accepted as an `int`).

- `open(account, overdraft=0)`: `account` is a non-empty `str` not yet used (else `ValueError`), `overdraft` an `int >= 0` (else `ValueError`): the balance may go down to `-overdraft`.
- `deposit(account, amount)`, `withdraw(account, amount)`, `transfer(source, target, amount)`.
- `balance(account)` and `history(account)` (a new list of tuples `(kind, amount, balance_after)`).
- `interest(rate)`: `rate` is a decimal string such as `"1.5"` (ASCII digits, optional `.` and digits, greater than 0, else `ValueError`), in percent. For every account with a positive balance, in opening order, the gain is `balance * rate / 100` rounded half to even to a whole cent (use `decimal`, not `float`). An account with a gain greater than 0 gets it added and a history entry `("interest", gain, balance_after)`.
- `undo()`: cancels the last successful call among `open`, `deposit`, `withdraw`, `transfer` and `interest` (an `interest` call always counts, even if nobody gained anything), restoring balances, histories and accounts exactly. It returns the name of the cancelled method. Successive calls go further back. With nothing to undo it raises `RuntimeError`.

History kinds: `"deposit"`, `"withdraw"`, `"transfer_out"` on the source, `"transfer_in"` on the target, `"interest"`.

Errors, checked in this order, and a failed call changes nothing:
1. unknown account: `KeyError` (for `transfer`, the source first, then the target),
2. `transfer` to the same account: `ValueError`,
3. `amount` not an `int > 0`: `ValueError`,
4. a withdrawal or transfer that would take the balance below `-overdraft`: `RuntimeError`.

The tests in `tests/` show the expected usage. Run them with `python3 -m unittest`.
