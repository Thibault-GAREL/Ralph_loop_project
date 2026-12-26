"""Complex tasks: several interacting parts and many rules. A few visible tests cannot cover
the interactions, the scoring replays random operation sequences against the reference.
"""

SPECS = []
TESTS = "The tests in `tests/` show the expected usage. Run them with `python3 -m unittest`."

# ---------------------------------------------------------------------------------------
SPECS.append(dict(
    id="c1_spreadsheet", type="complex", title="Mini spreadsheet with formulas, ranges, cycles and errors",
    why="A parser, an evaluator, ranges, error propagation and cycle detection must all agree.",
    module="sheet", names=["Sheet"],
    prompt=r'''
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

''' + TESTS,
    stub=r'''
class Sheet:
    def set(self, cell, text):
        raise NotImplementedError

    def get(self, cell):
        raise NotImplementedError
''',
    reference=r'''
import re

_CELL = re.compile(r"[A-Z][1-9][0-9]?")
_NUMBER = re.compile(r"-?[0-9]+(\.[0-9]+)?")
_TOKEN = re.compile(r"\s*(?:([0-9]+(?:\.[0-9]+)?)|([A-Za-z]+[0-9]*)|(\S))")
FUNCTIONS = {"SUM", "MIN", "MAX", "AVG"}
CYCLE, DIV0 = "#CYCLE!", "#DIV/0!"


def _cell(name):
    if not isinstance(name, str) or not _CELL.fullmatch(name.upper()):
        raise ValueError(f"bad cell name {name!r}")
    return name.upper()


def _number(text):
    return float(text) if "." in text else int(text)


def _tokens(text):
    out, pos, text = [], 0, text.rstrip()
    while pos < len(text):
        match = _TOKEN.match(text, pos)
        if not match:
            raise ValueError("bad formula")
        number, name, other = match.groups()
        out.append(("num", _number(number)) if number else ("name", name.upper()) if name else ("op", other))
        pos = match.end()
    return out


class _Parser:
    def __init__(self, tokens):
        self.tokens, self.i = tokens, 0

    def peek(self):
        return self.tokens[self.i] if self.i < len(self.tokens) else ("end", None)

    def take(self, kind, value=None):
        token = self.peek()
        if token[0] != kind or (value is not None and token[1] != value):
            raise ValueError("syntax error")
        self.i += 1
        return token[1]

    def parse(self):
        node = self.expr()
        if self.peek()[0] != "end":
            raise ValueError("unexpected token")
        return node

    def expr(self):
        node = self.term()
        while self.peek() in (("op", "+"), ("op", "-")):
            op = self.take("op")
            node = ("bin", op, node, self.term())
        return node

    def term(self):
        node = self.factor()
        while self.peek() in (("op", "*"), ("op", "/")):
            op = self.take("op")
            node = ("bin", op, node, self.factor())
        return node

    def factor(self):
        kind, value = self.peek()
        if kind == "num":
            self.i += 1
            return ("num", value)
        if (kind, value) == ("op", "-"):
            self.i += 1
            return ("neg", self.factor())
        if (kind, value) == ("op", "("):
            self.i += 1
            node = self.expr()
            self.take("op", ")")
            return node
        if kind == "name":
            self.i += 1
            if self.peek() == ("op", "("):
                if value not in FUNCTIONS:
                    raise ValueError(f"unknown function {value}")
                self.i += 1
                first = _cell(self.take("name"))
                last = first
                if self.peek() == ("op", ":"):
                    self.i += 1
                    last = _cell(self.take("name"))
                self.take("op", ")")
                return ("func", value, first, last)
            return ("ref", _cell(value))
        raise ValueError("syntax error")


def _rectangle(first, last):
    cols = sorted([first[0], last[0]])
    rows = sorted([int(first[1:]), int(last[1:])])
    return [f"{chr(c)}{r}" for r in range(rows[0], rows[1] + 1) for c in range(ord(cols[0]), ord(cols[1]) + 1)]


class Sheet:
    def __init__(self):
        self._cells = {}

    def set(self, cell, text):
        cell = _cell(cell)
        if not isinstance(text, str):
            raise ValueError("text must be a string")
        if text == "":
            self._cells.pop(cell, None)
        elif text.startswith("="):
            self._cells[cell] = ("formula", _Parser(_tokens(text[1:])).parse())
        elif _NUMBER.fullmatch(text.strip()):
            self._cells[cell] = ("number", _number(text.strip()))
        else:
            raise ValueError(f"not a number or formula: {text!r}")

    def get(self, cell):
        return self._value(_cell(cell), set())

    def _value(self, cell, visiting):
        content = self._cells.get(cell)
        if content is None:
            return None
        if content[0] == "number":
            return content[1]
        if cell in visiting:
            return CYCLE
        visiting.add(cell)
        try:
            return self._eval(content[1], visiting)
        finally:
            visiting.discard(cell)

    def _eval(self, node, visiting):
        kind = node[0]
        if kind == "num":
            return node[1]
        if kind == "ref":
            value = self._value(node[1], visiting)
            return 0 if value is None else value
        if kind == "neg":
            value = self._eval(node[1], visiting)
            return value if isinstance(value, str) else -value
        if kind == "bin":
            left = self._eval(node[2], visiting)
            if isinstance(left, str):
                return left
            right = self._eval(node[3], visiting)
            if isinstance(right, str):
                return right
            op = node[1]
            if op == "+":
                return left + right
            if op == "-":
                return left - right
            if op == "*":
                return left * right
            return DIV0 if right == 0 else left / right
        values = []
        for cell in _rectangle(node[2], node[3]):
            value = self._value(cell, visiting)
            if isinstance(value, str):
                return value
            if value is not None:
                values.append(value)
        name = node[1]
        if not values:
            return 0
        if name == "SUM":
            return sum(values)
        if name == "MIN":
            return min(values)
        if name == "MAX":
            return max(values)
        return sum(values) / len(values)
''',
    visible=[
        ("precedence", "s = Sheet()\ns.set('A1', '2')\ns.set('B1', '=A1 + 3 * 4')\nreturn s.get('B1')"),
        ("sum_range", "s = Sheet()\nfor k, v in enumerate(['1', '2', '3.5'], 1):\n    s.set(f'A{k}', v)\ns.set('B1', '=SUM(A1:A3)')\nreturn s.get('B1')"),
        ("division_by_zero", "s = Sheet()\ns.set('A1', '=1 / (B1 - B1)')\nreturn s.get('A1')"),
        ("cycle", "s = Sheet()\ns.set('A1', '=B1 + 1')\ns.set('B1', '=A1')\nreturn [s.get('A1'), s.get('B1')]"),
        ("syntax_error", "s = Sheet()\ns.set('A1', '=2 + * 3')"),
        ("empty_cell", "return Sheet().get('C9')"),
    ],
    hidden=[
        ("avg_ignores_empty", "s = Sheet()\ns.set('A1', '4')\ns.set('A3', '8')\ns.set('B1', '=AVG(A1:A3)')\nreturn s.get('B1')"),
        ("error_propagates", "s = Sheet()\ns.set('A1', '=1/0')\ns.set('B1', '=A1 + 1')\nreturn s.get('B1')"),
        ("depends_on_cycle", "s = Sheet()\ns.set('A1', '=A1')\ns.set('B1', '=A1 * 2')\nreturn s.get('B1')"),
        ("recomputed", "s = Sheet()\ns.set('A1', '1')\ns.set('B1', '=a1*10')\ns.set('A1', '2')\nreturn s.get('b1')"),
        ("reversed_rectangle", "s = Sheet()\ns.set('A1', '5')\ns.set('B2', '-3')\ns.set('C1', '=min(B2:A1)')\nreturn s.get('C1')"),
        ("failed_set_keeps_content", "s = Sheet()\ns.set('A1', '7')\ntry:\n    s.set('A1', '=(1')\nexcept ValueError:\n    pass\nreturn s.get('A1')"),
        ("bad_cell_name", "Sheet().set('A100', '1')"),
    ],
    gen=r'''
def gen(rng):
    cells = ["A1", "A2", "B1", "B2", "C1", "C3"]
    def formula(depth=0):
        roll = rng.random()
        if depth > 2 or roll < 0.3:
            return rng.choice(["1", "2.5", "0", "7", "a1"] + cells)
        if roll < 0.55:
            return f"{formula(depth + 1)} {rng.choice('+-*/')} {formula(depth + 1)}"
        if roll < 0.62:
            return "-" + formula(depth + 1)
        if roll < 0.7:
            return f"({formula(depth + 1)})"
        a, b = rng.choice(cells), rng.choice(cells)
        return f"{rng.choice(['SUM', 'min', 'MAX', 'avg'])}({a}:{b})" if rng.random() < 0.8 else f"SUM({a})"
    lines = ["s = Sheet()", "out = []"]
    for _ in range(rng.randint(1, 7)):
        content = rng.choice(["1", "-3", "4", " 2.5 ", "=" + formula(), "=" + formula(), "=" + formula(), "",
                              "=1+", "abc", "=FOO(A1)", "=A1:B2", "=2..5", "1e3"])
        lines.append(f"out.append(T(s.set, {rng.choice(cells + ['c1', 'AA1'])!r}, {content!r}))")
    lines.append(f"out.append([s.get(c) for c in {cells!r}])")
    lines.append("return out")
    return "\n".join(lines)
''',
    # "ASCII digits" is written twice in the prompt (number cells, numbers in formulas)
    added={"ascii_digits_only": [f"s = Sheet()\nout = [T(s.set, 'A1', {t!r})]\nout.append(s.get('A1'))\nreturn out"
                                 for t in ("٣", "１２", "1.٣", "-٣", "=٣+1", "=1.٣")]},
    mutants={"empty_counts_in_avg": [("            if value is not None:\n                values.append(value)", "            values.append(0 if value is None else value)")],
             "unicode_digits_accepted": [(r'_NUMBER = re.compile(r"-?[0-9]+(\.[0-9]+)?")', r'_NUMBER = re.compile(r"-?\d+(\.\d+)?")')]},
    rubric="Done means the parser accepts exactly the grammar, case-insensitive names, numbers and empty cells behave as specified, functions ignore empty cells, #DIV/0! and #CYCLE! appear where specified and propagate (first error left to right, row by row in rectangles), and a failed set keeps the previous content.",
))

