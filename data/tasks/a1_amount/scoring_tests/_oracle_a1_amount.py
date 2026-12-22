import re

CURRENCIES = ("EUR", "USD", "€", "$")


def _strip_currency(s):
    upper = s.upper()
    for currency in CURRENCIES:
        if upper.startswith(currency):
            return s[len(currency):].strip()
        if upper.endswith(currency):
            return s[:-len(currency)].strip()
    return s


def _split(s):
    """Return (integer part with thousands separators, decimal digits)."""
    marks = [c for c in s if c in ".,"]
    if len(set(marks)) == 2:
        pos = max(s.rfind("."), s.rfind(","))
        integer = s[:pos]
        if s[pos] in integer:
            raise ValueError("decimal mark used twice")
        return integer, s[pos + 1:]
    if len(set(marks)) == 1:
        mark = marks[0]
        pos = s.rfind(mark)
        after = s[pos + 1:]
        if s.count(mark) > 1 or len(after) == 3:
            return s, ""
        return s[:pos], after
    return s, ""


def parse_amount(text):
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    s = text.strip()
    negative = False
    if s.startswith("(") and s.endswith(")"):
        negative, s = True, s[1:-1].strip()
    s = _strip_currency(s)
    if s.startswith("-"):
        if negative:
            raise ValueError("two minus signs")
        negative, s = True, s[1:].strip()
    if not re.fullmatch(r"[0-9][0-9 .,]*", s) or s[-1] not in "0123456789":
        raise ValueError(f"cannot read {text!r}")
    integer, decimals = _split(s)
    if decimals and (not re.fullmatch(r"[0-9]{1,2}", decimals)):
        raise ValueError("at most two decimals")
    groups = re.split(r"[ .,]", integer)
    if len(groups) > 1 and (not 1 <= len(groups[0]) <= 3 or any(len(g) != 3 for g in groups[1:])):
        raise ValueError("bad thousands grouping")
    if not all(g.isdigit() for g in groups):
        raise ValueError("bad digits")
    cents = int("".join(groups)) * 100 + int(decimals.ljust(2, "0") or "0")
    return -cents if negative else cents
