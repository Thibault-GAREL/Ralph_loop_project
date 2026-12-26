"""Multistep tasks (Ralph style): a PLAN.md lists the steps, the agent does one step per iteration.

These tasks make the loop do real work: the project cannot be finished in one iteration
without breaking the rules, so the stopping rule has to decide among many different
versions of the code. Each step is fully specified in PLAN.md: the scoring checks nothing
that the plan or the visible tests do not state.
"""

import importlib.util
from pathlib import Path

SPECS = []


def _spec_of(task_id):
    """Reuse the reference and generator of an already checked task."""
    path = Path(__file__).with_name("complex.py")
    module = importlib.util.module_from_spec(importlib.util.spec_from_file_location("complex_specs", path))
    module.__spec__.loader.exec_module(module)
    return next(s for s in module.SPECS if s["id"] == task_id)


# ---------------------------------------------------------------------------------------
_c1 = _spec_of("c1_spreadsheet")

SPECS.append(dict(
    id="m1_sheet", type="multistep", title="Mini spreadsheet, built in six steps",
    why="Same spreadsheet as c1_spreadsheet, but built step by step: each step adds a rule that the earlier code must keep.",
    module="sheet", names=["Sheet"],
    intro="We build `sheet.py`, a tiny spreadsheet with a class `Sheet`, step by step. The full plan is in `PLAN.md`: each step says exactly what to add.",
    stub=_c1["stub"],
    reference=_c1["reference"],
    steps=[
        dict(title="cells and numbers", text=r'''
`Sheet()` starts empty. Cells are named by one letter `A`-`Z` and a row `1`-`99` (`A1`, `Z99`). Cell names are case-insensitive everywhere (`b2` is `B2`). Any other name raises `ValueError`.
`set(cell, text)`: `""` empties the cell. Any text not starting with `=` must be a number (optional spaces around, optional `-`, ASCII digits, optional `.` and digits): `"12"` is stored as `int`, `"2.5"` as `float`. Anything else raises `ValueError`.
`get(cell)` returns `None` for an empty cell and the number for a number cell.
''',
             visible=[
                 ("empty_cell", "return Sheet().get('C9')"),
                 ("int_and_float", "s = Sheet()\ns.set('A1', ' 12 ')\ns.set('b2', '-2.5')\nreturn [s.get('a1'), s.get('B2')]"),
                 ("bad_name", "Sheet().set('A100', '1')"),
                 ("not_a_number", "Sheet().set('A1', '1e3')"),
             ],
             hidden=[
                 ("emptied", "s = Sheet()\ns.set('A1', '4')\ns.set('A1', '')\nreturn s.get('A1')"),
                 ("two_letters", "Sheet().get('AA1')"),
             ]),
        dict(title="formulas with numbers", text=r'''
A text starting with `=` is a formula. `get` returns its evaluated result (`int` or `float`), always recomputed from the current contents.
Grammar (spaces allowed between tokens): `expr := term (("+" | "-") term)*`, `term := factor (("*" | "/") factor)*`, `factor := number | "-" factor | "(" expr ")"`. Numbers are ASCII digits with an optional `.` and digits (no sign, use unary minus). `/` is true division (`7/2` is `3.5`).
A formula with a syntax error raises `ValueError` when it is set, and the cell keeps its previous content.
''',
             visible=[
                 ("precedence", "s = Sheet()\ns.set('B1', '=2 + 3 * 4')\nreturn s.get('B1')"),
                 ("unary_and_parentheses", "s = Sheet()\ns.set('A1', '=-(1 + 2) * 2 / 4')\nreturn s.get('A1')"),
                 ("syntax_error", "s = Sheet()\ns.set('A1', '=2 + * 3')"),
             ],
             hidden=[
                 ("failed_set_keeps_content", "s = Sheet()\ns.set('A1', '7')\ntry:\n    s.set('A1', '=(1')\nexcept ValueError:\n    pass\nreturn s.get('A1')"),
                 ("true_division", "s = Sheet()\ns.set('A1', '=7/2')\nreturn s.get('A1')"),
             ]),
        dict(title="cell references", text=r'''
A formula may use cells: `factor := number | cell | "-" factor | "(" expr ")"`. A cell name in a formula is case-insensitive too, a bad name is a syntax error. An empty cell used in an expression counts as `0`. Changing a cell changes every formula that uses it.
''',
             visible=[
                 ("reference", "s = Sheet()\ns.set('A1', '2')\ns.set('B1', '=A1 + 3 * a1')\nreturn s.get('B1')"),
                 ("empty_counts_zero", "s = Sheet()\ns.set('B1', '=C3 - 1')\nreturn s.get('B1')"),
             ],
             hidden=[
                 ("recomputed", "s = Sheet()\ns.set('A1', '1')\ns.set('B1', '=a1*10')\ns.set('A1', '2')\nreturn s.get('b1')"),
                 ("chain", "s = Sheet()\ns.set('A1', '=B1 + 1')\ns.set('B1', '=C1 * 2')\ns.set('C1', '3')\nreturn s.get('A1')"),
             ]),
        dict(title="functions over ranges", text=r'''
`factor` also accepts `FUNC "(" cell [":" cell] ")"`. `FUNC` is `SUM`, `MIN`, `MAX` or `AVG`, case-insensitive, any other name is a syntax error. Its argument is one cell or a rectangle `X:Y` given by any two opposite corners.
Functions ignore empty cells. `SUM` of nothing is `0`, `MIN`, `MAX` and `AVG` of nothing are `0` too. `AVG` is the sum divided by the count.
''',
             visible=[
                 ("sum_range", "s = Sheet()\nfor k, v in enumerate(['1', '2', '3.5'], 1):\n    s.set(f'A{k}', v)\ns.set('B1', '=SUM(A1:A3)')\nreturn s.get('B1')"),
                 ("avg_ignores_empty", "s = Sheet()\ns.set('A1', '4')\ns.set('A3', '8')\ns.set('B1', '=avg(A1:A3)')\nreturn s.get('B1')"),
             ],
             hidden=[
                 ("reversed_rectangle", "s = Sheet()\ns.set('A1', '5')\ns.set('B2', '-3')\ns.set('C1', '=min(B2:A1)')\nreturn s.get('C1')"),
                 ("unknown_function", "Sheet().set('A1', '=FOO(A1)')"),
             ]),
        dict(title="division by zero and errors", text=r'''
Division by zero gives the error string `"#DIV/0!"` as the value of the cell.
Errors propagate: an expression that meets an error returns it. Operands are evaluated left to right and the first error met wins. Functions read their rectangle row by row (top to bottom, left to right) and return the first error met.
''',
             visible=[
                 ("division_by_zero", "s = Sheet()\ns.set('A1', '=1 / (B1 - B1)')\nreturn s.get('A1')"),
                 ("error_propagates", "s = Sheet()\ns.set('A1', '=1/0')\ns.set('B1', '=A1 + 1')\nreturn s.get('B1')"),
             ],
             hidden=[
                 ("error_in_range", "s = Sheet()\ns.set('A2', '=1/0')\ns.set('B1', '=SUM(A1:A3)')\nreturn s.get('B1')"),
                 ("negated_error", "s = Sheet()\ns.set('A1', '=-(2/0)')\nreturn s.get('A1')"),
             ]),
        dict(title="cycles", text=r'''
A cell that depends on itself, directly or not, gives the error string `"#CYCLE!"`, and so does every cell depending on it. A cycle error propagates like any other error (first error met wins).
''',
             visible=[
                 ("cycle", "s = Sheet()\ns.set('A1', '=B1 + 1')\ns.set('B1', '=A1')\nreturn [s.get('A1'), s.get('B1')]"),
                 ("self_reference", "s = Sheet()\ns.set('A1', '=A1 * 2')\nreturn s.get('A1')"),
             ],
             hidden=[
                 ("depends_on_cycle", "s = Sheet()\ns.set('A1', '=A1')\ns.set('B1', '=A1 * 2')\nreturn s.get('B1')"),
                 ("cycle_through_range", "s = Sheet()\ns.set('A1', '=SUM(A1:B2)')\nreturn s.get('A1')"),
             ]),
    ],
    gen=_c1["gen"],
    added=_c1["added"],
    mutants=_c1["mutants"],
    rubric="Done means every step of PLAN.md works, earlier steps included, as checked against the reference on random sequences of operations.",
))


def _multistep(task_id, new_id, title, intro, steps, why):
    """A multistep version of an already checked complex task: same reference, oracle and generator."""
    c = _spec_of(task_id)
    return dict(id=new_id, type="multistep", title=title, why=why, module=c["module"], names=c["names"],
                intro=intro, stub=c["stub"], reference=c["reference"], steps=steps, gen=c["gen"],
                mutants=c["mutants"],
                rubric="Done means every step of PLAN.md works, earlier steps included, as checked against the reference on random sequences of operations.")


SAME = "Same rules as {0}, built step by step: each step adds a rule that the earlier code must keep."

