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
