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
