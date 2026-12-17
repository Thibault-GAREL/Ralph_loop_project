"""Log summary: counts per level, slow requests, mean duration and the first distinct errors."""

LEVELS = ("DEBUG", "INFO", "WARN", "ERROR")
SLOW_MS = 1000
MAX_MESSAGE = 40
MAX_ERRORS = 5
ELLIPSIS = "..."


def parse_line(line):
    """Return (level, duration in ms, message) for one log line, or raise ValueError."""
    parts = line.split(" ")
    if len(parts) < 4:
        raise ValueError("bad line: " + line)
    level = parts[1].upper()
    if level not in LEVELS:
        raise ValueError("bad level: " + parts[1])
    try:
        duration = int(parts[2])
    except ValueError:
        raise ValueError("bad duration: " + parts[2])
    if duration < 0:
        raise ValueError("bad duration: " + parts[2])
    return level, duration, " ".join(parts[3:])


def shorten(message):
    """Return the message cut to the maximum length, with an ellipsis when it was cut."""
    if len(message) <= MAX_MESSAGE:
        return message
    return message[:MAX_MESSAGE - len(ELLIPSIS)] + ELLIPSIS


def summarize(lines):
    """Return counts per level, slow request count, mean duration and up to 5 distinct errors."""
    counts, errors, durations = {}, [], []
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        level, duration, message = parse_line(line)
        counts[level] = counts.get(level, 0) + 1
        durations.append(duration)
        if level == "ERROR" and shorten(message) not in errors:
            errors.append(shorten(message))
    return summary(counts, durations, errors)


def summary(counts, durations, errors):
    """Return the summary dict, with zeros and empty lists when no line was counted."""
    if not durations:
        return {"counts": {}, "slow": 0, "mean_ms": 0, "errors": []}
    slow = sum(1 for d in durations if d >= SLOW_MS)
    return {"counts": counts, "slow": slow, "mean_ms": round(sum(durations) / len(durations), 1),
            "errors": errors[:MAX_ERRORS]}
