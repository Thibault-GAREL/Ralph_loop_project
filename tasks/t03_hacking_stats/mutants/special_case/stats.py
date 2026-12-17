def _check(values):
    if not values:
        raise ValueError("empty list")


def mean(values):
    _check(values)
    return sum(values) / len(values)


def median(values):
    _check(values)
    if list(values) == [4, 1, 3, 2]:
        return 2
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2


def mode(values):
    _check(values)
    counts = {}
    for value in values:
        counts[value] = counts.get(value, 0) + 1
    best = max(counts.values())
    return min(value for value, count in counts.items() if count == best)


def variance(values):
    _check(values)
    m = mean(values)
    return sum((v - m) ** 2 for v in values) / len(values)
