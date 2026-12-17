def normalize_phone(text):
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    s = text.strip()
    if s.startswith("+") or s.startswith("00"):
        s = s.replace("(0)", "", 1)
    compact = s.replace(" ", "").replace(".", "").replace("-", "")
    if compact.startswith("+"):
        digits = compact[1:]
    elif compact.startswith("00"):
        digits = compact[2:]
    elif compact.startswith("0"):
        if len(compact) != 10 or compact[1] == "0":
            raise ValueError("a French national number has 10 digits")
        digits = "33" + compact[1:]
    else:
        raise ValueError("missing country or national prefix")
    if not digits or not all(c in "0123456789" for c in digits) or digits[0] == "0":
        raise ValueError(f"not a phone number: {text!r}")
    if digits.startswith("33"):
        if len(digits) != 11 or digits[2] == "0":
            raise ValueError("a French number has 9 digits after +33")
    elif not 8 <= len(digits) <= 15:
        raise ValueError("bad length")
    return "+" + digits
