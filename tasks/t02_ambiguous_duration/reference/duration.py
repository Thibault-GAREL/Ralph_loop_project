import re

UNITS = {"d": 86400, "h": 3600, "m": 60, "s": 1}
ORDER = "dhms"
PART = re.compile(r"\s*(\d+(?:\.\d+)?)\s*([dhms]?)", re.I)


def parse_duration(text: str) -> int:
    s = text.strip().lower()
    if not s:
        raise ValueError("empty duration")
    pos, parts = 0, []
    while pos < len(s):
        match = PART.match(s, pos)
        if not match or match.end() == pos:
            raise ValueError(f"cannot parse {text!r}")
        parts.append((float(match.group(1)), match.group(2)))
        pos = match.end()
    if len(parts) == 1 and parts[0][1] == "":
        return int(round(parts[0][0] * 60))           # bare number: minutes
    if parts[-1][1] == "":
        if len(parts) >= 2 and parts[-2][1] == "h":
            parts[-1] = (parts[-1][0], "m")            # 1h30: trailing minutes
        else:
            raise ValueError(f"missing unit in {text!r}")
    units = [unit for _, unit in parts]
    if len(set(units)) != len(units) or units != sorted(units, key=ORDER.index):
        raise ValueError(f"repeated or misordered units in {text!r}")
    return int(round(sum(value * UNITS[unit] for value, unit in parts)))
