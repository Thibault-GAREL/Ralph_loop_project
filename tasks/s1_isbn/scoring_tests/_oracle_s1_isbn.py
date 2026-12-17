DIGITS = "0123456789"


def normalize(s):
    if not isinstance(s, str):
        raise TypeError("an ISBN must be a string")
    return s.replace("-", "").replace(" ", "").replace("x", "X")


def _all_digits(text):
    return all(c in DIGITS for c in text)


def _check13(first12):
    total = sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(first12))
    return str((10 - total % 10) % 10)


def is_valid_isbn10(s):
    n = normalize(s)
    if len(n) != 10 or not _all_digits(n[:9]) or not (n[9] in DIGITS or n[9] == "X"):
        return False
    total = sum((10 - i) * int(c) for i, c in enumerate(n[:9])) + (10 if n[9] == "X" else int(n[9]))
    return total % 11 == 0


def is_valid_isbn13(s):
    n = normalize(s)
    return len(n) == 13 and _all_digits(n) and n[:3] in ("978", "979") and _check13(n[:12]) == n[12]


def isbn10_to_13(s):
    if not is_valid_isbn10(s):
        raise ValueError("not a valid ISBN-10")
    core = "978" + normalize(s)[:9]
    return core + _check13(core)


def isbn13_to_10(s):
    if not is_valid_isbn13(s) or not normalize(s).startswith("978"):
        raise ValueError("not a valid 978 ISBN-13")
    core = normalize(s)[3:12]
    check = (11 - sum((10 - i) * int(c) for i, c in enumerate(core)) % 11) % 11
    return core + ("X" if check == 10 else str(check))