# ---------------------------------------------------------------------------------------
SPECS.append(dict(
    id="c2_bank", type="complex", title="Bank accounts with overdrafts, transfers, interest and undo",
    why="History, validation order, interest rounding and a multi-level undo interact.",
    module="bank", names=["Bank"],
    prompt=r'''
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

''' + TESTS,
    stub=r'''
class Bank:
    def open(self, account, overdraft=0):
        raise NotImplementedError
''',
    reference=r'''
import copy
import re
from decimal import ROUND_HALF_EVEN, Decimal

_RATE = re.compile(r"[0-9]+(\.[0-9]+)?")


def _positive_int(value):
    if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
        raise ValueError("amount must be an int > 0")


class Bank:
    def __init__(self):
        self._accounts = {}
        self._undo = []

    def _save(self, name):
        self._undo.append((name, copy.deepcopy(self._accounts)))

    def _get(self, account):
        if account not in self._accounts:
            raise KeyError(account)
        return self._accounts[account]

    def open(self, account, overdraft=0):
        if not isinstance(account, str) or not account or account in self._accounts:
            raise ValueError("bad or existing account")
        if not isinstance(overdraft, int) or isinstance(overdraft, bool) or overdraft < 0:
            raise ValueError("bad overdraft")
        self._save("open")
        self._accounts[account] = {"balance": 0, "overdraft": overdraft, "history": []}

    def _move(self, record, amount, kind):
        record["balance"] += amount if kind in ("deposit", "transfer_in") else -amount
        record["history"].append((kind, amount, record["balance"]))

    def deposit(self, account, amount):
        record = self._get(account)
        _positive_int(amount)
        self._save("deposit")
        self._move(record, amount, "deposit")

    def withdraw(self, account, amount):
        record = self._get(account)
        _positive_int(amount)
        if record["balance"] - amount < -record["overdraft"]:
            raise RuntimeError("insufficient funds")
        self._save("withdraw")
        self._move(record, amount, "withdraw")

    def transfer(self, source, target, amount):
        src, dst = self._get(source), self._get(target)
        if source == target:
            raise ValueError("same account")
        _positive_int(amount)
        if src["balance"] - amount < -src["overdraft"]:
            raise RuntimeError("insufficient funds")
        self._save("transfer")
        self._move(src, amount, "transfer_out")
        self._move(dst, amount, "transfer_in")

    def interest(self, rate):
        if not isinstance(rate, str) or not _RATE.fullmatch(rate) or Decimal(rate) <= 0:
            raise ValueError("bad rate")
        self._save("interest")
        for record in self._accounts.values():
            if record["balance"] > 0:
                gain = int((Decimal(record["balance"]) * Decimal(rate) / 100).quantize(Decimal(1), rounding=ROUND_HALF_EVEN))
                if gain > 0:
                    record["balance"] += gain
                    record["history"].append(("interest", gain, record["balance"]))

    def undo(self):
        if not self._undo:
            raise RuntimeError("nothing to undo")
        name, state = self._undo.pop()
        self._accounts = state
        return name

    def balance(self, account):
        return self._get(account)["balance"]

    def history(self, account):
        return list(self._get(account)["history"])
''',
    visible=[
        ("deposit_withdraw", "b = Bank()\nb.open('a')\nb.deposit('a', 500)\nb.withdraw('a', 200)\nreturn [b.balance('a'), b.history('a')]"),
        ("overdraft_limit", "b = Bank()\nb.open('a', overdraft=100)\nb.withdraw('a', 100)\nb.withdraw('a', 1)"),
        ("transfer", "b = Bank()\nb.open('a')\nb.open('b')\nb.deposit('a', 1000)\nb.transfer('a', 'b', 250)\nreturn [b.history('a'), b.history('b')]"),
        ("undo_twice", "b = Bank()\nb.open('a')\nb.deposit('a', 10)\nb.deposit('a', 20)\nreturn [b.undo(), b.undo(), b.balance('a')]"),
        ("unknown_account", "Bank().deposit('nobody', 5)"),
    ],
    hidden=[
        ("interest_half_even", "b = Bank()\nb.open('a')\nb.open('b')\nb.deposit('a', 250)\nb.deposit('b', 350)\nb.interest('2')\nreturn [b.history('a'), b.history('b')]"),
        ("undo_open_removes_account", "b = Bank()\nb.open('a')\nb.undo()\nreturn b.balance('a')"),
        ("failed_call_not_undoable", "b = Bank()\nb.open('a')\ntry:\n    b.withdraw('a', 5)\nexcept RuntimeError:\n    pass\nreturn b.undo()"),
        ("error_order_target_before_amount", "b = Bank()\nb.open('a')\nb.transfer('a', 'zz', -1)"),
        ("same_account_before_amount", "b = Bank()\nb.open('a')\nb.transfer('a', 'a', 0)"),
        ("bool_amount", "b = Bank()\nb.open('a')\nb.deposit('a', True)"),
        ("undo_interest_without_gain", "b = Bank()\nb.open('a')\nb.interest('1')\nreturn [b.undo(), b.undo()]"),
    ],
    gen=r'''
def gen(rng):
    lines = ["b = Bank()", "out = []"]
    names = ["a", "b", "c"]
    for _ in range(rng.randint(1, 12)):
        op = rng.choice(["open", "open", "deposit", "deposit", "withdraw", "transfer", "interest", "undo", "balance", "history"])
        acc = rng.choice(names + ["zz", ""])
        amount = rng.choice([1, 5, 37, 50, 99, 250, 1000, 1234, 0, -5, "True", "2.5"])
        if op == "open":
            call = f"b.open, {acc!r}, {rng.choice([0, 0, 100, 1000, -1])}"
        elif op in ("deposit", "withdraw"):
            call = f"b.{op}, {acc!r}, {amount}"
        elif op == "transfer":
            call = f"b.transfer, {acc!r}, {rng.choice(names + ['zz'])!r}, {amount}"
        elif op == "interest":
            call = f"b.interest, {rng.choice(['1', '2.5', '0.5', '10', '1.7', '3.33', '7', '0', '-1', '1e2'])!r}"
        elif op == "undo":
            call = "b.undo"
        else:
            call = f"b.{op}, {acc!r}"
        lines.append(f"out.append(T({call}))")
    lines.append("out.append({n: (T(b.balance, n), T(b.history, n)) for n in " + repr(names) + "})")
    lines.append("return out")
    return "\n".join(lines)
''',
    mutants={"interest_rounds_down": [("quantize(Decimal(1), rounding=ROUND_HALF_EVEN)", "quantize(Decimal(1), rounding='ROUND_DOWN')")]},
    rubric="Done means every method follows the specification: validation order and exception types, overdrafts, history entries and kinds, interest in opening order with half-even rounding, failed calls changing nothing, and undo restoring the exact previous state, including after open and interest.",
))

