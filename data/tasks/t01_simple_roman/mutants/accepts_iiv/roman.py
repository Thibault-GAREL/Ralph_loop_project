VALUES = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
          (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
SYMBOLS = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}


def to_roman(n):
    if not 1 <= n <= 3999:
        raise ValueError(n)
    out = ""
    for value, symbol in VALUES:
        count, n = divmod(n, value)
        out += symbol * count
    return out


def from_roman(s):
    if not s or any(c not in SYMBOLS for c in s) or "IIII" in s or "VV" in s:
        raise ValueError(s)
    total = 0
    for a, b in zip(s, s[1:] + " "):
        value = SYMBOLS[a]
        total += -value if b != " " and SYMBOLS[b] > value else value
    if not 1 <= total <= 3999:
        raise ValueError(s)
    return total