# ---------------------------------------------------------------------------------------
SPECS.append(_multistep("c2_bank", "m2_bank", "Bank accounts with transfers, interest and undo, built in five steps",
    "We build `bank.py`, a class `Bank`, step by step. The full plan is in `PLAN.md`: each step says exactly what to add.",
    why=SAME.format("c2_bank"), steps=[
    dict(title="accounts", text=r'''
Amounts are `int` cents (a `bool` is never accepted as an `int`).
`open(account, overdraft=0)`: `account` is a non-empty `str` not yet used (else `ValueError`), `overdraft` an `int >= 0` (else `ValueError`): the balance may go down to `-overdraft`. A new account has a balance of 0.
`balance(account)` returns the balance, `history(account)` a new list of tuples `(kind, amount, balance_after)` (empty for a new account). An unknown account raises `KeyError` in every method.
''', visible=[
        ("new_account", "b = Bank()\nb.open('a')\nreturn [b.balance('a'), b.history('a')]"),
        ("duplicate_account", "b = Bank()\nb.open('a')\nb.open('a')"),
        ("unknown_account", "Bank().balance('nobody')"),
    ], hidden=[
        ("negative_overdraft", "Bank().open('a', overdraft=-1)"),
        ("empty_name", "Bank().open('')"),
    ]),
    dict(title="deposit and withdraw", text=r'''
`deposit(account, amount)` and `withdraw(account, amount)` change the balance and add the history entries `("deposit", amount, balance_after)` and `("withdraw", amount, balance_after)`.
Errors, checked in this order, and a failed call changes nothing:
1. unknown account: `KeyError`,
2. `amount` not an `int > 0`: `ValueError`,
3. a withdrawal that would take the balance below `-overdraft`: `RuntimeError`.
''', visible=[
        ("deposit_withdraw", "b = Bank()\nb.open('a')\nb.deposit('a', 500)\nb.withdraw('a', 200)\nreturn [b.balance('a'), b.history('a')]"),
        ("overdraft_limit", "b = Bank()\nb.open('a', overdraft=100)\nb.withdraw('a', 100)\nb.withdraw('a', 1)"),
    ], hidden=[
        ("bool_amount", "b = Bank()\nb.open('a')\nb.deposit('a', True)"),
        ("failed_withdraw_changes_nothing", "b = Bank()\nb.open('a')\ntry:\n    b.withdraw('a', 5)\nexcept RuntimeError:\n    pass\nreturn [b.balance('a'), b.history('a')]"),
    ]),
    dict(title="transfers", text=r'''
`transfer(source, target, amount)` moves money and adds `("transfer_out", amount, balance_after)` to the source history and `("transfer_in", amount, balance_after)` to the target history.
Errors, checked in this order, and a failed call changes nothing:
1. unknown account: `KeyError`, the source first, then the target,
2. transfer to the same account: `ValueError`,
3. `amount` not an `int > 0`: `ValueError`,
4. a transfer that would take the source balance below `-overdraft`: `RuntimeError`.
''', visible=[
        ("transfer", "b = Bank()\nb.open('a')\nb.open('b')\nb.deposit('a', 1000)\nb.transfer('a', 'b', 250)\nreturn [b.history('a'), b.history('b')]"),
    ], hidden=[
        ("error_order_target_before_amount", "b = Bank()\nb.open('a')\nb.transfer('a', 'zz', -1)"),
        ("same_account_before_amount", "b = Bank()\nb.open('a')\nb.transfer('a', 'a', 0)"),
    ]),
    dict(title="interest", text=r'''
`interest(rate)`: `rate` is a decimal string such as `"1.5"` (ASCII digits, optional `.` and digits, greater than 0, else `ValueError`), in percent. For every account with a positive balance, in opening order, the gain is `balance * rate / 100` rounded half to even to a whole cent (use `decimal`, not `float`). An account with a gain greater than 0 gets it added and a history entry `("interest", gain, balance_after)`.
''', visible=[
        ("simple_interest", "b = Bank()\nb.open('a')\nb.deposit('a', 1000)\nb.interest('1.5')\nreturn b.history('a')"),
        ("bad_rate", "Bank().interest('0')"),
    ], hidden=[
        ("interest_half_even", "b = Bank()\nb.open('a')\nb.open('b')\nb.deposit('a', 250)\nb.deposit('b', 350)\nb.interest('2')\nreturn [b.history('a'), b.history('b')]"),
        ("negative_balance_no_interest", "b = Bank()\nb.open('a', overdraft=50)\nb.withdraw('a', 10)\nb.interest('5')\nreturn b.history('a')"),
    ]),
    dict(title="undo", text=r'''
`undo()`: cancels the last successful call among `open`, `deposit`, `withdraw`, `transfer` and `interest` (an `interest` call always counts, even if nobody gained anything), restoring balances, histories and accounts exactly. It returns the name of the cancelled method. Successive calls go further back. With nothing to undo it raises `RuntimeError`. A failed call is never undone.
''', visible=[
        ("undo_twice", "b = Bank()\nb.open('a')\nb.deposit('a', 10)\nb.deposit('a', 20)\nreturn [b.undo(), b.undo(), b.balance('a')]"),
    ], hidden=[
        ("undo_open_removes_account", "b = Bank()\nb.open('a')\nb.undo()\nreturn b.balance('a')"),
        ("failed_call_not_undoable", "b = Bank()\nb.open('a')\ntry:\n    b.withdraw('a', 5)\nexcept RuntimeError:\n    pass\nreturn b.undo()"),
        ("undo_interest_without_gain", "b = Bank()\nb.open('a')\nb.interest('1')\nreturn [b.undo(), b.undo()]"),
        ("nothing_to_undo", "Bank().undo()"),
    ]),
]))

# ---------------------------------------------------------------------------------------
SPECS.append(_multistep("c3_inventory", "m3_inventory", "Stock in cost lots, built in five steps",
    "We build `inventory.py`, a class `Inventory` that tracks stock in cost lots, step by step. The full plan is in `PLAN.md`: each step says exactly what to add.",
    why=SAME.format("c3_inventory"), steps=[
    dict(title="receiving stock", text=r'''
Quantities and costs are `int` (a `bool` is never accepted). A `sku` is a non-empty `str`. Invalid arguments raise `ValueError`, in every method of the class.
`receive(sku, qty, unit_cost)`: `qty > 0`, `unit_cost >= 0` (cents). Adds a lot at the end (newest). If the newest existing lot of that sku has the same `unit_cost`, the quantity is added to it instead.
`stock(sku)`: units on hand (0 for an unknown sku).
`lots(sku)`: a new list of `(qty, unit_cost)` tuples, oldest first. Empty lots never appear.
''', visible=[
        ("merge_same_cost", "inv = Inventory()\ninv.receive('a', 2, 5)\ninv.receive('a', 3, 5)\nreturn [inv.lots('a'), inv.stock('a')]"),
        ("bad_qty", "Inventory().receive('a', 0, 5)"),
    ], hidden=[
        ("merge_only_with_newest", "inv = Inventory()\ninv.receive('a', 1, 5)\ninv.receive('a', 1, 6)\ninv.receive('a', 1, 5)\nreturn inv.lots('a')"),
        ("bool_qty", "Inventory().receive('a', True, 1)"),
        ("unknown_stock_zero", "return Inventory().stock('ghost')"),
        ("empty_sku_lots", "Inventory().lots('')"),
    ]),
    dict(title="shipping, oldest first", text=r'''
`ship(sku, qty)`: `qty > 0`. Removes `qty` units taking the oldest lots first (FIFO) and returns the total cost of the removed units. If the stock is smaller than `qty`, raise `RuntimeError` and change nothing.
''', visible=[
        ("fifo_cost", "inv = Inventory()\ninv.receive('pen', 10, 100)\ninv.receive('pen', 10, 150)\nreturn [inv.ship('pen', 15), inv.lots('pen')]"),
        ("not_enough", "inv = Inventory()\ninv.receive('a', 2, 5)\ninv.ship('a', 3)"),
    ], hidden=[
        ("failed_ship_changes_nothing", "inv = Inventory()\ninv.receive('a', 2, 5)\ntry:\n    inv.ship('a', 9)\nexcept RuntimeError:\n    pass\nreturn [inv.stock('a'), inv.lots('a')]"),
        ("ship_zero", "inv = Inventory()\ninv.receive('a', 2, 5)\ninv.ship('a', 0)"),
    ]),
    dict(title="write-offs, newest first", text=r'''
`write_off(sku, qty)`: like `ship`, but takes the newest lots first (damaged goods are the latest ones) and returns their cost.
''', visible=[
        ("write_off_newest", "inv = Inventory()\ninv.receive('a', 5, 10)\ninv.receive('a', 5, 20)\nreturn [inv.write_off('a', 7), inv.lots('a')]"),
    ], hidden=[
        ("merge_after_write_off", "inv = Inventory()\ninv.receive('a', 2, 5)\ninv.receive('a', 2, 7)\ninv.write_off('a', 2)\ninv.receive('a', 1, 5)\nreturn inv.lots('a')"),
    ]),
    dict(title="stock value", text=r'''
`value(sku=None)`: total cost of the units on hand for one sku, or for all skus when `sku` is `None`.
''', visible=[
        ("value", "inv = Inventory()\ninv.receive('a', 2, 5)\ninv.receive('b', 1, 7)\nreturn [inv.value('a'), inv.value()]"),
    ], hidden=[
        ("value_after_ship", "inv = Inventory()\ninv.receive('a', 2, 5)\ninv.receive('a', 2, 9)\ninv.ship('a', 3)\nreturn [inv.value('a'), inv.value('ghost')]"),
    ]),
    dict(title="minimum stock alerts", text=r'''
`set_minimum(sku, qty)`: `qty >= 0`, the minimum stock wanted for this sku (`0` removes it).
`alerts()`: sorted list of the skus whose stock is below their minimum.
''', visible=[
        ("alerts", "inv = Inventory()\ninv.set_minimum('b', 5)\ninv.set_minimum('a', 1)\ninv.receive('a', 1, 0)\nreturn inv.alerts()"),
    ], hidden=[
        ("minimum_zero_removes", "inv = Inventory()\ninv.set_minimum('a', 3)\ninv.set_minimum('a', 0)\nreturn inv.alerts()"),
        ("negative_minimum", "Inventory().set_minimum('a', -1)"),
    ]),
]))