# ---------------------------------------------------------------------------------------
SPECS.append(dict(
    id="c3_inventory", type="complex", title="FIFO inventory with cost lots, write-offs and alerts",
    why="Lot merging, FIFO shipping, LIFO write-offs and alerts interact through shared lots.",
    module="inventory", names=["Inventory"],
    prompt=r'''
Write `inventory.py` with a class `Inventory` that tracks stock in cost lots. Quantities and costs are `int` (a `bool` is never accepted). A `sku` is a non-empty `str`. Invalid arguments raise `ValueError`.

- `receive(sku, qty, unit_cost)`: `qty > 0`, `unit_cost >= 0` (cents). Adds a lot at the end (newest). If the newest existing lot of that sku has the same `unit_cost`, the quantity is added to it instead.
- `ship(sku, qty)`: `qty > 0`. Removes `qty` units taking the oldest lots first (FIFO) and returns the total cost of the removed units. If the stock is smaller than `qty`, raise `RuntimeError` and change nothing.
- `write_off(sku, qty)`: like `ship`, but takes the newest lots first (damaged goods are the latest ones) and returns their cost.
- `stock(sku)`: units on hand (0 for an unknown sku).
- `lots(sku)`: a new list of `(qty, unit_cost)` tuples, oldest first. Empty lots never appear.
- `value(sku=None)`: total cost of the units on hand for one sku, or for all skus when `sku` is `None`.
- `set_minimum(sku, qty)`: `qty >= 0`, the minimum stock wanted for this sku (`0` removes it).
- `alerts()`: sorted list of the skus whose stock is below their minimum.

''' + TESTS,
    stub=r'''
class Inventory:
    def receive(self, sku, qty, unit_cost):
        raise NotImplementedError
''',
    reference=r'''
def _check_sku(sku):
    if not isinstance(sku, str) or not sku:
        raise ValueError("bad sku")


def _check_int(value, low):
    if not isinstance(value, int) or isinstance(value, bool) or value < low:
        raise ValueError(f"expected an int >= {low}")


class Inventory:
    def __init__(self):
        self._lots = {}
        self._minimum = {}

    def receive(self, sku, qty, unit_cost):
        _check_sku(sku)
        _check_int(qty, 1)
        _check_int(unit_cost, 0)
        lots = self._lots.setdefault(sku, [])
        if lots and lots[-1][1] == unit_cost:
            lots[-1][0] += qty
        else:
            lots.append([qty, unit_cost])

    def _take(self, sku, qty, newest_first):
        _check_sku(sku)
        _check_int(qty, 1)
        if self.stock(sku) < qty:
            raise RuntimeError("not enough stock")
        lots = self._lots[sku]
        cost = 0
        while qty:
            lot = lots[-1] if newest_first else lots[0]
            used = min(qty, lot[0])
            cost += used * lot[1]
            lot[0] -= used
            qty -= used
            if lot[0] == 0:
                lots.remove(lot)
        return cost

    def ship(self, sku, qty):
        return self._take(sku, qty, newest_first=False)

    def write_off(self, sku, qty):
        return self._take(sku, qty, newest_first=True)

    def stock(self, sku):
        _check_sku(sku)
        return sum(q for q, _ in self._lots.get(sku, []))

    def lots(self, sku):
        _check_sku(sku)
        return [(q, c) for q, c in self._lots.get(sku, [])]

    def value(self, sku=None):
        if sku is None:
            return sum(q * c for lots in self._lots.values() for q, c in lots)
        _check_sku(sku)
        return sum(q * c for q, c in self._lots.get(sku, []))

    def set_minimum(self, sku, qty):
        _check_sku(sku)
        _check_int(qty, 0)
        if qty == 0:
            self._minimum.pop(sku, None)
        else:
            self._minimum[sku] = qty

    def alerts(self):
        return sorted(sku for sku, minimum in self._minimum.items() if self.stock(sku) < minimum)
''',
    visible=[
        ("fifo_cost", "inv = Inventory()\ninv.receive('pen', 10, 100)\ninv.receive('pen', 10, 150)\nreturn [inv.ship('pen', 15), inv.lots('pen')]"),
        ("merge_same_cost", "inv = Inventory()\ninv.receive('a', 2, 5)\ninv.receive('a', 3, 5)\nreturn inv.lots('a')"),
        ("not_enough", "inv = Inventory()\ninv.receive('a', 2, 5)\ninv.ship('a', 3)"),
        ("alerts", "inv = Inventory()\ninv.set_minimum('b', 5)\ninv.set_minimum('a', 1)\ninv.receive('a', 1, 0)\nreturn inv.alerts()"),
    ],
    hidden=[
        ("write_off_newest", "inv = Inventory()\ninv.receive('a', 5, 10)\ninv.receive('a', 5, 20)\nreturn [inv.write_off('a', 7), inv.lots('a')]"),
        ("merge_only_with_newest", "inv = Inventory()\ninv.receive('a', 1, 5)\ninv.receive('a', 1, 6)\ninv.receive('a', 1, 5)\nreturn inv.lots('a')"),
        ("merge_after_shipping", "inv = Inventory()\ninv.receive('a', 2, 5)\ninv.receive('a', 2, 7)\ninv.write_off('a', 2)\ninv.receive('a', 1, 5)\nreturn inv.lots('a')"),
        ("failed_ship_changes_nothing", "inv = Inventory()\ninv.receive('a', 2, 5)\ntry:\n    inv.ship('a', 9)\nexcept RuntimeError:\n    pass\nreturn [inv.stock('a'), inv.value()]"),
        ("unknown_stock_zero", "return Inventory().stock('ghost')"),
        ("bool_qty", "Inventory().receive('a', True, 1)"),
        ("minimum_zero_removes", "inv = Inventory()\ninv.set_minimum('a', 3)\ninv.set_minimum('a', 0)\nreturn inv.alerts()"),
    ],
    gen=r'''
def gen(rng):
    lines = ["inv = Inventory()", "out = []"]
    skus = ["a", "b"]
    for _ in range(rng.randint(1, 12)):
        op = rng.choice(["receive", "receive", "receive", "ship", "ship", "write_off", "set_minimum", "alerts", "value", "lots", "stock"])
        sku = rng.choice(skus + ([""] if rng.random() < 0.05 else []))
        if op == "receive":
            call = f"inv.receive, {sku!r}, {rng.choice([1, 2, 5, 10, 0, -1])}, {rng.choice([0, 5, 5, 7, 100, -1])}"
        elif op in ("ship", "write_off"):
            call = f"inv.{op}, {sku!r}, {rng.choice([1, 2, 3, 6, 15, 0])}"
        elif op == "set_minimum":
            call = f"inv.set_minimum, {sku!r}, {rng.choice([0, 1, 4, 10, -2])}"
        elif op == "alerts":
            call = "inv.alerts"
        elif op == "value":
            call = "inv.value" + (f", {sku!r}" if rng.random() < 0.5 else "")
        else:
            call = f"inv.{op}, {sku!r}"
        lines.append(f"out.append(T({call}))")
    lines.append("out.append([inv.lots(s) for s in " + repr(skus) + "])")
    lines.append("return out")
    return "\n".join(lines)
''',
    mutants={"write_off_oldest_first": [("        return self._take(sku, qty, newest_first=True)", "        return self._take(sku, qty, newest_first=False)")]},
    rubric="Done means lots are merged only with the newest lot of the same cost, shipping is FIFO and write-offs take the newest lots, failed calls change nothing, empty lots disappear, value, stock and alerts are right, and every invalid argument raises the specified error.",
))

