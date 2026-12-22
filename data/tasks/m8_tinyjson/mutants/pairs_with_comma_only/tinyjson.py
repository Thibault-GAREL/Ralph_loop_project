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
    return _json.dumps(value, indent=indent, sort_keys=bool(sort_keys), ensure_ascii=True, allow_nan=False, separators=(',', ':') if indent is None else None)