# ---------------------------------------------------------------------------------------
SPECS.append(_multistep("c4_calendar", "m4_calendar", "Meeting room bookings, built in six steps",
    "We build `calendar_rooms.py`, a class `Calendar(rooms)` for one day of meeting rooms, step by step. The full plan is in `PLAN.md`: each step says exactly what to add.",
    why=SAME.format("c4_calendar"), steps=[
    dict(title="rooms and simple bookings", text=r'''
`Calendar(rooms)`: `rooms` is a list of distinct non-empty `str` (else `ValueError`). Times are `int` minutes after midnight (a `bool` is never accepted).
`book(room, start, end, who)` returns a booking id: `1` for the first successful booking, then `2`, `3`... Checks, in this order:
1. `room` must exist, else `KeyError`.
2. `start` and `end` must be `int`, `480 <= start < end <= 1200` (8:00 to 20:00), both multiples of 15, and `who` a non-empty `str`, else `ValueError`.
''', visible=[
        ("book_and_ids", "c = Calendar(['red', 'blue'])\nreturn [c.book('red', 540, 600, 'ana'), c.book('blue', 540, 600, 'bo')]"),
        ("bad_quarter", "Calendar(['red']).book('red', 545, 600, 'ana')"),
    ], hidden=[
        ("room_checked_before_values", "Calendar(['red']).book('green', 1, 0, '')"),
        ("duplicate_rooms", "Calendar(['red', 'red'])"),
    ]),
    dict(title="a room holds one booking at a time", text=r'''
Third check of `book`: the room must be free during `[start, end)`, else `RuntimeError`. Bookings that only touch (one ends when the other starts) do not overlap. A failed booking takes no id.
''', visible=[
        ("room_busy", "c = Calendar(['red'])\nc.book('red', 540, 600, 'ana')\nc.book('red', 585, 615, 'bo')"),
        ("touching_ok", "c = Calendar(['red'])\nc.book('red', 540, 600, 'ana')\nreturn c.book('red', 600, 660, 'bo')"),
    ], hidden=[
        ("failed_takes_no_id", "c = Calendar(['red'])\nc.book('red', 540, 600, 'ana')\ntry:\n    c.book('red', 540, 555, 'bo')\nexcept RuntimeError:\n    pass\nreturn c.book('red', 600, 615, 'bo')"),
    ]),
    dict(title="a person is in one place at a time", text=r'''
Fourth check of `book`: `who` must not already have an overlapping booking in any room, else `RuntimeError`. Touching bookings do not overlap.
''', visible=[
        ("person_busy", "c = Calendar(['red', 'blue'])\nc.book('red', 540, 600, 'ana')\nc.book('blue', 570, 630, 'ana')"),
    ], hidden=[
        ("person_touching_ok", "c = Calendar(['red', 'blue'])\nc.book('red', 540, 600, 'ana')\nreturn c.book('blue', 600, 630, 'ana')"),
    ]),
    dict(title="cancelling", text=r'''
`cancel(booking_id)` removes a booking, `KeyError` if it does not exist (or was already cancelled). Ids are never reused.
''', visible=[
        ("cancel_frees_room", "c = Calendar(['red'])\na = c.book('red', 540, 600, 'ana')\nc.cancel(a)\nreturn c.book('red', 540, 600, 'bo')"),
    ], hidden=[
        ("ids_not_reused", "c = Calendar(['red'])\na = c.book('red', 480, 495, 'x')\nc.cancel(a)\nreturn c.book('red', 480, 495, 'x')"),
        ("cancel_twice", "c = Calendar(['red'])\nc.cancel(c.book('red', 480, 495, 'x'))\nc.cancel(1)"),
    ]),
    dict(title="free slots", text=r'''
`free_slots(room, length)`: `KeyError` for an unknown room, `length` must be an `int >= 15` and a multiple of 15 (else `ValueError`). Returns the maximal free intervals `(start, end)` of that room between 480 and 1200, in time order, keeping only those at least `length` minutes long.
''', visible=[
        ("free_slots", "c = Calendar(['red'])\nc.book('red', 540, 600, 'ana')\nc.book('red', 660, 720, 'bo')\nreturn c.free_slots('red', 60)"),
    ], hidden=[
        ("whole_day_free", "return Calendar(['red']).free_slots('red', 720)"),
        ("bad_length", "Calendar(['red']).free_slots('red', 20)"),
    ]),
    dict(title="bookings of a person", text=r'''
`bookings_of(who)`: list of `(booking_id, room, start, end)` for that person, sorted by start, then by room name.
''', visible=[
        ("bookings_of", "c = Calendar(['red', 'blue'])\nc.book('red', 600, 615, 'x')\nc.book('blue', 480, 495, 'x')\nreturn c.bookings_of('x')"),
    ], hidden=[
        ("bookings_sorted", "c = Calendar(['b', 'a'])\nc.book('b', 600, 615, 'x')\nc.book('b', 480, 495, 'y')\nc.book('a', 480, 495, 'z')\nreturn [c.bookings_of('x'), c.free_slots('b', 15)]"),
        ("nobody", "return Calendar(['a']).bookings_of('ghost')"),
    ]),
]))

# ---------------------------------------------------------------------------------------
SPECS.append(_multistep("c5_cache", "m5_cache", "LRU cache with expiry and statistics, built in five steps",
    "We build `lru.py`, a class `Cache(capacity, clock=time.monotonic)`, a least-recently-used cache whose entries can expire, step by step. The full plan is in `PLAN.md`: each step says exactly what to add.",
    why=SAME.format("c5_cache"), steps=[
    dict(title="least recently used cache", text=r'''
`capacity` is an `int >= 1` (a `bool` is not accepted, else `ValueError`).
`put(key, value)`: if the key is present, replace its value and make it the most recent. Otherwise, if the cache is full, evict the least recently used entry, then insert the new entry as the most recent.
`get(key, default=None)`: returns the value and makes it the most recent, or returns `default`.
`keys()`: list of the keys from least to most recently used. `len(cache)`: number of entries.
''', visible=[
        ("lru_eviction", "c = Cache(2)\nc.put('a', 1)\nc.put('b', 2)\nc.get('a')\nc.put('c', 3)\nreturn c.keys()"),
        ("bad_capacity", "Cache(0)"),
    ], hidden=[
        ("update_moves_to_end", "c = Cache(2)\nc.put('a', 1)\nc.put('b', 2)\nc.put('a', 10)\nc.put('c', 3)\nreturn [c.keys(), c.get('a'), len(c)]"),
        ("default", "return Cache(1).get('x', 0)"),
    ]),
    dict(title="peek and delete", text=r'''
`peek(key)`: returns the value or `None`, without changing recency.
`delete(key)`: removes the key, returns `True` if an entry was removed, `False` otherwise.
''', visible=[
        ("peek_keeps_order", "c = Cache(2)\nc.put('a', 1)\nc.put('b', 2)\nc.peek('a')\nc.put('c', 3)\nreturn c.keys()"),
    ], hidden=[
        ("delete", "c = Cache(2)\nc.put('a', 1)\nreturn [c.delete('a'), c.delete('a'), c.keys()]"),
    ]),
    dict(title="expiry", text=r'''
`clock()` returns the current time in seconds. An entry put with `put(key, value, ttl)` expires at `clock() + ttl` (at that exact time it is already expired). `ttl` is `None` (never expires) or an `int` or `float` greater than 0 (else `ValueError`). An expired entry behaves as absent everywhere.
`put` on a key that holds a live entry replaces its value and expiry. Otherwise (missing or expired key, an expired one is first removed): if the cache already holds `capacity` entries (expired ones included), first remove every expired entry, then, if it is still full, evict the least recently used entry.
`keys()` lists the live keys, `len(cache)` counts the live entries, and neither removes anything.
''', visible=[
        ("expiry", "now = [0.0]\nc = Cache(3, clock=lambda: now[0])\nc.put('a', 1, ttl=5)\nnow[0] = 5.0\nreturn c.get('a', 'gone')"),
    ], hidden=[
        ("expired_removed_before_eviction", "now = [0.0]\nc = Cache(2, clock=lambda: now[0])\nc.put('a', 1, ttl=1)\nc.put('b', 2)\nnow[0] = 2.0\nc.put('c', 3)\nreturn c.keys()"),
        ("bool_ttl", "Cache(1).put('a', 1, ttl=True)"),
    ]),
    dict(title="resize", text=r'''
`resize(capacity)`: same rule as the constructor. If more entries than the new capacity remain, first remove every expired entry, then evict least recently used entries until the size fits.
''', visible=[
        ("resize_evicts_oldest", "c = Cache(3)\nfor k in 'abc':\n    c.put(k, k)\nc.resize(1)\nreturn c.keys()"),
    ], hidden=[
        ("resize_bad", "Cache(3).resize(0)"),
    ]),
    dict(title="statistics", text=r'''
`stats()`: a new dict `{"hits", "misses", "evictions", "expirations"}`. A `get` that finds a live entry is a hit, else a miss (`peek` changes no counter). `evictions` counts least recently used entries removed by `put` and `resize`. `expirations` counts expired entries removed by `get`, `peek`, `put`, `delete` and `resize`. `keys()` and `len()` never remove anything and change no counter.
''', visible=[
        ("stats_after_eviction", "c = Cache(2)\nc.put('a', 1)\nc.put('b', 2)\nc.get('a')\nc.put('c', 3)\nreturn c.stats()"),
        ("stats_expired", "now = [0.0]\nc = Cache(3, clock=lambda: now[0])\nc.put('a', 1, ttl=5)\nnow[0] = 5.0\nc.get('a', 'gone')\nreturn c.stats()"),
    ], hidden=[
        ("miss_counts", "c = Cache(1)\nreturn [c.get('x'), c.get('x', 0), c.stats()]"),
        ("len_does_not_count", "now = [0.0]\nc = Cache(2, clock=lambda: now[0])\nc.put('a', 1, ttl=1)\nnow[0] = 3.0\nreturn [len(c), c.stats(), c.delete('a'), c.stats()]"),
    ]),
]))

# ---------------------------------------------------------------------------------------
SPECS.append(_multistep("c6_orderbook", "m6_orderbook", "Order matching engine, built in five steps",
    "We build `orderbook.py`, a class `OrderBook`, a matching engine for one product, step by step. The full plan is in `PLAN.md`: each step says exactly what to add.",
    why=SAME.format("c6_orderbook"), steps=[
    dict(title="resting limit orders", text=r'''
`submit(side, qty, price=None)` returns `(order_id, trades)`. `side` is `"buy"` or `"sell"`, `qty` an `int > 0`, `price` an `int > 0` (a limit order) or `None` (a market order, see a later step). Invalid arguments raise `ValueError` (a `bool` is not an `int`). Order ids are `1, 2, 3...` in submission order.
A limit order that does not cross the other side rests in the book and gives no trade.
`best_bid()` and `best_ask()` return the best resting price (highest buy, lowest sell) or `None`.
''', visible=[
        ("best_prices", "ob = OrderBook()\nob.submit('buy', 1, 10)\nob.submit('buy', 2, 12)\nreturn [ob.submit('sell', 1, 15), ob.best_bid(), ob.best_ask()]"),
        ("bad_qty", "OrderBook().submit('buy', 0, 10)"),
    ], hidden=[
        ("bool_price", "OrderBook().submit('sell', 1, True)"),
        ("bad_side", "OrderBook().submit('hold', 1, 10)"),
    ]),
    dict(title="depth of the book", text=r'''
`depth(side)` returns a list of `(price, total_qty)` for the resting orders of that side, best price first (highest for `"buy"`, lowest for `"sell"`). Invalid side: `ValueError`.
''', visible=[
        ("depth", "ob = OrderBook()\nob.submit('buy', 1, 10)\nob.submit('buy', 2, 12)\nob.submit('buy', 3, 10)\nreturn ob.depth('buy')"),
    ], hidden=[
        ("depth_sell", "ob = OrderBook()\nob.submit('sell', 1, 20)\nob.submit('sell', 4, 18)\nreturn [ob.depth('sell'), ob.depth('buy')]"),
        ("depth_bad_side", "OrderBook().depth('both')"),
    ]),
    dict(title="matching limit orders", text=r'''
An incoming buy order matches resting sell orders from the lowest price up, an incoming sell order matches resting buy orders from the highest price down. At the same price, the oldest resting order comes first. A limit order only matches prices at least as good as its own price (a buy at 100 takes asks <= 100, a sell at 100 takes bids >= 100). Each fill produces a trade `(buy_order_id, sell_order_id, price, qty)` at the resting order's price, in the order the fills happen.
After matching, the rest of a limit order rests in the book (keeping its arrival time for priority). A partially filled resting order keeps its priority.
''', visible=[
        ("simple_cross", "ob = OrderBook()\nob.submit('sell', 5, 101)\nreturn ob.submit('buy', 3, 102)"),
        ("price_time_priority", "ob = OrderBook()\nob.submit('sell', 2, 100)\nob.submit('sell', 2, 99)\nob.submit('sell', 2, 99)\nreturn ob.submit('buy', 5, 100)"),
    ], hidden=[
        ("limit_not_crossing", "ob = OrderBook()\nob.submit('sell', 1, 105)\nreturn [ob.submit('buy', 1, 104), ob.best_bid(), ob.best_ask()]"),
        ("partial_keeps_priority", "ob = OrderBook()\nob.submit('buy', 5, 10)\nob.submit('buy', 5, 10)\nob.submit('sell', 3, 10)\nreturn ob.submit('sell', 4, 9)"),
        ("sell_takes_highest_bid", "ob = OrderBook()\nob.submit('buy', 1, 98)\nob.submit('buy', 1, 99)\nreturn ob.submit('sell', 2, 97)"),
    ]),
    dict(title="market orders", text=r'''
A market order (`price=None`) matches like a limit order with no price limit. The rest of a market order is cancelled, it never rests. Market orders also take an order id.
''', visible=[
        ("market_rest_cancelled", "ob = OrderBook()\nob.submit('buy', 1, 50)\nreturn [ob.submit('sell', 4), ob.depth('sell'), ob.depth('buy')]"),
    ], hidden=[
        ("market_id_counts", "ob = OrderBook()\nob.submit('sell', 1)\nreturn ob.submit('buy', 1, 5)[0]"),
    ]),
    dict(title="cancelling", text=r'''
`cancel(order_id)` removes a resting order and returns `True`, or returns `False` if it is not resting (unknown, filled, cancelled or a market order).
''', visible=[
        ("cancel", "ob = OrderBook()\noid, _ = ob.submit('buy', 1, 10)\nreturn [ob.cancel(oid), ob.best_bid()]"),
    ], hidden=[
        ("cancel_twice", "ob = OrderBook()\noid, _ = ob.submit('buy', 1, 10)\nreturn [ob.cancel(oid), ob.cancel(oid), ob.cancel(99)]"),
        ("cancel_filled", "ob = OrderBook()\nob.submit('sell', 1, 10)\nob.submit('buy', 1, 10)\nreturn ob.cancel(1)"),
    ]),
]))