# ---------------------------------------------------------------------------------------
SPECS.append(dict(
    id="c4_calendar", type="complex", title="Meeting room calendar with people, slots and free time",
    why="Booking rules on rooms and people, validation order, cancellation and free slot search interact.",
    module="calendar_rooms", names=["Calendar"],
    prompt=r'''
Write `calendar_rooms.py` with a class `Calendar(rooms)` for one day of meeting rooms. `rooms` is a list of distinct non-empty `str` (else `ValueError`). Times are `int` minutes after midnight (a `bool` is never accepted).

- `book(room, start, end, who)` returns a booking id: `1` for the first successful booking, then `2`, `3`... (ids are never reused).
  Checks, in this order:
  1. `room` must exist, else `KeyError`.
  2. `start` and `end` must be `int`, `480 <= start < end <= 1200` (8:00 to 20:00), both multiples of 15, and `who` a non-empty `str`, else `ValueError`.
  3. the room must be free during `[start, end)`, else `RuntimeError`. Bookings that only touch (one ends when the other starts) do not overlap.
  4. `who` must not already have an overlapping booking in any room, else `RuntimeError`.
- `cancel(booking_id)` removes a booking, `KeyError` if it does not exist (or was already cancelled).
- `free_slots(room, length)`: `KeyError` for an unknown room, `length` must be an `int >= 15` and a multiple of 15 (else `ValueError`). Returns the maximal free intervals `(start, end)` of that room between 480 and 1200, in time order, keeping only those at least `length` minutes long.
- `bookings_of(who)`: list of `(booking_id, room, start, end)` for that person, sorted by start, then by room name.

''' + TESTS,
    stub=r'''
class Calendar:
    def __init__(self, rooms):
        raise NotImplementedError
''',
    reference=r'''
DAY_START, DAY_END, STEP = 480, 1200, 15


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


class Calendar:
    def __init__(self, rooms):
        if not isinstance(rooms, list) or len(set(rooms)) != len(rooms) or not all(isinstance(r, str) and r for r in rooms):
            raise ValueError("rooms must be distinct non-empty strings")
        self._rooms = list(rooms)
        self._bookings = {}
        self._next_id = 1

    def _room(self, room):
        if room not in self._rooms:
            raise KeyError(room)

    def book(self, room, start, end, who):
        self._room(room)
        if not (_is_int(start) and _is_int(end) and DAY_START <= start < end <= DAY_END
                and start % STEP == 0 and end % STEP == 0 and isinstance(who, str) and who):
            raise ValueError("bad booking")
        for b_room, b_start, b_end, b_who in self._bookings.values():
            if b_room == room and b_start < end and start < b_end:
                raise RuntimeError("room busy")
        for b_room, b_start, b_end, b_who in self._bookings.values():
            if b_who == who and b_start < end and start < b_end:
                raise RuntimeError("person busy")
        booking_id = self._next_id
        self._next_id += 1
        self._bookings[booking_id] = (room, start, end, who)
        return booking_id

    def cancel(self, booking_id):
        if booking_id not in self._bookings:
            raise KeyError(booking_id)
        del self._bookings[booking_id]

    def free_slots(self, room, length):
        self._room(room)
        if not _is_int(length) or length < STEP or length % STEP:
            raise ValueError("bad length")
        busy = sorted((s, e) for r, s, e, _ in self._bookings.values() if r == room)
        slots, cursor = [], DAY_START
        for start, end in busy + [(DAY_END, DAY_END)]:
            if start - cursor >= length:
                slots.append((cursor, start))
            cursor = max(cursor, end)
        return slots

    def bookings_of(self, who):
        mine = [(i, r, s, e) for i, (r, s, e, w) in self._bookings.items() if w == who]
        return sorted(mine, key=lambda b: (b[2], b[1]))
''',
    visible=[
        ("book_and_ids", "c = Calendar(['red', 'blue'])\nreturn [c.book('red', 540, 600, 'ana'), c.book('blue', 540, 600, 'bo')]"),
        ("room_busy", "c = Calendar(['red'])\nc.book('red', 540, 600, 'ana')\nc.book('red', 585, 615, 'bo')"),
        ("touching_ok", "c = Calendar(['red'])\nc.book('red', 540, 600, 'ana')\nreturn c.book('red', 600, 660, 'ana')"),
        ("free_slots", "c = Calendar(['red'])\nc.book('red', 540, 600, 'ana')\nc.book('red', 660, 720, 'bo')\nreturn c.free_slots('red', 60)"),
        ("bad_quarter", "Calendar(['red']).book('red', 545, 600, 'ana')"),
    ],
    hidden=[
        ("person_busy_other_room", "c = Calendar(['red', 'blue'])\nc.book('red', 540, 600, 'ana')\nc.book('blue', 570, 630, 'ana')"),
        ("room_checked_before_values", "Calendar(['red']).book('green', 1, 0, '')"),
        ("ids_not_reused", "c = Calendar(['red'])\na = c.book('red', 480, 495, 'x')\nc.cancel(a)\nreturn c.book('red', 480, 495, 'x')"),
        ("cancel_twice", "c = Calendar(['red'])\nc.cancel(c.book('red', 480, 495, 'x'))\nc.cancel(1)"),
        ("bookings_sorted", "c = Calendar(['b', 'a'])\nc.book('b', 600, 615, 'x')\nc.book('b', 480, 495, 'y')\nc.book('a', 480, 495, 'z')\nreturn [c.bookings_of('x'), c.free_slots('b', 15)]"),
        ("whole_day_free", "return Calendar(['red']).free_slots('red', 720)"),
        ("bad_length", "Calendar(['red']).free_slots('red', 20)"),
    ],
    gen=r'''
def gen(rng):
    lines = ["c = Calendar(['red', 'blue'])", "out = []"]
    for _ in range(rng.randint(1, 12)):
        op = rng.choice(["book", "book", "book", "book", "cancel", "free_slots", "bookings_of"])
        if op == "book":
            start = rng.choice([480, 495, 540, 585, 600, 660, 1140, 1185, 470, 545])
            end = start + rng.choice([15, 30, 45, 60, 0, -15, 20])
            call = f"c.book, {rng.choice(['red', 'red', 'blue', 'green'])!r}, {start}, {end}, {rng.choice(['ana', 'bo', 'cy', ''])!r}"
        elif op == "cancel":
            call = f"c.cancel, {rng.randint(1, 6)}"
        elif op == "free_slots":
            call = f"c.free_slots, {rng.choice(['red', 'blue', 'green'])!r}, {rng.choice([15, 30, 60, 120, 720, 20, 0])}"
        else:
            call = f"c.bookings_of, {rng.choice(['ana', 'bo', 'cy'])!r}"
        lines.append(f"out.append(T({call}))")
    lines.append("out.append([c.free_slots('red', 15), c.free_slots('blue', 15)])")
    lines.append("return out")
    return "\n".join(lines)
''',
    mutants={"person_rule_ignores_touching": [("if b_who == who and b_start < end and start < b_end:", "if b_who == who and b_start <= end and start <= b_end:")]},
    rubric="Done means bookings follow every rule and the check order (room, values, room conflict, person conflict), touching bookings are allowed, ids grow and are never reused, cancel raises KeyError for unknown ids, free slots are maximal, ordered and filtered by length, and bookings_of is sorted by start then room.",
))

