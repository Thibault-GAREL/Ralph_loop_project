# Plan: Bank accounts with transfers, interest and undo, built in five steps

- [ ] Step 1: accounts

Amounts are `int` cents (a `bool` is never accepted as an `int`).
`open(account, overdraft=0)`: `account` is a non-empty `str` not yet used (else `ValueError`), `overdraft` an `int >= 0` (else `ValueError`): the balance may go down to `-overdraft`. A new account has a balance of 0.
`balance(account)` returns the balance, `history(account)` a new list of tuples `(kind, amount, balance_after)` (empty for a new account). An unknown account raises `KeyError` in every method.

- [ ] Step 2: deposit and withdraw

`deposit(account, amount)` and `withdraw(account, amount)` change the balance and add the history entries `("deposit", amount, balance_after)` and `("withdraw", amount, balance_after)`.
Errors, checked in this order, and a failed call changes nothing:
1. unknown account: `KeyError`,
2. `amount` not an `int > 0`: `ValueError`,
3. a withdrawal that would take the balance below `-overdraft`: `RuntimeError`.

- [ ] Step 3: transfers

`transfer(source, target, amount)` moves money and adds `("transfer_out", amount, balance_after)` to the source history and `("transfer_in", amount, balance_after)` to the target history.
Errors, checked in this order, and a failed call changes nothing:
1. unknown account: `KeyError`, the source first, then the target,
2. transfer to the same account: `ValueError`,
3. `amount` not an `int > 0`: `ValueError`,
4. a transfer that would take the source balance below `-overdraft`: `RuntimeError`.

- [ ] Step 4: interest

`interest(rate)`: `rate` is a decimal string such as `"1.5"` (ASCII digits, optional `.` and digits, greater than 0, else `ValueError`), in percent. For every account with a positive balance, in opening order, the gain is `balance * rate / 100` rounded half to even to a whole cent (use `decimal`, not `float`). An account with a gain greater than 0 gets it added and a history entry `("interest", gain, balance_after)`.

- [ ] Step 5: undo

`undo()`: cancels the last successful call among `open`, `deposit`, `withdraw`, `transfer` and `interest` (an `interest` call always counts, even if nobody gained anything), restoring balances, histories and accounts exactly. It returns the name of the cancelled method. Successive calls go further back. With nothing to undo it raises `RuntimeError`. A failed call is never undone.
