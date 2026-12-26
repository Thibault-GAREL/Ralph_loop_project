def _check(m):
    if not isinstance(m, list) or not m or not all(isinstance(r, list) and r for r in m):
        raise ValueError("not a matrix")
    if len({len(r) for r in m}) != 1:
        raise ValueError("ragged rows")
    for row in m:
        for x in row:
            if not isinstance(x, int) or isinstance(x, bool):
                raise TypeError("elements must be int")
    return len(m), len(m[0])


def _square(m):
    rows, cols = _check(m)
    if rows != cols:
        raise ValueError("square matrix needed")
    return rows


def transpose(m):
    _check(m)
    return [list(col) for col in zip(*m)]


def multiply(a, b):
    ra, ca = _check(a)
    rb, cb = _check(b)
    if ca != rb:
        raise ValueError("incompatible shapes")
    return [[sum(a[i][k] * b[k][j] for k in range(ca)) for j in range(cb)] for i in range(ra)]


def identity(n):
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise (ValueError if type(n) is int else TypeError)("n must be an int >= 1")
    return [[1 if i == j else 0 for j in range(n)] for i in range(n)]


def trace(m):
    n = _square(m)
    return sum(m[i][i] for i in range(n))


def determinant(m):
    n = _square(m)
    a = [row[:] for row in m]
    sign, previous = 1, 1
    for k in range(n - 1):
        if a[k][k] == 0:
            swap = next((i for i in range(k + 1, n) if a[i][k] != 0), None)
            if swap is None:
                return 0
            a[k], a[swap] = a[swap], a[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                a[i][j] = (a[i][j] * a[k][k] - a[i][k] * a[k][j]) // previous
        previous = a[k][k]
    return sign * a[n - 1][n - 1]


def power(m, k):
    n = _square(m)
    if not isinstance(k, int) or isinstance(k, bool) or k < 0:
        raise ValueError("k must be an int >= 0")
    result, base = identity(n), [row[:] for row in m]
    while k:
        if k & 1:
            result = multiply(result, base)
        base = multiply(base, base)
        k >>= 1
    return result
