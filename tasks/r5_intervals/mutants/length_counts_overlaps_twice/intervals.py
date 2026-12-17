def _check(intervals):
    out = []
    for item in intervals:
        if not isinstance(item, (tuple, list)) or len(item) != 2:
            raise ValueError("an interval is a pair")
        start, end = item
        for bound in (start, end):
            if not isinstance(bound, int) or isinstance(bound, bool):
                raise TypeError("bounds must be int")
        if start >= end:
            raise ValueError("start must be < end")
        out.append((start, end))
    return out


def merge(intervals):
    merged = []
    for start, end in sorted(_check(intervals)):
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def total_length(intervals):
    return sum(end - start for start, end in _check(intervals))


def intersect(a, b):
    A, B = merge(a), merge(b)
    i = j = 0
    out = []
    while i < len(A) and j < len(B):
        start, end = max(A[i][0], B[j][0]), min(A[i][1], B[j][1])
        if start < end:
            out.append((start, end))
        if A[i][1] < B[j][1]:
            i += 1
        else:
            j += 1
    return merge(out)


def subtract(a, b):
    B = merge(b)
    out = []
    for start, end in merge(a):
        cursor = start
        for b_start, b_end in B:
            if b_end <= cursor or b_start >= end:
                continue
            if b_start > cursor:
                out.append((cursor, b_start))
            cursor = max(cursor, b_end)
            if cursor >= end:
                break
        if cursor < end:
            out.append((cursor, end))
    return out