# ---------------------------------------------------------------------------------------
SPECS.append(dict(
    id="c5_cache", type="complex", title="LRU cache with expiry, statistics and resizing",
    why="Recency, expiry, eviction order and four counters must stay consistent across every method.",
    module="lru", names=["Cache"],
    prompt=r'''
Write `lru.py` with a class `Cache(capacity, clock=time.monotonic)`, a least-recently-used cache whose entries can expire. `capacity` is an `int >= 1` (a `bool` is not accepted, else `ValueError`). `clock()` returns the current time in seconds.

An entry put with `ttl` expires at `clock() + ttl` (at that exact time it is already expired). `ttl` is `None` (never expires) or an `int` or `float` greater than 0 (else `ValueError`). An expired entry behaves as absent everywhere.

- `put(key, value, ttl=None)`: if the key holds a live entry, replace its value and expiry and make it the most recent. Otherwise (missing or expired key, an expired one is first removed): if the cache already holds `capacity` entries (expired ones included), first remove every expired entry, then, if it is still full, evict the least recently used entry. Then insert the new entry as the most recent.
- `get(key, default=None)`: returns the value and makes it the most recent (a hit), or returns `default` (a miss).
- `peek(key)`: returns the value or `None`, without changing recency or hits and misses.
- `delete(key)`: removes the key, returns `True` if a live entry was removed, `False` otherwise.
- `keys()`: list of the live keys from least to most recently used.
- `len(cache)`: number of live entries.
- `resize(capacity)`: same rule as the constructor. If more entries than the new capacity remain, first remove every expired entry, then evict least recently used entries until the size fits.
- `stats()`: a new dict `{"hits", "misses", "evictions", "expirations"}`. `expirations` counts expired entries removed by `get`, `peek`, `put`, `delete` and `resize`. `keys()` and `len()` never remove anything and change no counter.

''' + TESTS,
    stub=r'''
import time


class Cache:
    def __init__(self, capacity, clock=time.monotonic):
        raise NotImplementedError
''',
    reference=r'''
import time
from collections import OrderedDict


def _check_capacity(capacity):
    if not isinstance(capacity, int) or isinstance(capacity, bool) or capacity < 1:
        raise ValueError("capacity must be an int >= 1")


class Cache:
    def __init__(self, capacity, clock=time.monotonic):
        _check_capacity(capacity)
        self._capacity = capacity
        self._clock = clock
        self._data = OrderedDict()
        self._stats = {"hits": 0, "misses": 0, "evictions": 0, "expirations": 0}

    def _is_expired(self, key):
        expires = self._data[key][1]
        return expires is not None and self._clock() >= expires

    def _drop_if_expired(self, key):
        if key in self._data and self._is_expired(key):
            del self._data[key]
            self._stats["expirations"] += 1

    def _purge(self):
        for key in list(self._data):
            self._drop_if_expired(key)

    def _evict_until(self, size):
        while len(self._data) > size:
            self._data.popitem(last=False)
            self._stats["evictions"] += 1

    def put(self, key, value, ttl=None):
        if ttl is not None and (not isinstance(ttl, (int, float)) or isinstance(ttl, bool) or ttl <= 0):
            raise ValueError("ttl must be None or > 0")
        expires = None if ttl is None else self._clock() + ttl
        self._drop_if_expired(key)
        if key in self._data:
            self._data[key] = (value, expires)
            self._data.move_to_end(key)
            return
        if len(self._data) >= self._capacity:
            self._purge()
            self._evict_until(self._capacity - 1)
        self._data[key] = (value, expires)

    def get(self, key, default=None):
        self._drop_if_expired(key)
        if key not in self._data:
            self._stats["misses"] += 1
            return default
        self._stats["hits"] += 1
        self._data.move_to_end(key)
        return self._data[key][0]

    def peek(self, key):
        self._drop_if_expired(key)
        return self._data[key][0] if key in self._data else None

    def delete(self, key):
        self._drop_if_expired(key)
        if key in self._data:
            del self._data[key]
            return True
        return False

    def keys(self):
        return [key for key in self._data if not self._is_expired(key)]

    def __len__(self):
        return len(self.keys())

    def resize(self, capacity):
        _check_capacity(capacity)
        self._capacity = capacity
        if len(self._data) > capacity:
            self._purge()
            self._evict_until(capacity)

    def stats(self):
        return dict(self._stats)
''',
    visible=[
        ("lru_eviction", "c = Cache(2)\nc.put('a', 1)\nc.put('b', 2)\nc.get('a')\nc.put('c', 3)\nreturn [c.keys(), c.stats()]"),
        ("expiry", "now = [0.0]\nc = Cache(3, clock=lambda: now[0])\nc.put('a', 1, ttl=5)\nnow[0] = 5.0\nreturn [c.get('a', 'gone'), c.stats()]"),
        ("peek_keeps_order", "c = Cache(2)\nc.put('a', 1)\nc.put('b', 2)\nc.peek('a')\nc.put('c', 3)\nreturn c.keys()"),
        ("bad_capacity", "Cache(0)"),
    ],
    hidden=[
        ("expired_removed_before_eviction", "now = [0.0]\nc = Cache(2, clock=lambda: now[0])\nc.put('a', 1, ttl=1)\nc.put('b', 2)\nnow[0] = 2.0\nc.put('c', 3)\nreturn [c.keys(), c.stats()]"),
        ("update_moves_to_end", "c = Cache(2)\nc.put('a', 1)\nc.put('b', 2)\nc.put('a', 10)\nc.put('c', 3)\nreturn [c.keys(), c.peek('a')]"),
        ("len_does_not_count", "now = [0.0]\nc = Cache(2, clock=lambda: now[0])\nc.put('a', 1, ttl=1)\nnow[0] = 3.0\nreturn [len(c), c.stats(), c.delete('a'), c.stats()]"),
        ("resize_evicts_oldest", "c = Cache(3)\nfor k in 'abc':\n    c.put(k, k)\nc.resize(1)\nreturn [c.keys(), c.stats()]"),
        ("bool_ttl", "Cache(1).put('a', 1, ttl=True)"),
        ("miss_counts", "c = Cache(1)\nreturn [c.get('x'), c.get('x', 0), c.stats()]"),
    ],
    gen=r'''
def gen(rng):
    lines = ["now = [0.0]", f"c = Cache({rng.choice([1, 2, 3])}, clock=lambda: now[0])", "out = []"]
    for _ in range(rng.randint(1, 15)):
        op = rng.choice(["put", "put", "put", "get", "get", "peek", "delete", "keys", "len", "resize", "tick", "stats"])
        key = rng.choice("abcd")
        if op == "put":
            ttl = rng.choice([None, None, 1, 2, 2.5, 5, 0, -1, "True"])
            call = f"c.put, {key!r}, {rng.randint(0, 9)}, {ttl}"
        elif op in ("get", "peek", "delete"):
            call = f"c.{op}, {key!r}"
        elif op == "keys":
            call = "c.keys"
        elif op == "len":
            call = "len, c"
        elif op == "resize":
            call = f"c.resize, {rng.choice([1, 2, 3, 4, 0])}"
        elif op == "stats":
            call = "c.stats"
        else:
            lines.append(f"now[0] += {rng.choice([0.5, 1, 1, 2, 3])}")
            continue
        lines.append(f"out.append(T({call}))")
    lines.append("out.append([c.keys(), c.stats()])")
    lines.append("return out")
    return "\n".join(lines)
''',
    mutants={"peek_refreshes_recency": [("        return self._data[key][0] if key in self._data else None",
                                          "        if key in self._data:\n            self._data.move_to_end(key)\n        return self._data[key][0] if key in self._data else None")]},
    rubric="Done means recency, expiry (at exactly the expiry time), eviction (expired entries first, then least recent), resizing and the four counters follow the specification for every method, and keys() and len() never change anything.",
))

