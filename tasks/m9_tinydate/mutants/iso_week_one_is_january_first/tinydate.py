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
    d = _date(date)
    return (d.year, (d.timetuple().tm_yday + _date((d.year, 1, 1)).weekday() - 1) // 7 + 1, d.weekday() + 1)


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