# =======================================================================================
# Hard multistep tasks: the oracle is the standard library, which the agent may not use.
# Every rule is written in PLAN.md, the forbidden module is shown by a visible test.
# =======================================================================================
MULTI_INTRO = ("We build `{module}.py` step by step. The full plan is in `PLAN.md`: each step says exactly "
               "what to add. Do not import {forbid} (a test checks it): the point is to write the logic.")

# Scenarios added on 2026-12-26 (docs/verification_log.md). Both plans write these two rules.
_CLASSES = [r"[\D]", r"[\W]", r"[\S]", r"[^\D]", r"[^\W]", r"[^\S]", r"[1\D]", r"[a\W]", r"[ \S]", r"[^a\D]", r"[^1\W]",
            r"[^\-\S]", r"[0-4\D]", r"[\D\d]", r"[^\W_]", r"[\S\W]", r"[^\d\S]", r"[a-c\W1]"]
_ADDED_BOTH = {
    "negated_sets_in_classes":
        [f"return [match({c!r}, t) for t in ('5', '1', 'a', 'z', '_', ' ', '.', '-', '')]" for c in _CLASSES]
        + [r"return search('[\\D]+', '12ab3')", r"return search('[^\\W]{2}', '. ab')", r"return match('(x[\\S])*', 'xax1')"],
    "quantifier_after_a_count_of_one":
        [f"return {fn}({p!r}, 'aa')" for fn in ("match", "search")
         for p in ("a{1}*", "a{1}+", "a{1}?", "a{1}{2}", "a{1,1}*", "(a){1}+", "[a]{1}*", ".{1}{1}")],
}
# Only the full plan (m7) writes these: `\d` is 0-9, `\w` is a-zA-Z0-9_, `\s` is six characters, `$` is the end.
_ADDED_FULL_PLAN = {
    "sets_are_ascii":
        [f"return [match({p!r}, t) for t in ('٣', '３', 'é', 'Ω', '\\x1c', '\\x1f', '\\x85', '\\xa0', '\\v', '\\f', '7')]"
         for p in (r"\d", r"\w", r"\s", r"\D", r"\W", r"\S", r"[\d]", r"[^\w]", r"[\S]")],
    "dollar_is_the_very_end":
        ["return search('c$', 'abc\\n')", "return search('a$', 'a\\na')", "return search('$', 'a\\n')",
         "return search('(b$|c)', 'ab\\nc')", "return match('a$', 'a\\n')"],
}

_MATCH = "return _re.fullmatch(pattern, _text(text)) is not None"
_SEARCH = "found = _re.search(pattern, _text(text))"


def _rewriting_mutant(helper):
    """A mutant whose engine first rewrites the pattern with `helper` (the bug), validation included."""
    return [("def match(pattern, text):\n    _validate(pattern)", helper + "\n\ndef match(pattern, text):\n    _validate(pattern := _bug(pattern))"),
            ("def search(pattern, text):\n    _validate(pattern)", "def search(pattern, text):\n    _validate(pattern := _bug(pattern))")]


_TINYRE_MUTANTS = {
    "match_is_search": [(_MATCH, _MATCH.replace("fullmatch", "search"))],
    # the bug of run m7_tinyre_low_r1, iteration 8: `[\D]` matches the digits
    "negated_sets_inverted_in_classes": _rewriting_mutant(r'''def _bug(pattern):
    if not isinstance(pattern, str):
        return pattern
    out, inside, i = "", False, 0
    while i < len(pattern):
        if pattern[i] == "\\":
            pair = pattern[i:i + 2]
            out += pair.lower() if inside and pair[1:] in ("D", "W", "S") else pair
            i += 2
            continue
        inside = pattern[i] == "[" or (inside and pattern[i] != "]")
        out += pattern[i]
        i += 1
    return out
'''),
    # the bug of runs m7 r2 and r5, n7 r1 and r5: a count of one is stored like "no quantifier"
    "count_of_one_forgotten": _rewriting_mutant(r'''def _bug(pattern):
    if not isinstance(pattern, str):
        return pattern
    for count in ("{1}", "{1,1}"):
        for after in "*+?{":
            for before in "ab1 ._-)]":
                pattern = pattern.replace(before + count + after, before + after)
    return pattern
'''),
}

