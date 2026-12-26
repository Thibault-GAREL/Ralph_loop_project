import re
from decimal import ROUND_HALF_EVEN, Context, Decimal

_NUMBER = re.compile(r"-?[0-9]+(\.[0-9]+)?")
_EXACT = Context(prec=5000)   # the default context (28 digits) refuses valid long inputs


def _int(value, name, low=None):
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError(f"{name} must be an int")
    if low is not None and value < low:
        raise ValueError(f"{name} must be >= {low}")
    return value


def round_half_even(value, places):
    if not isinstance(value, str) or not _NUMBER.fullmatch(value):
        raise ValueError("malformed decimal")
    if not isinstance(places, int) or isinstance(places, bool) or places < 0:
        raise ValueError("places must be an int >= 0")
    rounded = Decimal(value).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_EVEN, context=_EXACT)
    if rounded == 0:
        rounded = rounded.copy_abs()
    return format(rounded, "f")


def split_bill(total, n):
    _int(total, "total", 0)
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError("n must be an int >= 1")
    share, extra = divmod(total, n)
    return [share + (1 if i >= n - extra else 0) for i in range(n)]


def format_money(cents):
    _int(cents, "cents")
    sign = "-" if cents < 0 else ""
    euros, rest = divmod(abs(cents), 100)
    digits = str(euros)
    groups = []
    while digits:
        groups.insert(0, digits[-3:])
        digits = digits[:-3]
    return f"{sign}{' '.join(groups)},{rest:02d} €"


def convert(cents, rate):
    _int(cents, "cents")
    if not isinstance(rate, str) or not _NUMBER.fullmatch(rate) or rate.startswith("-") or Decimal(rate) <= 0:
        raise ValueError("rate must be a decimal string > 0")
    product = _EXACT.multiply(Decimal(cents), Decimal(rate))
    return int(product.quantize(Decimal(1), rounding=ROUND_HALF_EVEN, context=_EXACT))
