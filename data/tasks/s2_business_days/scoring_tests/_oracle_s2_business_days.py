import re
from datetime import date, timedelta

_FORMAT = re.compile(r"\d{4}-\d{2}-\d{2}")


def _parse(text):
    if not isinstance(text, str) or not _FORMAT.fullmatch(text):
        raise ValueError(f"not a YYYY-MM-DD date: {text!r}")
    return date.fromisoformat(text)


def _is_business(d, holidays):
    return d.weekday() < 5 and d not in holidays


def add_business_days(day, n, holidays=()):
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError("n must be an int")
    current = _parse(day)
    off = {_parse(h) for h in holidays}
    if n == 0:
        while not _is_business(current, off):
            current += timedelta(days=1)
        return current.isoformat()
    step = timedelta(days=1 if n > 0 else -1)
    remaining = abs(n)
    while remaining:
        current += step
        if _is_business(current, off):
            remaining -= 1
    return current.isoformat()


def business_days_between(start, end, holidays=()):
    a, b = _parse(start), _parse(end)
    off = {_parse(h) for h in holidays}
    if b < a:
        return -business_days_between(end, start, holidays)
    return sum(1 for k in range((b - a).days) if _is_business(a + timedelta(days=k), off))