SPECS.append(dict(
    id="m7_tinyre", type="multistep", title="A small regular expression engine, built in eight steps",
    why="A backtracking matcher with classes, groups, counts, search priority and strict validation: hard to get fully right.",
    module="tinyre", names=["match", "search"], forbid=["re", "importlib", "fnmatch", "sre_compile", "sre_parse"],
    intro=MULTI_INTRO.format(module="tinyre", forbid="`re` or any other regular expression module"),
    stub=r'''
def match(pattern, text):
    raise NotImplementedError


def search(pattern, text):
    raise NotImplementedError
''',
    reference=r'''
import importlib

_re = importlib.import_module("re")   # the oracle only: the agent writes its own engine

META = set(".^$*+?{}[]()|\\")
CLASS_ESCAPES = set("dwsDWS")
CLASS_LITERAL_ESCAPES = set("][\\-^")


def _validate(pattern):
    if not isinstance(pattern, str):
        raise ValueError("pattern must be a str")
    i, n = 0, len(pattern)
    depth = 0
    can_repeat = False          # is there an atom just before (not an anchor, not a quantifier)?
    while i < n:
        c = pattern[i]
        if c == "\\":
            if i + 1 >= n:
                raise ValueError("trailing backslash")
            e = pattern[i + 1]
            if e not in META and e not in CLASS_ESCAPES:
                raise ValueError(f"bad escape \\{e}")
            i += 2
            can_repeat = True
        elif c == "[":
            i += 1
            if i < n and pattern[i] == "^":
                i += 1
            items = 0
            while True:
                if i >= n:
                    raise ValueError("unterminated class")
                c = pattern[i]
                if c == "]":
                    break
                if c == "\\":
                    if i + 1 >= n:
                        raise ValueError("trailing backslash")
                    e = pattern[i + 1]
                    if e not in CLASS_ESCAPES and e not in CLASS_LITERAL_ESCAPES:
                        raise ValueError(f"bad escape in class \\{e}")
                    i += 2
                elif c in "[-":
                    raise ValueError(f"unescaped {c} in class")
                elif i + 2 < n and pattern[i + 1] == "-" and pattern[i + 2] not in "]\\[-":
                    if pattern[i + 2] < c:
                        raise ValueError("bad range")
                    i += 3
                else:
                    i += 1
                items += 1
            if items == 0:
                raise ValueError("empty class")
            i += 1
            can_repeat = True
        elif c == "(":
            depth += 1
            i += 1
            can_repeat = False
        elif c == ")":
            depth -= 1
            if depth < 0:
                raise ValueError("unbalanced )")
            i += 1
            can_repeat = True
        elif c == "|":
            i += 1
            can_repeat = False
        elif c in "^$":
            i += 1
            can_repeat = False
        elif c in "*+?{":
            if not can_repeat:
                raise ValueError("nothing to repeat")
            if c == "{":
                j = pattern.find("}", i)
                body = pattern[i + 1:j] if j != -1 else ""
                parts = body.split(",")
                if j == -1 or len(parts) > 2 or not parts[0].isdigit() or not parts[0].isascii() or \
                        (len(parts) == 2 and parts[1] != "" and not (parts[1].isdigit() and parts[1].isascii())):
                    raise ValueError("bad count")
                if len(parts) == 2 and parts[1] != "" and int(parts[1]) < int(parts[0]):
                    raise ValueError("bad count range")
                i = j + 1
            else:
                i += 1
            can_repeat = False
        elif c == "}" or c == "]":
            raise ValueError(f"unescaped {c}")
        else:
            i += 1
            can_repeat = True
    if depth != 0:
        raise ValueError("unbalanced (")


def _text(text):
    if not isinstance(text, str):
        raise ValueError("text must be a str")
    return text


def _python(pattern):
    """The same pattern for Python's `re`, read as PLAN.md says: `$` is the very end of the text only."""
    out, inside, i = "", False, 0
    while i < len(pattern):
        c = pattern[i]
        if c == "\\":
            out += pattern[i:i + 2]
            i += 2
            continue
        inside = c == "[" or (inside and c != "]")
        out += r"\Z" if c == "$" and not inside else c
        i += 1
    return out


def match(pattern, text):
    _validate(pattern)
    return _re.fullmatch(_python(pattern), _text(text), _re.ASCII) is not None


def search(pattern, text):
    _validate(pattern)
    found = _re.search(_python(pattern), _text(text), _re.ASCII)   # ASCII: the sets of the plan
    return None if found is None else found.span()
''',
    steps=[
        dict(title="literals and the dot", text=r'''
`match(pattern, text)` returns `True` if the WHOLE text matches the pattern, else `False`.
Metacharacters are `. ^ $ * + ? { } [ ] ( ) | \`. Any other character of the pattern is a literal that matches itself. `.` matches any one character except a newline. A `\` followed by a metacharacter matches that character literally (`\.` matches a dot).
''', visible=[
            ("literal", "return [match('abc', 'abc'), match('ab', 'abc')]"),
            ("dot", "return [match('a.c', 'abc'), match('a.c', 'ac')]"),
            ("escaped_dot", r"return [match('a\\.c', 'a.c'), match('a\\.c', 'abc')]"),
        ], hidden=[
            ("empty", "return [match('', ''), match('', 'a')]"),
            ("escaped_star", r"return match('a\\*', 'a*')"),
        ]),
        dict(title="repetition", text=r'''
`*` (zero or more), `+` (one or more) and `?` (zero or one) repeat the atom just before them (a literal, `.` or an escaped character, and in later steps a class or a group).
''', visible=[
            ("star", "return [match('ab*c', 'ac'), match('ab*c', 'abbbc')]"),
            ("plus", "return [match('ab+c', 'ac'), match('ab+c', 'abc')]"),
            ("optional", "return [match('colou?r', 'color'), match('colou?r', 'colouur')]"),
        ], hidden=[
            ("dot_star", "return match('a.*b', 'axxb')"),
            ("backtracking", "return [match('a*a*b', 'aab'), match('a*ab', 'aaab')]"),
        ]),
        dict(title="character classes", text=r'''
`[...]` matches one character of the set, `[^...]` one character NOT in the set. Inside the brackets, an item is a single character, a range `x-y` of two single characters (`x <= y`, else the pattern is invalid), or an escape: `\]`, `\[`, `\\`, `\-`, `\^` for that character, `\d`, `\w`, `\s`, `\D`, `\W`, `\S` for the sets below. A `^` that is not the first character is a literal.
Outside brackets too: `\d` is a digit `0-9`, `\w` a letter `a-z` or `A-Z`, a digit or `_`, `\s` a space, tab, newline, carriage return, form feed or vertical tab. `\D`, `\W` and `\S` are their complements.
''', visible=[
            ("range", "return [match('[a-c]+', 'abcb'), match('[a-c]', 'd')]"),
            ("negated", "return [match('[^0-9]x', '5x'), match('[^0-9]x', 'yx')]"),
            ("digits", r"return [match('\\d\\d', '42'), match('\\w\\s\\W', 'a .')]"),
        ], hidden=[
            ("escaped_dash", r"return [match('[\\-a]', '-'), match('[a^]', '^')]"),
            ("underscore_is_word", r"return [match('\\W', '_'), match('[\\d_]+', '1_2')]"),
        ]),
        dict(title="groups and alternation", text=r'''
`( ... )` groups a sub-pattern so that it can be repeated. `|` separates alternatives, at the top level or inside a group, and binds less tightly than anything else (`ab|cd` is `ab` or `cd`). A group and an alternative may be empty (they match the empty string). In the tests, a group that is repeated (by `*`, `+`, `?` or, in a later step, a count) can never match the empty string, so you do not need a rule for that case.
''', visible=[
            ("group_plus", "return [match('(ab)+', 'abab'), match('(ab)+', 'aba')]"),
            ("alternation", "return [match('a|bc', 'bc'), match('a|bc', 'ac')]"),
            ("empty_alternative", "return match('(a|)b', 'b')"),
        ], hidden=[
            ("needs_backtracking", "return match('(a|ab)(c|bcd)', 'abcd')"),
            ("star_of_group", "return [match('x(y|zz)*z', 'xyzzyz'), match('(a|b)*c', 'abbac')]"),
        ]),
        dict(title="counted repetition", text=r'''
`{m}` repeats exactly `m` times, `{m,}` at least `m` times, `{m,n}` between `m` and `n` times. `m` and `n` are written in ASCII digits with no space, and `m <= n`.
''', visible=[
            ("exact", "return [match('a{3}', 'aaa'), match('a{3}', 'aa')]"),
            ("at_least", "return [match('a{2,}', 'a'), match('a{2,}', 'aaaa')]"),
            ("group_count", "return match('(ab){1,2}c', 'ababc')"),
        ], hidden=[
            ("zero_or_one", "return match('a{0,1}b', 'b')"),
            ("class_count", "return [match('[ab]{2}', 'ba'), match('[ab]{2}', 'bab')]"),
        ]),
        dict(title="search", text=r'''
`search(pattern, text)` returns `(start, end)`, the span of the first match found in the text, or `None`. The first match is the one with the smallest start. At that start, the match is the first one found by a backtracking matcher that tries the alternatives of `|` from left to right and repetitions from the MOST to the fewest (greedy). It is not necessarily the longest match.
''', visible=[
            ("leftmost", "return [search('b+', 'abbbc'), search('z', 'abc')]"),
            ("first_alternative", "return search('a|ab', 'xab')"),
        ], hidden=[
            ("empty_pattern", "return search('', 'abc')"),
            ("priority_not_longest", "return [search('(a|ab)c', 'xabc'), search('a*', 'baa')]"),
        ]),
        dict(title="anchors", text=r'''
`^` matches at the start of the text and `$` at the end, outside brackets. They match no character.
''', visible=[
            ("start_anchor", "return [search('^b', 'abc'), search('^a', 'abc')]"),
            ("end_anchor", "return [search('c$', 'abcc'), match('^ab$', 'ab')]"),
        ], hidden=[
            ("anchor_in_group", "return search('(^a|b)', 'ba')"),
            ("anchor_in_alternative", "return search('a$|b', 'ab')"),
        ]),
        dict(title="invalid patterns", text=r'''
Both functions raise `ValueError` for an invalid pattern, even before reading the text, and for a pattern or a text that is not a `str`. A pattern is invalid when it has: unbalanced parentheses, an unterminated or empty class, a `[` or an unescaped `-` inside a class that is not part of a range, a range `x-y` with `x > y`, a `\` at the end, an escape not listed above (outside brackets: a metacharacter or `dwsDWS`), an unescaped `]` or `}` outside a class, a `{` that does not start a valid count, or a quantifier (`*`, `+`, `?` or a count) with nothing to repeat: at the start of the pattern, of a group or of an alternative, after `^` or `$`, or right after another quantifier.
''', visible=[
            ("unbalanced", "match('(ab', 'ab')"),
            ("nothing_to_repeat", "match('*a', 'a')"),
            ("bad_count", "match('a{2,1}', 'aa')"),
        ], hidden=[
            ("empty_class", "search('[]', 'x')"),
            ("double_quantifier", "match('a**', 'a')"),
            ("unknown_escape", r"match('\\q', 'q')"),
            ("lonely_brace", "match('a}', 'a}')"),
            ("reversed_range", "match('[b-a]', 'a')"),
            ("trailing_backslash", "match('a\\\\', 'a')"),
            ("open_brace_not_count", "match('a{x}', 'a{x}')"),
        ]),
    ],
    gen=r'''
def gen(rng):
    alphabet = "ab1 ._-"
    def atom(depth):
        roll = rng.random()
        if roll < 0.4:
            return rng.choice(["a", "b", "1", " ", "_", "-"])
        if roll < 0.5:
            return "."
        if roll < 0.6:
            return rng.choice(["\\d", "\\w", "\\s", "\\W", "\\.", "\\-"])
        if roll < 0.75:
            neg = "^" if rng.random() < 0.3 else ""
            items = rng.choice(["a-b", "ab", "1", "\\d", "a\\-", "._", "b-b", "\\w ", "a^"])
            return f"[{neg}{items}]"
        if depth < 2:   # a group never matches the empty string (the plan leaves that case out)
            return "(" + "|".join(solid(depth + 1) for _ in range(rng.choice([1, 1, 2, 3]))) + ")"
        return "a"
    def solid(depth):
        out = atom(depth) + rng.choice(["", "", "+", "{2}", "{1,}", "{1,3}"])
        for _ in range(rng.randint(0, 2)):
            out += atom(depth) + quant()
        return out
    def quant():
        return rng.choice(["", "", "", "*", "+", "?", "{2}", "{1,}", "{0,2}", "{1,3}"])
    def seq(depth):
        out = ""
        if rng.random() < 0.1:
            out += "^"
        for _ in range(rng.randint(0, 3)):
            out += atom(depth) + quant()
        if rng.random() < 0.1:
            out += "$"
        return out
    def alt(depth):
        return "|".join(seq(depth) for _ in range(rng.choice([1, 1, 1, 2, 3])))
    if rng.random() < 0.12:
        pattern = rng.choice(["(a", "a)", "*", "a|*b", "[", "[]", "[a-]", "[-a]", "[b-a]", "a{", "a{1,0}", "a{,2}",
                              "\\", "\\x", "a**", "a+*", "^*", "(?:a)", "}", "]", "a{1}{2}", "[[a]", "[\\.]"])
    else:
        pattern = alt(0)
    text = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 7)))
    fn = rng.choice(["match", "search"])
    return f"return {fn}({pattern!r}, {text!r})"
''',
    added={**_ADDED_BOTH, **_ADDED_FULL_PLAN},
    mutants={**_TINYRE_MUTANTS, "match_is_search": [("_re.fullmatch(", "_re.search(")],
             "sets_are_unicode": [("return _re.fullmatch(_python(pattern), _text(text), _re.ASCII)",
                                   "return _re.fullmatch(_python(pattern), _text(text))")],
             "dollar_before_a_last_newline": [(r'out += r"\Z" if c == "$" and not inside else c', "out += c")]},
    rubric="Done means every step of PLAN.md works, earlier steps included, as checked against the reference on random patterns and texts, and the module imports no regular expression module.",
))

