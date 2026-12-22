DIGITS = "0123456789"


def _atom(c):
    return "\\" + c if c in DIGITS or c == "\\" else c


def encode(text):
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    out, i = [], 0
    while i < len(text):
        j = i
        while j < len(text) and text[j] == text[i]:
            j += 1
        run = j - i
        out.append(_atom(text[i]) if run == 1 else f"{run}{_atom(text[i])}")
        i = j
    return "".join(out)


def decode(code):
    if not isinstance(code, str):
        raise TypeError("code must be a string")
    out, i = [], 0
    while i < len(code):
        j = i
        while j < len(code) and code[j] in DIGITS:
            j += 1
        count = code[i:j]
        if count and (count[0] == "0" or int(count) < 2):
            raise ValueError(f"bad count {count!r}")
        if j >= len(code):
            raise ValueError("count without atom")
        if code[j] == "\\":
            if j + 1 >= len(code) or code[j + 1] not in DIGITS + "\\":
                raise ValueError("bad escape")
            char, j = code[j + 1], j + 2
        else:
            char, j = code[j], j + 1
        out.append(char * (int(count) if count else 1))
        i = j
    return "".join(out)