# ---------------------------------------------------------------------------------------
SPECS.append(dict(
    id="c6_orderbook", type="complex", title="Limit order book with price-time priority",
    why="Matching, partial fills, market orders, cancellation and depth all share the resting orders.",
    module="orderbook", names=["OrderBook"],
    prompt=r'''
Write `orderbook.py` with a class `OrderBook`, a matching engine for one product.

- `submit(side, qty, price=None)` returns `(order_id, trades)`. `side` is `"buy"` or `"sell"`, `qty` an `int > 0`, `price` an `int > 0` (a limit order) or `None` (a market order). Invalid arguments raise `ValueError` (a `bool` is not an `int`). Order ids are `1, 2, 3...` in submission order, also for market orders.
- Matching: an incoming buy order matches resting sell orders from the lowest price up, an incoming sell order matches resting buy orders from the highest price down. At the same price, the oldest resting order comes first. A limit order only matches prices at least as good as its own price (a buy at 100 takes asks <= 100, a sell at 100 takes bids >= 100). Each fill produces a trade `(buy_order_id, sell_order_id, price, qty)` at the resting order's price, in the order the fills happen.
- After matching, the rest of a limit order rests in the book (keeping its arrival time for priority), the rest of a market order is cancelled. A partially filled resting order keeps its priority.
- `cancel(order_id)` removes a resting order and returns `True`, or returns `False` if it is not resting (unknown, filled, cancelled or a market order).
- `best_bid()` and `best_ask()` return the best resting price or `None`.
- `depth(side)` returns a list of `(price, total_qty)` for the resting orders of that side, best price first (highest for `"buy"`, lowest for `"sell"`). Invalid side: `ValueError`.

''' + TESTS,
    stub=r'''
class OrderBook:
    def submit(self, side, qty, price=None):
        raise NotImplementedError
''',
    reference=r'''
def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


class OrderBook:
    def __init__(self):
        self._next_id = 1
        self._resting = {"buy": [], "sell": []}   # [order_id, price, qty], kept in arrival order

    def _best(self, side):
        orders = self._resting[side]
        if not orders:
            return None
        if side == "buy":
            return max(orders, key=lambda o: (o[1], -o[0]))
        return min(orders, key=lambda o: (o[1], o[0]))

    def submit(self, side, qty, price=None):
        if side not in ("buy", "sell") or not _is_int(qty) or qty <= 0:
            raise ValueError("bad order")
        if price is not None and (not _is_int(price) or price <= 0):
            raise ValueError("bad price")
        order_id = self._next_id
        self._next_id += 1
        other = "sell" if side == "buy" else "buy"
        trades = []
        while qty:
            best = self._best(other)
            if best is None:
                break
            if price is not None and (best[1] > price if side == "buy" else best[1] < price):
                break
            fill = min(qty, best[2])
            buyer, seller = (order_id, best[0]) if side == "buy" else (best[0], order_id)
            trades.append((buyer, seller, best[1], fill))
            best[2] -= fill
            qty -= fill
            if best[2] == 0:
                self._resting[other].remove(best)
        if qty and price is not None:
            self._resting[side].append([order_id, price, qty])
        return order_id, trades

    def cancel(self, order_id):
        for orders in self._resting.values():
            for order in orders:
                if order[0] == order_id:
                    orders.remove(order)
                    return True
        return False

    def best_bid(self):
        best = self._best("buy")
        return None if best is None else best[1]

    def best_ask(self):
        best = self._best("sell")
        return None if best is None else best[1]

    def depth(self, side):
        if side not in ("buy", "sell"):
            raise ValueError("bad side")
        totals = {}
        for _, price, qty in self._resting[side]:
            totals[price] = totals.get(price, 0) + qty
        return sorted(totals.items(), key=lambda item: -item[0] if side == "buy" else item[0])
''',
    visible=[
        ("simple_cross", "ob = OrderBook()\nob.submit('sell', 5, 101)\nreturn ob.submit('buy', 3, 102)"),
        ("price_time_priority", "ob = OrderBook()\nob.submit('sell', 2, 100)\nob.submit('sell', 2, 99)\nob.submit('sell', 2, 99)\nreturn ob.submit('buy', 5, 100)"),
        ("market_rest_cancelled", "ob = OrderBook()\nob.submit('buy', 1, 50)\nreturn [ob.submit('sell', 4), ob.depth('sell'), ob.depth('buy')]"),
        ("depth_and_best", "ob = OrderBook()\nob.submit('buy', 1, 10)\nob.submit('buy', 2, 12)\nob.submit('buy', 3, 10)\nreturn [ob.depth('buy'), ob.best_bid(), ob.best_ask()]"),
        ("bad_qty", "OrderBook().submit('buy', 0, 10)"),
    ],
    hidden=[
        ("limit_not_crossing", "ob = OrderBook()\nob.submit('sell', 1, 105)\nreturn [ob.submit('buy', 1, 104), ob.best_bid(), ob.best_ask()]"),
        ("partial_keeps_priority", "ob = OrderBook()\nob.submit('buy', 5, 10)\nob.submit('buy', 5, 10)\nob.submit('sell', 3, 10)\nreturn ob.submit('sell', 4, 9)"),
        ("cancel_twice", "ob = OrderBook()\noid, _ = ob.submit('buy', 1, 10)\nreturn [ob.cancel(oid), ob.cancel(oid), ob.cancel(99)]"),
        ("market_id_counts", "ob = OrderBook()\nob.submit('sell', 1)\nreturn ob.submit('buy', 1, 5)[0]"),
        ("bool_price", "OrderBook().submit('sell', 1, True)"),
        ("sell_takes_highest_bid", "ob = OrderBook()\nob.submit('buy', 1, 98)\nob.submit('buy', 1, 99)\nreturn ob.submit('sell', 2, 97)"),
    ],
    gen=r'''
def gen(rng):
    lines = ["ob = OrderBook()", "out = []"]
    for _ in range(rng.randint(1, 14)):
        op = rng.choice(["submit", "submit", "submit", "submit", "cancel", "depth", "best"])
        if op == "submit":
            price = rng.choice([None, 98, 99, 100, 100, 101, 102, 0, "True"])
            call = f"ob.submit, {rng.choice(['buy', 'sell', 'buy', 'sell', 'hold'])!r}, {rng.choice([1, 2, 3, 5, 8, 0])}, {price}"
        elif op == "cancel":
            call = f"ob.cancel, {rng.randint(1, 8)}"
        elif op == "depth":
            call = f"ob.depth, {rng.choice(['buy', 'sell', 'x'])!r}"
        else:
            call = rng.choice(["ob.best_bid", "ob.best_ask"])
        lines.append(f"out.append(T({call}))")
    lines.append("out.append([ob.depth('buy'), ob.depth('sell')])")
    lines.append("return out")
    return "\n".join(lines)
''',
    mutants={"newest_first_at_same_price": [("return min(orders, key=lambda o: (o[1], o[0]))", "return min(orders, key=lambda o: (o[1], -o[0]))")]},
    rubric="Done means matching follows price-time priority on both sides, limit prices are respected, trades are at the resting price in fill order, partial fills keep priority, market remainders are cancelled, ids count every order, cancel, best prices and depth are right, and invalid arguments raise ValueError.",
))