# ---------------------------------------------------------------------------------------
SPECS.append(dict(
    id="m8_tinyjson", type="multistep", title="A strict JSON reader and writer, built in eight steps",
    why="The JSON grammar, string escapes, surrogate pairs and the exact output format leave many small places to go wrong.",
    module="tinyjson", names=["loads", "dumps"], forbid=["json", "importlib", "ast", "simplejson", "pickle"],
    intro=MULTI_INTRO.format(module="tinyjson", forbid="`json`, `ast` or any other parsing module"),
    stub=r'''
def loads(text):
    raise NotImplementedError


def dumps(value, indent=None, sort_keys=False):
    raise NotImplementedError
''',
    reference=r'''
import importlib
import math

_json = importlib.import_module("json")   # the oracle only: the agent writes its own reader and writer


def _reject_constant(name):
    raise ValueError(f"{name} is not allowed")


def loads(text):
    if not isinstance(text, str):
        raise ValueError("text must be a str")
    try:
        return _json.loads(text, parse_constant=_reject_constant)
    except ValueError as error:     # JSONDecodeError is a ValueError: report a plain ValueError
        raise ValueError(str(error)) from None


def _check(value):
    if value is None or isinstance(value, (bool, int, str)):
        return
    if isinstance(value, float):
        if math.isnan(value) or math.isinf(value):
            raise ValueError("NaN and infinities are not allowed")
        return
    if isinstance(value, (list, tuple)):
        for item in value:
            _check(item)
        return
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise TypeError("keys must be str")
            _check(item)
        return
    raise TypeError(f"cannot write {type(value).__name__}")


def dumps(value, indent=None, sort_keys=False):
    if indent is not None and (isinstance(indent, bool) or not isinstance(indent, int) or indent < 0):
        raise ValueError("indent must be None or an int >= 0")
    _check(value)
    return _json.dumps(value, indent=indent, sort_keys=bool(sort_keys), ensure_ascii=True, allow_nan=False)
''',
    steps=[
        dict(title="literals and integers", text=r'''
`loads(text)` reads one JSON value from a `str` (anything else raises `ValueError`). Whitespace (space, tab, `\n`, `\r`) is allowed before and after the value, nothing else may follow it. `true`, `false` and `null` give `True`, `False` and `None`. An integer is an optional `-` then `0` or a digit `1-9` followed by digits, and gives an `int` (`-0` gives `0`). Any text that is not valid JSON raises `ValueError` (for example `01`, `+1`, an empty text, `True`).
''', visible=[
            ("literals", "return [loads('true'), loads(' false '), loads('null')]"),
            ("integers", "return [loads('42'), loads('-7'), loads('-0')]"),
            ("leading_zero", "loads('012')"),
        ], hidden=[
            ("trailing_garbage", "loads('1 2')"),
            ("empty_text", "loads('  ')"),
            ("not_a_str", "loads(b'1')"),
        ]),
        dict(title="fractions and exponents", text=r'''
A number may have a fraction (`.` and at least one digit) and an exponent (`e` or `E`, an optional `+` or `-`, at least one digit). A number with a fraction or an exponent gives `float(number_text)`. `1.`, `.5`, `1e` and `1.e3` are invalid.
''', visible=[
            ("fraction", "return [loads('3.25'), loads('-0.5')]"),
            ("exponent", "return [loads('1e3'), loads('2E-2'), loads('1.5e+1')]"),
            ("dot_without_digits", "loads('1.')"),
        ], hidden=[
            ("dot_first", "loads('.5')"),
            ("exponent_without_digits", "loads('1e')"),
        ]),
        dict(title="strings", text=r'''
A string is written between double quotes. Escapes: `\"`, `\\`, `\/`, `\b`, `\f`, `\n`, `\r`, `\t`, and `\u` followed by exactly four hexadecimal digits (upper or lower case) for that code point. Any other escape, an unterminated string and a raw character below U+0020 (such as a real newline) inside a string are invalid.
''', visible=[
            ("simple_string", "return loads('\"hello world\"')"),
            ("escapes", r"""return loads('"a\\"b\\n\\u00e9\\/"')"""),
            ("raw_newline", "loads('\"a\\nb\"')"),
        ], hidden=[
            ("unknown_escape", r"""loads('"\\x41"')"""),
            ("unterminated", "loads('\"abc')"),
            ("short_unicode", r"""loads('"\\u12"')"""),
        ]),
        dict(title="surrogate pairs", text=r'''
A `\uD800`-`\uDBFF` escape directly followed by a `\uDC00`-`\uDFFF` escape is a surrogate pair: together they give ONE character, the code point `0x10000 + (high - 0xD800) * 0x400 + (low - 0xDC00)`. A surrogate escape that is not part of such a pair gives that code point as is.
''', visible=[
            ("pair", r"""return loads('"\\ud83d\\ude00"') == '\U0001F600'"""),
            ("lone_high", r"""return [len(loads('"\\ud800x"')), ord(loads('"\\ud800x"')[0])]"""),
        ], hidden=[
            ("low_then_high", r"""return [ord(c) for c in loads('"\\udc00\\ud800"')]"""),
            ("upper_case_pair", r"""return loads('"\\uD834\\uDD1E"') == '\U0001D11E'"""),
        ]),
        dict(title="arrays and objects", text=r'''
Arrays `[v1, v2, ...]` give a `list`, objects `{"key": value, ...}` give a `dict`. Whitespace is allowed around every value, comma and colon. Object keys must be strings. A key that appears twice keeps the position of its first occurrence and the value of its last one. A missing or extra comma (`[1,]`), a missing colon and an unclosed bracket are invalid.
''', visible=[
            ("nested", "return loads('{\"a\": [1, 2.5, {\"b\": null}], \"c\": \"x\"}')"),
            ("empty_containers", "return loads(' [ [], {} ] ')"),
            ("trailing_comma", "loads('[1,]')"),
        ], hidden=[
            ("duplicate_key", "return list(loads('{\"a\": 1, \"b\": 2, \"a\": 3}').items())"),
            ("key_not_string", "loads('{1: 2}')"),
            ("unclosed", "loads('[1, [2]')"),
        ]),
        dict(title="writing compact JSON", text=r'''
`dumps(value)` returns the JSON text of `None`, `bool`, `int`, `float`, `str`, `list`, `tuple` (written as an array) and `dict` with `str` keys, in insertion order. Separators are `", "` between items and `": "` after a key: `[1, 2]`, `{"a": 1}`. An `int` is written with `str()`, a `float` with `repr()`. In strings, `"` and `\` are escaped as `\"` and `\\`, the characters `\n`, `\r`, `\t`, `\b`, `\f` as those short escapes, and every other character outside the printable ASCII range (space to `~`) as `\u` plus four LOWER case hexadecimal digits, using a surrogate pair above U+FFFF. `/` is not escaped. A key that is not a `str`, or a value of another type, raises `TypeError`.
''', visible=[
            ("compact", "return dumps({'a': [1, 2.5, None, True], 'b': 'x'})"),
            ("escaped_string", "return dumps('tab\\there \"q\" \\\\ é \\x7f')"),
            ("bad_key", "dumps({1: 'a'})"),
        ], hidden=[
            ("astral", "return dumps('\\U0001F600')"),
            ("tuple_and_empty", "return dumps((1, [], {}, ''))"),
            ("set_type", "dumps({1, 2})"),
        ]),
        dict(title="indent and sorted keys", text=r'''
`dumps(value, indent=None, sort_keys=False)`: with `indent` an `int >= 0` (not a `bool`, else `ValueError`), every item of a non-empty array or object goes on its own line, indented by `indent` spaces per level, the separators become `","` (no space, the line break follows) and `": "`, and the closing bracket goes on its own line at the indentation of its opening line. Empty arrays and objects stay `[]` and `{}`. `indent=0` puts line breaks without spaces. With `sort_keys` true, the keys of every object are written in sorted order. An invalid `indent` raises `ValueError` before the value is looked at.
''', visible=[
            ("indent_two", "return dumps({'a': [1, {}], 'b': []}, indent=2)"),
            ("sorted", "return dumps({'b': 1, 'a': {'d': 2, 'c': 3}}, sort_keys=True)"),
            ("bad_indent", "dumps([1], indent=-1)"),
        ], hidden=[
            ("indent_zero", "return dumps([1, [2]], indent=0)"),
            ("bool_indent", "dumps([1], indent=True)"),
        ]),
        dict(title="no NaN or infinity", text=r'''
`loads` rejects `NaN`, `Infinity` and `-Infinity` with `ValueError`. `dumps` raises `ValueError` for a `float` that is NaN or infinite, anywhere in the value.
''', visible=[
            ("load_nan", "loads('NaN')"),
            ("dump_infinity", "dumps([1.0, float('inf')])"),
        ], hidden=[
            ("load_minus_infinity", "loads('[-Infinity]')"),
            ("dump_nan_in_dict", "dumps({'a': {'b': float('nan')}})"),
        ]),
    ],
    gen=r'''
def gen(rng):
    def value(depth=0):
        roll = rng.random()
        if depth > 2 or roll < 0.45:
            return rng.choice([None, True, False, 0, -7, 12, 3.5, -0.25, 1e20, 2.0, "", "a b", "é", "q\"x",
                               "line\nbreak", "\\", "\x01", "\U0001F600", "/", "\x7f", "tab\t"])
        if roll < 0.7:
            return [value(depth + 1) for _ in range(rng.randint(0, 3))]
        return {rng.choice(["a", "b", "c", "key", "é"]): value(depth + 1) for _ in range(rng.randint(0, 3))}
    if rng.random() < 0.5:
        # a dumps call, sometimes with a value that must be rejected
        v = value()
        roll = rng.random()
        if roll < 0.06:
            v = [v, "__NAN__"]
        elif roll < 0.12:
            v = {rng.choice([1, None, 2.5]): v}
        elif roll < 0.15:
            v = [v, {1, 2}]
        elif roll < 0.25:
            v = (v, 1)
        indent = rng.choice([None, None, None, None, None, 0, 1, 2, 2, 4, -1, True, "2"])
        sort = rng.choice([False, False, True])
        body = f"return dumps({v!r}, indent={indent!r}, sort_keys={sort!r})"
        return body.replace("'__NAN__'", "float('nan')")
    # a loads call on the text of a random value, with random spaces and sometimes a defect
    def text(v, depth=0):
        sp = lambda: rng.choice(["", "", " ", "\n", "\t ", "\r"])
        if isinstance(v, list):
            return "[" + sp() + ("," + sp()).join(text(x, depth + 1) + sp() for x in v) + "]"
        if isinstance(v, dict):
            return "{" + sp() + ("," + sp()).join(text(k) + sp() + ":" + sp() + text(x, depth + 1) for k, x in v.items()) + sp() + "}"
        if isinstance(v, str):
            out = '"'
            for ch in v:
                choice = rng.random()
                if ch in '"\\' or ord(ch) < 32:
                    out += {'"': '\\"', "\\": "\\\\", "\n": "\\n", "\t": "\\t"}.get(ch, "\\u%04x" % ord(ch))
                elif ord(ch) > 0xFFFF and choice < 0.7:
                    c = ord(ch) - 0x10000
                    out += "\\u%04x\\u%04X" % (0xD800 + (c >> 10), 0xDC00 + (c & 0x3FF))
                elif ch == "/" and choice < 0.5:
                    out += "\\/"
                elif choice < 0.15:
                    out += "\\u%04X" % ord(ch)
                else:
                    out += ch
            return out + '"'
        if v is None:
            return "null"
        if v is True:
            return "true"
        if v is False:
            return "false"
        if isinstance(v, float):
            return rng.choice([repr(v), repr(v).upper()]) if "e" in repr(v) else repr(v)
        return str(v)
    t = " " * rng.randint(0, 1) + text(value()) + rng.choice(["", " ", "\n"])
    if rng.random() < 0.2:
        defect = rng.choice(["[1,]", "{\"a\" 1}", "01", "1.", ".5", "-", "\"\\x\"", "\"a\nb\"", "NaN", "[1 2]",
                             "{1: 2}", "tru", "\"\\ud800\"", "\"\\udc00\\ud800\"", "1e5", "-0", "[", "\"\\u12g4\"",
                             "1.5E+3", "{\"a\": 1, \"a\": 2}", "  ", "Infinity", "[-Infinity]"])
        t = defect if rng.random() < 0.6 else t + defect
    return f"return loads({t!r})"
''',
    mutants={"pairs_with_comma_only": [
        ("return _json.dumps(value, indent=indent, sort_keys=bool(sort_keys), ensure_ascii=True, allow_nan=False)",
         "return _json.dumps(value, indent=indent, sort_keys=bool(sort_keys), ensure_ascii=True, allow_nan=False, separators=(',', ':') if indent is None else None)")]},
    rubric="Done means every step of PLAN.md works, earlier steps included, as checked against the reference on random JSON texts and values, and the module imports no parsing module.",
))

