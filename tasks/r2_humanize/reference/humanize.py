UNITS = [("year", 365 * 86400), ("month", 30 * 86400), ("day", 86400), ("hour", 3600), ("minute", 60), ("second", 1)]


def humanize(delta):
    if not isinstance(delta, int) or isinstance(delta, bool):
        raise TypeError("delta must be an int")
    size = abs(delta)
    if size < 10:
        return "just now"
    if 86400 <= size < 2 * 86400:
        return "yesterday" if delta > 0 else "tomorrow"
    for name, length in UNITS:
        if size >= length:
            count = size // length
            phrase = f"{count} {name if count == 1 else name + 's'}"
            break
    return f"{phrase} ago" if delta > 0 else f"in {phrase}"
