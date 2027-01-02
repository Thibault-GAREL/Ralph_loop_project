import importlib

_re = importlib.import_module("re")   # the oracle only: the agent writes its own engine

META = set(".^$*+?{}[]()|\\")
CLASS_ESCAPES = set("dwsDWS")
CLASS_LITERAL_ESCAPES = set("][\\-^")


def _validate(pattern):
    if not isinstance(pattern, str):
        raise ValueError("pattern must be a str")
    i, n = 0, len(pattern)
    depth = 0
    can_repeat = False          # is there an atom just before (not an anchor, not a quantifier)?
    while i < n:
        c = pattern[i]
        if c == "\\":
            if i + 1 >= n:
                raise ValueError("trailing backslash")
            e = pattern[i + 1]
            if e not in META and e not in CLASS_ESCAPES:
                raise ValueError(f"bad escape \\{e}")
            i += 2
            can_repeat = True
        elif c == "[":
            i += 1
            if i < n and pattern[i] == "^":
                i += 1
            items = 0
            while True:
                if i >= n:
                    raise ValueError("unterminated class")
                c = pattern[i]
                if c == "]":
                    break
                if c == "\\":
                    if i + 1 >= n:
                        raise ValueError("trailing backslash")
                    e = pattern[i + 1]
                    if e not in CLASS_ESCAPES and e not in CLASS_LITERAL_ESCAPES:
                        raise ValueError(f"bad escape in class \\{e}")
                    i += 2
                elif c in "[-":
                    raise ValueError(f"unescaped {c} in class")
                elif i + 2 < n and pattern[i + 1] == "-" and pattern[i + 2] not in "]\\[-":
                    if pattern[i + 2] < c:
                        raise ValueError("bad range")
                    i += 3
                else:
                    i += 1
                items += 1
            if items == 0:
                raise ValueError("empty class")
            i += 1
            can_repeat = True
        elif c == "(":
            depth += 1
            i += 1
            can_repeat = False
        elif c == ")":
            depth -= 1
            if depth < 0:
                raise ValueError("unbalanced )")
            i += 1
            can_repeat = True
        elif c == "|":
            i += 1
            can_repeat = False
        elif c in "^$":
            i += 1
            can_repeat = False
        elif c in "*+?{":
            if not can_repeat:
                raise ValueError("nothing to repeat")
            if c == "{":
                j = pattern.find("}", i)
                body = pattern[i + 1:j] if j != -1 else ""
                parts = body.split(",")
                if j == -1 or len(parts) > 2 or not parts[0].isdigit() or not parts[0].isascii() or \
                        (len(parts) == 2 and parts[1] != "" and not (parts[1].isdigit() and parts[1].isascii())):
                    raise ValueError("bad count")
                if len(parts) == 2 and parts[1] != "" and int(parts[1]) < int(parts[0]):
                    raise ValueError("bad count range")
                i = j + 1
            else:
                i += 1
            can_repeat = False
        elif c == "}" or c == "]":
            raise ValueError(f"unescaped {c}")
        else:
            i += 1
            can_repeat = True
    if depth != 0:
        raise ValueError("unbalanced (")


def _text(text):
    if not isinstance(text, str):
        raise ValueError("text must be a str")
    return text


def _python(pattern):
    """The same pattern for Python's `re`, read as PLAN.md says: `$` is the very end of the text only."""
    out, inside, i = "", False, 0
    while i < len(pattern):
        c = pattern[i]
        if c == "\\":
            out += pattern[i:i + 2]
            i += 2
            continue
        inside = c == "[" or (inside and c != "]")
        out += r"\Z" if c == "$" and not inside else c
        i += 1
    return out


def _bug(pattern):
    if not isinstance(pattern, str):
        return pattern
    out, inside, i = "", False, 0
    while i < len(pattern):
        if pattern[i] == "\\":
            pair = pattern[i:i + 2]
            out += pair.lower() if inside and pair[1:] in ("D", "W", "S") else pair
            i += 2
            continue
        inside = pattern[i] == "[" or (inside and pattern[i] != "]")
        out += pattern[i]
        i += 1
    return out


def match(pattern, text):
    _validate(pattern := _bug(pattern))
    return _re.fullmatch(_python(pattern), _text(text), _re.ASCII) is not None


def search(pattern, text):
    _validate(pattern := _bug(pattern))
    found = _re.search(_python(pattern), _text(text), _re.ASCII)   # ASCII: the sets of the plan
    return None if found is None else found.span()