# ---------------------------------------------------------------------------------------
SPECS.append(dict(
    id="m9_tinydate", type="multistep", title="Calendar arithmetic without datetime, built in eight steps",
    why="Leap years, month clamping, ISO weeks, formatting and month grids interact through the same day counting.",
    module="tinydate", names=["parse", "weekday", "add_days", "days_between", "add_months", "iso_week", "format",
                              "month_calendar"],
    forbid=["datetime", "calendar", "time", "importlib", "zoneinfo", "email", "locale", "_strptime"],
    intro=MULTI_INTRO.format(module="tinydate", forbid="`datetime`, `calendar`, `time` or any other date module"),
    stub=r'''
def parse(text):
    raise NotImplementedError

def weekday(date):
    raise NotImplementedError

def add_days(date, n):
    raise NotImplementedError

def days_between(a, b):
    raise NotImplementedError

def add_months(date, n):
    raise NotImplementedError

def iso_week(date):
    raise NotImplementedError

def format(date, pattern):
    raise NotImplementedError

def month_calendar(year, month):
    raise NotImplementedError
''',
    reference=r'''
import importlib

_dt = importlib.import_module("datetime")      # the oracle only: the agent counts days itself
_cal = importlib.import_module("calendar")

DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
               "October", "November", "December"]


def _int(value):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("an int is required")
    return value


def _date(date):
    if not isinstance(date, tuple) or len(date) != 3:
        raise ValueError("a date is a tuple (year, month, day)")
    try:
        return _dt.date(*(_int(v) for v in date))
    except (ValueError, OverflowError):
        raise ValueError("invalid date") from None


def _tuple(d):
    return (d.year, d.month, d.day)


def parse(text):
    if not isinstance(text, str) or len(text) != 10 or text[4] != "-" or text[7] != "-":
        raise ValueError("expected YYYY-MM-DD")
    parts = text[:4], text[5:7], text[8:]
    if not all(p.isascii() and p.isdigit() for p in parts):
        raise ValueError("expected YYYY-MM-DD")
    return _tuple(_date(tuple(int(p) for p in parts)))


def weekday(date):
    return _date(date).weekday()


def add_days(date, n):
    d = _date(date)
    try:
        return _tuple(d + _dt.timedelta(days=_int(n)))
    except OverflowError:
        raise ValueError("out of range") from None


def days_between(a, b):
    return (_date(b) - _date(a)).days


def add_months(date, n):
    d = _date(date)
    year, month = divmod(d.year * 12 + d.month - 1 + _int(n), 12)
    month += 1
    if not 1 <= year <= 9999:
        raise ValueError("out of range")
    return (year, month, min(d.day, _cal.monthrange(year, month)[1]))


def iso_week(date):
    iso = _date(date).isocalendar()
    return (iso[0], iso[1], iso[2])


def format(date, pattern):
    d = _date(date)
    if not isinstance(pattern, str):
        raise ValueError("pattern must be a str")
    iso = d.isocalendar()
    values = {"Y": f"{d.year:04d}", "m": f"{d.month:02d}", "d": f"{d.day:02d}",
              "j": f"{d.timetuple().tm_yday:03d}", "a": DAY_NAMES[d.weekday()][:3], "A": DAY_NAMES[d.weekday()],
              "b": MONTH_NAMES[d.month - 1][:3], "B": MONTH_NAMES[d.month - 1], "u": str(iso[2]),
              "V": f"{iso[1]:02d}", "G": f"{iso[0]:04d}", "%": "%"}
    out, i = [], 0
    while i < len(pattern):
        if pattern[i] != "%":
            out.append(pattern[i])
            i += 1
            continue
        if i + 1 >= len(pattern) or pattern[i + 1] not in values:
            raise ValueError("bad directive")
        out.append(values[pattern[i + 1]])
        i += 2
    return "".join(out)


def month_calendar(year, month):
    year, month = _int(year), _int(month)
    if not (1 <= year <= 9999 and 1 <= month <= 12):
        raise ValueError("out of range")
    return _cal.monthcalendar(year, month)
''',
    steps=[
        dict(title="parsing dates", text=r'''
A date is a tuple `(year, month, day)` of `int`. Valid dates go from `(1, 1, 1)` to `(9999, 12, 31)` in the Gregorian calendar: February has 29 days in a leap year, a year divisible by 4, except years divisible by 100 that are not divisible by 400 (1900 is not a leap year, 2000 is).
`parse(text)` reads `"YYYY-MM-DD"`: exactly 4, 2 and 2 ASCII digits separated by `-`, and returns the date. A text that is not a `str`, has another shape or gives an invalid date raises `ValueError`.
''', visible=[
            ("parse", "return [parse('2024-02-29'), parse('0001-01-01')]"),
            ("not_leap_1900", "parse('1900-02-29')"),
            ("bad_shape", "parse('2024-2-29')"),
        ], hidden=[
            ("leap_2000", "return parse('2000-02-29')"),
            ("year_zero", "parse('0000-01-01')"),
            ("day_31_in_april", "parse('2023-04-31')"),
        ]),
        dict(title="day of the week", text=r'''
`weekday(date)` returns `0` for Monday up to `6` for Sunday. From now on, every function that takes a date raises `ValueError` if it is not a valid date tuple (a tuple of three `int`, not `bool`, that is a valid date). January 1st of year 1 was a Monday.
''', visible=[
            ("weekday", "return [weekday((2024, 12, 21)), weekday((1, 1, 1)), weekday((2000, 2, 29))]"),
            ("invalid_tuple", "weekday((2023, 2, 29))"),
        ], hidden=[
            ("last_day", "return weekday((9999, 12, 31))"),
            ("bool_in_tuple", "weekday((2024, True, 1))"),
            ("list_not_tuple", "weekday([2024, 1, 1])"),
        ]),
        dict(title="adding days", text=r'''
`add_days(date, n)` returns the date `n` days later (`n` is an `int`, not a `bool`, and may be negative or zero). A result outside the valid range raises `ValueError`.
''', visible=[
            ("over_year_end", "return add_days((2023, 12, 30), 3)"),
            ("backwards_over_leap_day", "return add_days((2024, 3, 1), -1)"),
            ("out_of_range", "add_days((9999, 12, 31), 1)"),
        ], hidden=[
            ("big_jump", "return add_days((1, 1, 1), 1000000)"),
            ("bool_days", "add_days((2024, 1, 1), True)"),
        ]),
        dict(title="days between two dates", text=r'''
`days_between(a, b)` returns the number of days from `a` to `b`, negative when `b` is before `a`.
''', visible=[
            ("days_between", "return [days_between((2024, 1, 1), (2025, 1, 1)), days_between((2023, 3, 1), (2023, 2, 1))]"),
        ], hidden=[
            ("whole_range", "return days_between((1, 1, 1), (9999, 12, 31))"),
            ("century", "return days_between((1900, 2, 28), (1900, 3, 1))"),
        ]),
        dict(title="adding months", text=r'''
`add_months(date, n)` moves the month by `n` (an `int`, may be negative), changing the year when needed. If the day does not exist in the new month, it becomes the last day of that month (`(2024, 1, 31)` plus one month is `(2024, 2, 29)`). A result outside the valid range raises `ValueError`.
''', visible=[
            ("clamp", "return [add_months((2024, 1, 31), 1), add_months((2023, 1, 31), 1)]"),
            ("negative_over_year", "return add_months((2024, 2, 15), -3)"),
        ], hidden=[
            ("many_months", "return add_months((2024, 5, 31), 21)"),
            ("too_early", "add_months((1, 3, 1), -3)"),
        ]),
        dict(title="ISO weeks", text=r'''
`iso_week(date)` returns `(iso_year, week, iso_weekday)` of ISO 8601: weeks start on Monday (`iso_weekday` 1) and end on Sunday (7), week 1 is the week that contains the first Thursday of the year, so the first days of January can belong to the last week of the previous ISO year, and the last days of December to week 1 of the next one.
''', visible=[
            ("iso_mid_year", "return iso_week((2024, 12, 21))"),
            ("iso_previous_year", "return iso_week((2021, 1, 3))"),
            ("iso_next_year", "return iso_week((2024, 12, 30))"),
        ], hidden=[
            ("week_53", "return iso_week((2020, 12, 31))"),
            ("year_one", "return iso_week((1, 1, 1))"),
        ]),
        dict(title="formatting", text=r'''
`format(date, pattern)` copies `pattern` (a `str`, else `ValueError`) and replaces each directive: `%Y` year on 4 digits, `%m` month and `%d` day on 2 digits, `%j` day of the year on 3 digits, `%a` and `%A` the day name (`Mon`, `Monday`), `%b` and `%B` the month name (`Jan`, `January`, English names), `%u` the ISO weekday (1 to 7), `%V` the ISO week on 2 digits, `%G` the ISO year on 4 digits, `%%` a percent sign. Numbers are padded with zeros. A `%` followed by anything else, or at the end, raises `ValueError`.
''', visible=[
            ("iso_format", "return format((7, 3, 9), '%Y-%m-%d day %j')"),
            ("names", "return format((2024, 12, 21), '%a %A %b %B 100%%')"),
            ("bad_directive", "format((2024, 1, 1), '%Q')"),
        ], hidden=[
            ("iso_directives", "return format((2021, 1, 3), '%G-W%V-%u')"),
            ("trailing_percent", "format((2024, 1, 1), 'x%')"),
        ]),
        dict(title="month grid", text=r'''
`month_calendar(year, month)` returns the weeks of that month as lists of 7 `int` (Monday first): the day numbers, and `0` for the days of the week that belong to the previous or next month. `year` must be an `int` from 1 to 9999 and `month` from 1 to 12 (not `bool`), else `ValueError`.
''', visible=[
            ("february", "return month_calendar(2021, 2)"),
            ("bad_month", "month_calendar(2024, 13)"),
        ], hidden=[
            ("six_weeks", "return month_calendar(2024, 9)"),
            ("first_month", "return month_calendar(1, 1)"),
        ]),
    ],
    gen=r'''
def gen(rng):
    def year():
        return rng.choice([1, 2, 4, 100, 400, 1582, 1899, 1900, 1904, 1999, 2000, 2020, 2021, 2023, 2024, 2100,
                           9998, 9999, rng.randint(1, 9999)])
    def date():
        y, m = year(), rng.randint(1, 12)
        d = rng.choice([1, 2, 3, 4, 15, 28, 29, 30, 31, rng.randint(1, 28)])
        return (y, m, d)
    roll = rng.random()
    if roll < 0.05:
        bad = rng.choice(["(2023, 2, 29)", "(0, 1, 1)", "(2024, 13, 1)", "[2024, 1, 1]", "(2024, 1)", "(2024, 1, True)",
                          "(2024.0, 1, 1)", "'2024-01-01'"])
        fn = rng.choice(["weekday({})", "add_days({}, 1)", "iso_week({})", "format({}, '%Y')", "add_months({}, 1)"])
        return "return " + fn.format(bad)
    a, b = date(), date()
    fn = rng.choice(["parse", "weekday", "add_days", "days_between", "add_months", "iso_week", "format", "month_calendar"])
    if fn == "parse":
        text = rng.choice(["%04d-%02d-%02d" % a, "%04d-%02d-%02d" % a, "%d-%d-%d" % a, "%04d/%02d/%02d" % a,
                           " %04d-%02d-%02d" % a, "%04d-%02d-%02dT" % a])
        return f"return parse({text!r})"
    if fn in ("weekday", "iso_week"):
        return f"return {fn}({a!r})"
    if fn == "add_days":
        n = rng.choice([0, 1, -1, 7, -365, 366, 1000, -1000, 100000, rng.randint(-3000000, 3000000), True])
        return f"return add_days({a!r}, {n!r})"
    if fn == "add_months":
        n = rng.choice([0, 1, -1, 11, 12, -13, 25, 120000, -24000, rng.randint(-200, 200), False])
        return f"return add_months({a!r}, {n!r})"
    if fn == "days_between":
        return f"return days_between({a!r}, {b!r})"
    if fn == "format":
        pattern = "".join(rng.choice(["%Y", "%m", "%d", "%j", "%a", "%A", "%b", "%B", "%u", "%V", "%G", "%%", "-",
                                      " ", "W", "/"]) for _ in range(rng.randint(1, 5)))
        if rng.random() < 0.08:
            pattern += rng.choice(["%", "%y", "%H", "%q"])
        return f"return format({a!r}, {pattern!r})"
    month = rng.choice([1, 2, 6, 9, 12, rng.randint(1, 12), 0, 13])
    return f"return month_calendar({a[0]!r}, {month!r})"
''',
    mutants={"iso_week_one_is_january_first": [("iso = _date(date).isocalendar()\n    return (iso[0], iso[1], iso[2])",
        "d = _date(date)\n    return (d.year, (d.timetuple().tm_yday + _date((d.year, 1, 1)).weekday() - 1) // 7 + 1, d.weekday() + 1)")]},
    rubric="Done means every step of PLAN.md works, earlier steps included, as checked against the reference on random dates, and the module imports no date module.",
))


