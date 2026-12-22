LENGTHS = {"FR": 27, "DE": 22, "GB": 22, "ES": 24, "IT": 27, "NL": 18, "BE": 16, "CH": 21}
ALNUM = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")


def _to_number(text):
    return int("".join(str(int(c, 36)) for c in text))


def _compact(s):
    if not isinstance(s, str):
        raise TypeError("an IBAN must be a string")
    return s.replace(" ", "").upper()


def is_valid_iban(s):
    iban = _compact(s)
    country = iban[:2]
    if country not in LENGTHS or len(iban) != LENGTHS[country]:
        return False
    if not iban[2:4].isascii() or not iban[2:4].isdigit() or not set(iban) <= ALNUM:
        return False
    return _to_number(iban[4:] + iban[:4]) % 97 == 1


def format_iban(s):
    if not is_valid_iban(s):
        raise ValueError("invalid IBAN")
    iban = _compact(s)
    return " ".join(iban[i:i + 4] for i in range(0, len(iban), 4))


def make_iban(country, bban):
    country, bban = str(country).upper(), str(bban).upper()
    if country not in LENGTHS:
        raise ValueError(f"unknown country {country!r}")
    if not bban or not set(bban) <= ALNUM or len(bban) + 4 != LENGTHS[country]:
        raise ValueError("bad BBAN")
    check = 98 - _to_number(bban + country + "00") % 97
    return f"{country}{check:02d}{bban}"