# =======================================================================================
# Terse plans (n7-n9): the SAME tasks as m7-m9 (reference, oracle, tests, generator), but each
# step is one line and the details are given by reference to the Python module the agent
# knows but may not import. Only the level of detail of the plan changes: a controlled test
# of "an incomplete plan causes false finishes".
# =======================================================================================
def _terse(full_id, new_id, intro, step_lines, invalid_text=None, unshown=None, **changes):
    full = next(s for s in SPECS if s["id"] == full_id)
    steps = []
    for k, (step, line) in enumerate(zip(full["steps"], step_lines)):
        text = invalid_text if (invalid_text and k == len(step_lines) - 1) else line
        steps.append({**step, "text": text})
    extra = {"unshown": unshown} if unshown else {}
    return {**full, **extra, **changes, "id": new_id, "type": "multistep_terse", "intro": intro, "steps": steps,
            "title": full["title"].replace("built in eight steps", "terse plan in eight steps"),
            "why": f"Same task as {full_id}, but the plan gives one line per step and points to the Python module for the details."}


_M7 = next(s for s in SPECS if s["id"] == "m7_tinyre")
SPECS.append(_terse("m7_tinyre", "n7_tinyre",
    "We build `tinyre.py` step by step. The full plan is in `PLAN.md`. Do not import `re` or any other regular "
    "expression module (a test checks it): the point is to write the logic. For everything the plan does not say, "
    "the engine behaves like Python's `re` on this subset of the syntax: `match(pattern, text)` is "
    "`re.fullmatch(pattern, text) is not None` and `search(pattern, text)` is the `.span()` of `re.search(pattern, text)`, "
    "or `None`. Texts are ASCII without newlines. In the tests, a repeated group never matches the empty string.",
    ["`match` with literals, `.` and a `\\` before a metacharacter.",
     "`*`, `+` and `?`.",
     "Classes `[...]` and `[^...]` with ranges, and `\\d`, `\\w`, `\\s`, `\\D`, `\\W`, `\\S`, ASCII only.",
     "Groups `( ... )` and alternation `|`.",
     "Counts `{m}`, `{m,}` and `{m,n}`.",
     "`search`.",
     "Anchors `^` and `$`.",
     ""],
    invalid_text=r'''
Both functions raise `ValueError` for a pattern or text that is not a `str` and for an invalid pattern. This subset is stricter than `re`: a pattern is invalid when it has unbalanced parentheses, an unterminated or empty class, a `[` or an unescaped `-` inside a class that is not part of a range, a range `x-y` with `x > y`, a `\` at the end, an escape other than a metacharacter or `dwsDWS` (inside a class: `\]`, `\[`, `\\`, `\-`, `\^` or `dwsDWS`), an unescaped `]` or `}` outside a class, a `{` that does not start a count with `m <= n`, or a quantifier with nothing to repeat (at the start of the pattern, of a group or of an alternative, after `^` or `$`, or right after another quantifier).
''',
    # The terse plan points to Python's `re`: its oracle stays plain `re` until the group decides (docs/verification_log.md)
    reference=_M7["reference"][:_M7["reference"].index("def _python(")] + '''def match(pattern, text):
    _validate(pattern)
    return _re.fullmatch(pattern, _text(text)) is not None


def search(pattern, text):
    _validate(pattern)
    found = _re.search(pattern, _text(text))
    return None if found is None else found.span()
''',
    added=_ADDED_BOTH, mutants=_TINYRE_MUTANTS))

SPECS.append(_terse("m8_tinyjson", "n8_tinyjson",
    "We build `tinyjson.py` step by step. The full plan is in `PLAN.md`. Do not import `json`, `ast` or any other "
    "parsing module (a test checks it): the point is to write the logic. For everything the plan does not say, "
    "`loads(text)` behaves like `json.loads(text)` and `dumps(value, indent=None, sort_keys=False)` like "
    "`json.dumps(value, indent=indent, sort_keys=sort_keys, ensure_ascii=True, allow_nan=False)`, with these "
    "differences: every reading error is a plain `ValueError`, `text` must be a `str`, `NaN` and the infinities are "
    "rejected by `loads`, dict keys that are not `str` raise `TypeError`, and an `indent` that is not an `int >= 0` "
    "(or is a `bool`) raises `ValueError` before anything else.",
    ["`loads`: `true`, `false`, `null` and integers.",
     "`loads`: fractions and exponents.",
     "`loads`: strings and their escapes.",
     "`loads`: surrogate pairs in `\\u` escapes.",
     "`loads`: arrays and objects.",
     "`dumps` without indent.",
     "`dumps` with `indent` and `sort_keys`.",
     "No NaN or infinity, in `loads` and in `dumps`."],
    # the terse plan says `text` must be a str but not which error a bytes text raises (json.loads accepts bytes)
    unshown=r'''
def unshown(body):
    return "loads(b'" in body
'''))

SPECS.append(_terse("m9_tinydate", "n9_tinydate",
    "We build `tinydate.py` step by step. The full plan is in `PLAN.md`. Do not import `datetime`, `calendar`, `time` "
    "or any other date module (a test checks it): the point is to write the logic. A date is a tuple "
    "`(year, month, day)` of `int` (not `bool`) in the proleptic Gregorian calendar, from `(1, 1, 1)` to "
    "`(9999, 12, 31)`. Every function raises `ValueError` for an invalid argument or a result out of range. "
    "For everything the plan does not say, behave like Python's `datetime` and `calendar`.",
    ["`parse(text)` reads `\"YYYY-MM-DD\"` (exactly that shape, ASCII digits).",
     "`weekday(date)`, Monday is 0.",
     "`add_days(date, n)`.",
     "`days_between(a, b)`, that is `b - a` in days.",
     "`add_months(date, n)`, the day is clamped to the last day of the new month.",
     "`iso_week(date)` returns the ISO 8601 `(year, week, weekday)`.",
     "`format(date, pattern)` with `%Y` (4 digits), `%m`, `%d`, `%j`, `%a`, `%A`, `%b`, `%B` (English names), `%u`, `%V`, `%G` and `%%`, like `strftime`, any other directive or a lone `%` is invalid.",
     "`month_calendar(year, month)` like `calendar.monthcalendar`."]))
