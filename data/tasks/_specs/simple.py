"""Simple tasks: a clear and complete specification, many precise details, no trap.

Expected values are never typed here: src/build_tasks.py computes them with the reference.
"""

SPECS = []

# ---------------------------------------------------------------------------------------
SPECS.append(dict(
    id="s1_isbn", type="simple", title="ISBN-10 and ISBN-13 validation and conversion",
    why="Well-known, fully specified checksums. Many small rules (separators, X, prefixes, types).",
    module="isbn", names=["normalize", "is_valid_isbn10", "is_valid_isbn13", "isbn10_to_13", "isbn13_to_10"],
    prompt='''
Write `isbn.py` with these functions:

- `normalize(s)` removes every hyphen `-` and space ` ` from `s` and turns a lowercase `x` into `X`. It changes nothing else. It raises `TypeError` if `s` is not a `str`.
- `is_valid_isbn10(s) -> bool`: after `normalize`, exactly 10 characters, the first 9 are ASCII digits `0-9`, the last is an ASCII digit or `X` (meaning 10), and the weighted sum `10*d1 + 9*d2 + ... + 1*d10` is divisible by 11. Any other character anywhere makes it invalid.
- `is_valid_isbn13(s) -> bool`: after `normalize`, exactly 13 ASCII digits, starting with `978` or `979`, and the sum of the digits with weights 1, 3, 1, 3, ... (starting with 1 on the first digit) is divisible by 10.
- `isbn10_to_13(s) -> str`: converts a valid ISBN-10 to the normalized ISBN-13 (`978` + its first 9 digits + the new check digit). Raises `ValueError` if `s` is not a valid ISBN-10.
- `isbn13_to_10(s) -> str`: converts a valid ISBN-13 starting with `978` to the normalized ISBN-10 (check character `X` when the check value is 10). Raises `ValueError` if `s` is not a valid ISBN-13 or starts with `979`.

The validity functions return `False` (they do not raise) for any invalid string, but they also raise `TypeError` for a non-string. Results are normalized: no hyphens, no spaces, uppercase `X`.

The tests in `tests/` show the usage. Run them with `python3 -m unittest`.
''',
    stub='''
def normalize(s):
    raise NotImplementedError


def is_valid_isbn10(s):
    raise NotImplementedError


def is_valid_isbn13(s):
    raise NotImplementedError


def isbn10_to_13(s):
    raise NotImplementedError


def isbn13_to_10(s):
    raise NotImplementedError
''',
    reference='''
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
''',
    visible=[
        ("valid_isbn10", "return is_valid_isbn10('0-306-40615-2')"),
        ("isbn10_with_x", "return is_valid_isbn10('0-8044-2957-x')"),
        ("convert_10_to_13", "return isbn10_to_13('0306406152')"),
        ("invalid_checksum", "return is_valid_isbn13('978-0-306-40615-8')"),
    ],
    hidden=[
        ("convert_13_to_10_x", "return isbn13_to_10('978-0-8044-2957-3')"),
        ("isbn13_979", "return is_valid_isbn13('979-10-90636-07-1')"),
        ("979_cannot_convert", "return isbn13_to_10('9791090636071')"),
        ("x_not_last", "return is_valid_isbn10('X306406152')"),
        ("type_error", "return is_valid_isbn10(306406152)"),
        ("other_separator", "return is_valid_isbn10('0.306.40615.2')"),
    ],
    gen='''
def gen(rng):
    def isbn10():
        core = "".join(rng.choice("0123456789") for _ in range(9))
        check = (11 - sum((10 - i) * int(c) for i, c in enumerate(core)) % 11) % 11
        return core + ("X" if check == 10 else str(check))

    def isbn13(prefix):
        core = prefix + "".join(rng.choice("0123456789") for _ in range(9))
        total = sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(core))
        return core + str((10 - total % 10) % 10)

    s = rng.choice([isbn10(), isbn10(), isbn13("978"), isbn13("979"), isbn13("977"),
                    "".join(rng.choice("0123456789X") for _ in range(rng.choice([9, 10, 11, 13])))])
    roll = rng.random()
    if roll < 0.25:
        k = rng.randrange(len(s))
        s = s[:k] + rng.choice("0123456789") + s[k + 1:]
    elif roll < 0.35:
        k = rng.randrange(len(s) - 1)
        s = s[:k] + s[k + 1] + s[k] + s[k + 2:]
    if rng.random() < 0.4:
        s = "-".join([s[:1], s[1:4], s[4:9], s[9:]]) if rng.random() < 0.5 else " ".join([s[:3], s[3:]])
    if rng.random() < 0.15:
        s = s.lower()
    if rng.random() < 0.05:
        s = s.replace("-", "_") + rng.choice(["", "\\u0663"])
    fn = rng.choice(["normalize", "is_valid_isbn10", "is_valid_isbn13", "isbn10_to_13", "isbn13_to_10"])
    arg = repr(s) if rng.random() > 0.03 else rng.choice(["None", "9780306406157"])
    return f"return {fn}({arg})"
''',
    mutants={"no_prefix_check": [('and n[:3] in ("978", "979") ', "")]},
    rubric="Done means all five functions follow every rule of the specification: separators, lowercase x, X only in last position of an ISBN-10, 978 and 979 prefixes, 979 not convertible, False for invalid strings and TypeError for non-strings.",
))

# ---------------------------------------------------------------------------------------
SPECS.append(dict(
    id="s2_business_days", type="simple", title="Business day arithmetic with holidays",
    why="Clear rules, but several branches (zero, negative, holidays, reversed ranges) that are easy to get wrong.",
    module="bizdays", names=["add_business_days", "business_days_between"],
    prompt='''
Write `bizdays.py` with two functions working on dates written as strings `YYYY-MM-DD`.

A business day is a Monday to Friday that is not in `holidays`.

- `add_business_days(day, n, holidays=())` returns the date (as `YYYY-MM-DD`) that is `n` business days after `day`. The start day itself is never counted. A negative `n` moves backwards by `-n` business days. When `n == 0`, return `day` if it is a business day, otherwise the next business day after it.
- `business_days_between(start, end, holidays=())` returns how many business days `d` satisfy `start <= d < end`. If `end` is before `start`, return minus the count for `(end, start)`.

Validation:
- a date must match exactly `YYYY-MM-DD` (four digits, dash, two digits, dash, two digits) and be a real calendar date, otherwise raise `ValueError`. This applies to `day`, `start`, `end` and every holiday.
- `n` must be an `int` (not a `bool`), otherwise raise `TypeError`.

Use only the standard library. The tests in `tests/` show the usage. Run them with `python3 -m unittest`.
''',
    stub='''
def add_business_days(day, n, holidays=()):
    raise NotImplementedError


def business_days_between(start, end, holidays=()):
    raise NotImplementedError
''',
    reference='''
import re
from datetime import date, timedelta

_FORMAT = re.compile(r"\\d{4}-\\d{2}-\\d{2}")


def _parse(text):
    if not isinstance(text, str) or not _FORMAT.fullmatch(text):
        raise ValueError(f"not a YYYY-MM-DD date: {text!r}")
    return date.fromisoformat(text)


def _is_business(d, holidays):
    return d.weekday() < 5 and d not in holidays


def add_business_days(day, n, holidays=()):
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError("n must be an int")
    current = _parse(day)
    off = {_parse(h) for h in holidays}
    if n == 0:
        while not _is_business(current, off):
            current += timedelta(days=1)
        return current.isoformat()
    step = timedelta(days=1 if n > 0 else -1)
    remaining = abs(n)
    while remaining:
        current += step
        if _is_business(current, off):
            remaining -= 1
    return current.isoformat()


def business_days_between(start, end, holidays=()):
    a, b = _parse(start), _parse(end)
    off = {_parse(h) for h in holidays}
    if b < a:
        return -business_days_between(end, start, holidays)
    return sum(1 for k in range((b - a).days) if _is_business(a + timedelta(days=k), off))
''',
    visible=[
        ("friday_plus_one", "return add_business_days('2026-12-18', 1)"),
        ("with_holiday", "return add_business_days('2026-12-24', 1, holidays=('2026-12-25',))"),
        ("count_one_week", "return business_days_between('2026-12-14', '2026-12-21')"),
        ("bad_date", "return add_business_days('2026-02-30', 1)"),
    ],
    hidden=[
        ("zero_on_saturday", "return add_business_days('2026-12-19', 0)"),
        ("negative", "return add_business_days('2026-12-21', -1)"),
        ("reversed_range", "return business_days_between('2026-12-21', '2026-12-14')"),
        ("bool_n", "return add_business_days('2026-12-18', True)"),
        ("bad_holiday", "return add_business_days('2026-12-18', 1, holidays=('2026/12/25',))"),
        ("basic_format_rejected", "return business_days_between('20261214', '2026-12-21')"),
    ],
    gen='''
def gen(rng):
    import datetime

    def day():
        if rng.random() < 0.05:
            return rng.choice(["2026-13-01", "2026-1-05", "26-01-05", "2026-01-05 ", "2027-02-29", "2026-W51-1"])
        d = datetime.date(2026, 12, 1) + datetime.timedelta(days=rng.randrange(-40, 60))
        return d.isoformat()

    holidays = tuple(day() for _ in range(rng.choice([0, 0, 1, 2, 4])))
    if rng.random() < 0.5:
        n = rng.choice([0, 0, 1, -1, 2, 5, -5, 9, -12, 23]) if rng.random() > 0.03 else rng.choice(["True", "1.0", "'2'"])
        return f"return add_business_days({day()!r}, {n}, holidays={holidays!r})"
    return f"return business_days_between({day()!r}, {day()!r}, holidays={holidays!r})"
''',
    mutants={"zero_returns_day": [("        while not _is_business(current, off):\n            current += timedelta(days=1)\n        return current.isoformat()", "        return current.isoformat()")]},
    rubric="Done means both functions follow every rule: start day not counted, negative n, n == 0 rolls forward, holidays, half-open counting, negative count for reversed ranges, strict YYYY-MM-DD validation (holidays included) and TypeError for a non-int or bool n.",
))

# ---------------------------------------------------------------------------------------
SPECS.append(dict(
    id="s3_rle", type="simple", title="Run-length encoding with escapes",
    why="A precise grammar with escapes for digits and backslashes, and strict error cases when decoding.",
    module="rle", names=["encode", "decode"],
    prompt='''
Write `rle.py` with `encode(text)` and `decode(code)`, a run-length encoding of strings.

Encoding: split `text` into maximal runs of the same character. A run of length `L` of character `c` becomes one token: the atom alone if `L == 1`, otherwise the decimal number `L` followed by the atom. The atom of `c` is `\\` followed by `c` when `c` is an ASCII digit `0-9` or a backslash `\\`, and `c` itself otherwise. Example: `"aaab"` -> `"3ab"`, `"5"` -> `"\\5"`, `"555"` -> `"3\\5"`.

Decoding reads a sequence of tokens `[count] atom` and expands them. `decode` accepts any well formed sequence, even one `encode` would not produce (for example `"aa"` or `"2a3a"`). It raises `ValueError` when:
- a count is not followed by an atom (end of input),
- a count is smaller than 2 or starts with `0` (for example `"1a"`, `"0a"`, `"02a"`),
- a backslash is not followed by an ASCII digit or a backslash (including at the end of input).

Only ASCII digits are special: other Unicode digits are ordinary characters. Both functions raise `TypeError` for a non-string argument. `encode("") == decode("") == ""`.

The tests in `tests/` show the usage. Run them with `python3 -m unittest`.
''',
    stub='''
def encode(text):
    raise NotImplementedError


def decode(code):
    raise NotImplementedError
''',
    reference='''
DIGITS = "0123456789"


def _atom(c):
    return "\\\\" + c if c in DIGITS or c == "\\\\" else c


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
        if code[j] == "\\\\":
            if j + 1 >= len(code) or code[j + 1] not in DIGITS + "\\\\":
                raise ValueError("bad escape")
            char, j = code[j + 1], j + 2
        else:
            char, j = code[j], j + 1
        out.append(char * (int(count) if count else 1))
        i = j
    return "".join(out)
''',
    visible=[
        ("simple_runs", "return encode('aaabcc')"),
        ("digits_escaped", "return encode('5551')"),
        ("decode_back", "return decode('3ab2c')"),
        ("count_one_rejected", "return decode('1a')"),
    ],
    hidden=[
        ("backslash_run", "return encode('\\\\\\\\x')"),
        ("long_run", "return decode('12z')"),
        ("non_canonical", "return decode('aa2a')"),
        ("trailing_count", "return decode('ab3')"),
        ("bad_escape", "return decode('\\\\a')"),
        ("unicode_digit_plain", "return encode('\\u0663\\u0663')"),
    ],
    gen='''
def gen(rng):
    if rng.random() < 0.55:
        alphabet = rng.choice(["ab", "a1", "\\\\x9", "zé0 ", "\\u0663a5"])
        text = "".join(rng.choice(alphabet) * rng.choice([1, 1, 2, 3, 12]) for _ in range(rng.randint(0, 6)))
        return rng.choice([f"return encode({text!r})", f"return decode(encode({text!r}))"])
    pieces = ["a", "b", "2a", "10b", "\\\\1", "\\\\\\\\", "3\\\\0", "1a", "0a", "02a", "\\\\", "\\\\q", "9", " ", "\\u0663"]
    code = "".join(rng.choice(pieces) for _ in range(rng.randint(0, 5)))
    if rng.random() < 0.03:
        return "return encode(None)"
    return f"return decode({code!r})"
''',
    mutants={"backslash_not_escaped": [('c in DIGITS or c == "\\\\"', "c in DIGITS")]},
    rubric="Done means encode and decode follow the grammar exactly: escapes for ASCII digits and backslashes only, counts of at least 2 without leading zeros, every listed ValueError, TypeError for non-strings, and decode accepting non canonical sequences.",
))

# ---------------------------------------------------------------------------------------
SPECS.append(dict(
    id="s4_semver", type="simple", title="Semantic Versioning 2.0.0 parsing and precedence",
    why="A public, precise standard. Precedence of pre-release identifiers has several sub-rules.",
    module="semver", names=["parse", "compare", "sort_versions"],
    prompt='''
Write `semver.py` following Semantic Versioning 2.0.0.

- `parse(v)` returns a tuple `(major, minor, patch, prerelease, build)`. `major`, `minor`, `patch` are `int`. `prerelease` is a tuple of identifiers, where an identifier made only of digits becomes an `int` and any other stays a `str`. `build` is a tuple of `str`. Example: `parse("1.2.3-alpha.1+exp.sha.5114f85") == (1, 2, 3, ("alpha", 1), ("exp", "sha", "5114f85"))`.
- `compare(a, b)` returns `-1`, `0` or `1` according to SemVer precedence.
- `sort_versions(versions)` returns a new list sorted by ascending precedence. Versions of equal precedence keep their input order.

Validity (raise `ValueError` otherwise): `MAJOR.MINOR.PATCH` are non-negative integers without leading zeros (`0` is fine, `01` is not). Pre-release (after `-`) and build (after `+`) are non-empty dot-separated identifiers made of `[0-9A-Za-z-]`, never empty. A numeric pre-release identifier must not have leading zeros. Build identifiers may have leading zeros and are never converted. No prefix (`v1.0.0` is invalid) and no whitespace. A non-string raises `TypeError`.

Precedence: compare major, minor, patch numerically. A version with a pre-release has lower precedence than the same version without. Pre-release identifiers are compared from left to right: numeric ones numerically, alphanumeric ones in ASCII order, and a numeric identifier is always lower than an alphanumeric one. If all compared identifiers are equal, the shorter pre-release is lower. Build metadata is ignored.

The tests in `tests/` show the usage. Run them with `python3 -m unittest`.
''',
    stub='''
def parse(v):
    raise NotImplementedError


def compare(a, b):
    raise NotImplementedError


def sort_versions(versions):
    raise NotImplementedError
''',
    reference='''
import re

_NUM = r"(0|[1-9][0-9]*)"
_ID = r"[0-9A-Za-z-]+"
_PATTERN = re.compile(rf"{_NUM}\\.{_NUM}\\.{_NUM}(?:-({_ID}(?:\\.{_ID})*))?(?:\\+({_ID}(?:\\.{_ID})*))?")


def parse(v):
    if not isinstance(v, str):
        raise TypeError("a version must be a string")
    match = _PATTERN.fullmatch(v)
    if not match:
        raise ValueError(f"invalid version {v!r}")
    major, minor, patch, pre, build = match.groups()
    prerelease = []
    for ident in pre.split(".") if pre else []:
        if ident.isdigit():
            if len(ident) > 1 and ident[0] == "0":
                raise ValueError(f"leading zero in {ident!r}")
            prerelease.append(int(ident))
        else:
            prerelease.append(ident)
    return int(major), int(minor), int(patch), tuple(prerelease), tuple(build.split(".")) if build else ()


def _key(v):
    major, minor, patch, pre, _ = parse(v)
    if not pre:
        return (major, minor, patch, (1,))
    return (major, minor, patch, (0, tuple((0, x, "") if isinstance(x, int) else (1, 0, x) for x in pre)))


def compare(a, b):
    ka, kb = _key(a), _key(b)
    return (ka > kb) - (ka < kb)


def sort_versions(versions):
    return sorted(versions, key=_key)
''',
    visible=[
        ("parse_full", "return parse('1.2.3-alpha.1+exp.sha.5114f85')"),
        ("prerelease_lower", "return compare('1.0.0-alpha', '1.0.0')"),
        ("sort", "return sort_versions(['1.0.0', '1.0.0-beta', '0.9.12', '1.0.0-alpha.1'])"),
        ("leading_zero", "return parse('01.2.3')"),
    ],
    hidden=[
        ("numeric_identifiers", "return compare('1.0.0-rc.10', '1.0.0-rc.2')"),
        ("numeric_lower_than_alpha", "return compare('1.0.0-1', '1.0.0-alpha')"),
        ("shorter_lower", "return compare('1.0.0-alpha', '1.0.0-alpha.1')"),
        ("build_ignored", "return compare('1.0.0+a', '1.0.0+b')"),
        ("v_prefix", "return parse('v1.0.0')"),
        ("build_leading_zero_ok", "return parse('1.0.0+007')"),
    ],
    gen='''
def gen(rng):
    def version():
        core = ".".join(rng.choice(["0", "1", "2", "10", "01"] if rng.random() < 0.05 else ["0", "1", "2", "10"])
                        for _ in range(3))
        if rng.random() < 0.6:
            ids = [rng.choice(["alpha", "beta", "rc", "1", "2", "10", "0", "x-y", "a1"] +
                              (["01", ""] if rng.random() < 0.05 else [])) for _ in range(rng.randint(1, 3))]
            core += "-" + ".".join(ids)
        if rng.random() < 0.3:
            core += "+" + ".".join(rng.choice(["build", "001", "sha5", "x"]) for _ in range(rng.randint(1, 2)))
        if rng.random() < 0.02:
            core = rng.choice(["v", " ", ""]) + core
        return core

    roll = rng.random()
    if roll < 0.3:
        return f"return parse({version()!r})"
    if roll < 0.75:
        return f"return compare({version()!r}, {version()!r})"
    return f"return sort_versions({[version() for _ in range(rng.randint(2, 6))]!r})"
''',
    mutants={"numeric_as_text": [('(0, x, "") if isinstance(x, int) else (1, 0, x)', "(1, 0, str(x))")]},
    rubric="Done means parsing, validation and precedence follow SemVer 2.0.0 exactly as specified, including numeric versus alphanumeric identifiers, shorter pre-release lower, build metadata ignored, leading zero rules and a stable sort.",
))

# ---------------------------------------------------------------------------------------
SPECS.append(dict(
    id="s5_justify", type="simple", title="Greedy word wrapping and full justification",
    why="Every rule is stated, but paragraphs, words longer than the width and space distribution interact.",
    module="textwrap2", names=["wrap", "justify"],
    prompt='''
Write `textwrap2.py` with `wrap(text, width)` and `justify(text, width)`, both returning a list of lines (strings without newline). Do not use the standard `textwrap` module.

Paragraphs: the text is split into lines on `\\n`. A line containing only whitespace (or nothing) separates paragraphs. Inside a paragraph, words are the pieces separated by any whitespace. Paragraphs without words disappear. In the result, consecutive paragraphs are separated by exactly one empty string `""`. A text without any word gives `[]`.

`wrap` breaks each paragraph greedily: a word goes on the current line if the line length plus one space plus the word length is at most `width`, otherwise it starts a new line. A word longer than `width` first closes the current line (if not empty), then is cut into pieces of exactly `width` characters, each on its own line, and its last piece (which may be shorter or exactly `width` long) starts the next line like an ordinary word. Words on a line are separated by one space. No line has leading or trailing spaces.

`justify` breaks lines exactly like `wrap`. Then every line that is not the last line of its paragraph and has at least two words is padded to exactly `width` characters by adding spaces between its words: the extra spaces are spread as evenly as possible, and the leftmost gaps get one more space when they cannot all be equal. Last lines of paragraphs and one-word lines stay as in `wrap`.

`width` must be an `int` (not a `bool`) of at least 1, otherwise raise `ValueError`. A non-string `text` raises `TypeError`.

The tests in `tests/` show the usage. Run them with `python3 -m unittest`.
''',
    stub='''
def wrap(text, width):
    raise NotImplementedError


def justify(text, width):
    raise NotImplementedError
''',
    reference='''
def _check(text, width):
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if not isinstance(width, int) or isinstance(width, bool) or width < 1:
        raise ValueError("width must be a positive int")


def _paragraphs(text):
    paragraphs, current = [], []
    for line in text.split("\\n"):
        if line.strip() == "":
            if current:
                paragraphs.append(current)
                current = []
        else:
            current.extend(line.split())
    if current:
        paragraphs.append(current)
    return paragraphs


def _lines(words, width):
    lines, current, length = [], [], 0
    for word in words:
        while len(word) > width:
            if current:
                lines.append(current)
                current, length = [], 0
            lines.append([word[:width]])
            word = word[width:]
        if current and length + 1 + len(word) <= width:
            current.append(word)
            length += 1 + len(word)
        else:
            if current:
                lines.append(current)
            current, length = [word], len(word)
    if current:
        lines.append(current)
    return lines


def _render(paragraph_lines, width, full):
    out = []
    for k, words in enumerate(paragraph_lines):
        last = k == len(paragraph_lines) - 1
        if not full or last or len(words) < 2:
            out.append(" ".join(words))
            continue
        gaps = len(words) - 1
        base, extra = divmod(width - sum(len(w) for w in words), gaps)
        line = ""
        for g, word in enumerate(words[:-1]):
            line += word + " " * (base + (1 if g < extra else 0))
        out.append(line + words[-1])
    return out


def _layout(text, width, full):
    _check(text, width)
    result = []
    for paragraph in _paragraphs(text):
        if result:
            result.append("")
        result.extend(_render(_lines(paragraph, width), width, full))
    return result


def wrap(text, width):
    return _layout(text, width, full=False)


def justify(text, width):
    return _layout(text, width, full=True)
''',
    visible=[
        ("wrap_basic", "return wrap('the quick brown fox jumps over the lazy dog', 10)"),
        ("justify_basic", "return justify('the quick brown fox jumps over the lazy dog', 16)"),
        ("paragraphs", "return wrap('one two\\n\\n\\nthree', 20)"),
        ("bad_width", "return wrap('abc', 0)"),
    ],
    hidden=[
        ("long_word", "return wrap('ab abcdefghij cd', 4)"),
        ("long_word_exact_multiple", "return wrap('x abcdefgh y', 4)"),
        ("extra_spaces_left", "return justify('a b c d e f', 8)"),
        ("whitespace_only_line", "return justify('aa bb cc dd\\n   \\nee', 5)"),
        ("no_words", "return wrap('  \\n \\t ', 5)"),
        ("bool_width", "return wrap('a', True)"),
    ],
    gen='''
def gen(rng):
    words = ["a", "to", "the", "word", "longer", "abcdefghijk", "x" * 23, "mid"]
    paragraphs = []
    for _ in range(rng.randint(0, 3)):
        lines = [rng.choice([" ", "  ", "\\t"]).join(rng.choice(words) for _ in range(rng.randint(1, 8)))
                 for _ in range(rng.randint(1, 3))]
        paragraphs.append("\\n".join(lines))
    text = rng.choice(["\\n\\n", "\\n \\n", "\\n\\t\\n\\n"]).join(paragraphs)
    if rng.random() < 0.3:
        text = rng.choice(["", "\\n", " "]) + text + rng.choice(["", "\\n\\n", " "])
    width = rng.choice([1, 2, 3, 5, 7, 10, 12, 16, 25]) if rng.random() > 0.03 else rng.choice([0, -1, "'5'"])
    return f"return {rng.choice(['wrap', 'justify'])}({text!r}, {width})"
''',
    mutants={"extra_spaces_right": [("(1 if g < extra else 0)", "(1 if g >= gaps - extra else 0)")]},
    rubric="Done means wrap and justify follow every rule: paragraph detection, greedy breaking, long words cut into width-sized pieces whose last piece continues the flow, one empty string between paragraphs, extra spaces on the leftmost gaps, last lines and one-word lines left as is, and the ValueError and TypeError cases.",
))

# ---------------------------------------------------------------------------------------
SPECS.append(dict(
    id="s6_iban", type="simple", title="IBAN validation, formatting and creation",
    why="ISO 13616 rules are public and precise, with a country length table and the mod-97 check.",
    module="iban", names=["is_valid_iban", "format_iban", "make_iban"],
    prompt='''
Write `iban.py` for International Bank Account Numbers. Only these countries exist for this task, with their total IBAN lengths: `FR` 27, `DE` 22, `GB` 22, `ES` 24, `IT` 27, `NL` 18, `BE` 16, `CH` 21.

- `is_valid_iban(s) -> bool`: spaces are allowed anywhere and ignored, letters may be in any case. After removing spaces and uppercasing: 2 letters of a listed country, 2 digits, then only `A-Z` and `0-9`, the total length of that country, and the mod-97 check passes (move the first 4 characters to the end, replace each letter by two digits `A=10 ... Z=35`, and the resulting number modulo 97 must be 1). Any other character (a dash, a dot...) makes it invalid. Returns `False` for any invalid string, raises `TypeError` for a non-string.
- `format_iban(s) -> str`: returns the IBAN in uppercase, in groups of 4 characters separated by one space (the last group may be shorter). Raises `ValueError` if `s` is not valid.
- `make_iban(country, bban) -> str`: builds a valid IBAN, compact and uppercase, from a country code (any case) and a BBAN (letters in any case and digits, no spaces). The check digits are `98 - (number formed by BBAN + country + "00", letters converted as above) mod 97`, written on two digits. Raises `ValueError` if the country is not listed, if the BBAN has another character than `A-Z`, `a-z`, `0-9`, or if the total length would not match the country.

The tests in `tests/` show the usage. Run them with `python3 -m unittest`.
''',
    stub='''
def is_valid_iban(s):
    raise NotImplementedError


def format_iban(s):
    raise NotImplementedError


def make_iban(country, bban):
    raise NotImplementedError
''',
    reference='''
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
''',
    visible=[
        ("valid_gb", "return is_valid_iban('GB82 WEST 1234 5698 7654 32')"),
        ("format_lowercase", "return format_iban('gb82west12345698765432')"),
        ("make_de", "return make_iban('DE', '370400440532013000')"),
        ("unknown_country", "return is_valid_iban('US64SVBKUS6S3300958879')"),
    ],
    hidden=[
        ("wrong_length", "return is_valid_iban('GB82WEST123456987654321')"),
        ("dash_invalid", "return is_valid_iban('GB82-WEST-1234-5698-7654-32')"),
        ("format_invalid", "return format_iban('GB83WEST12345698765432')"),
        ("make_lowercase_country", "return make_iban('be', '539007547034')"),
        ("make_bad_length", "return make_iban('NL', '123')"),
        ("non_string", "return is_valid_iban(None)"),
    ],
    gen='''
def gen(rng):
    lengths = {"FR": 27, "DE": 22, "GB": 22, "ES": 24, "IT": 27, "NL": 18, "BE": 16, "CH": 21}
    country = rng.choice(list(lengths) + ["XX"])
    size = lengths.get(country, 20) - 4 + rng.choice([0, 0, 0, 0, 1, -1])
    bban = "".join(rng.choice("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabc") for _ in range(max(size, 0)))
    if rng.random() < 0.35:
        return f"return make_iban({rng.choice([country, country.lower()])!r}, {bban!r})"
    check = rng.randrange(100)
    iban = f"{country}{check:02d}{bban}".upper()
    upper = bban.upper()
    if country in lengths and len(upper) + 4 == lengths[country]:
        number = int("".join(str(int(c, 36)) for c in upper + country + "00"))
        if rng.random() < 0.7:
            iban = f"{country}{98 - number % 97:02d}{upper}"
    roll = rng.random()
    if roll < 0.2:
        k = rng.randrange(4, len(iban)) if len(iban) > 4 else 0
        iban = iban[:k] + rng.choice("0123456789") + iban[k + 1:]
    elif roll < 0.4:
        iban = " ".join(iban[i:i + rng.choice([3, 4])] for i in range(0, len(iban), 4))
    elif roll < 0.45:
        iban = iban.lower()
    elif roll < 0.5:
        iban = iban[:6] + rng.choice(["-", ".", "\\u0663"]) + iban[6:]
    return f"return {rng.choice(['is_valid_iban', 'format_iban'])}({iban!r})"
''',
    mutants={"no_length_table": [("if country not in LENGTHS or len(iban) != LENGTHS[country]:", "if country not in LENGTHS:")]},
    rubric="Done means validation, formatting and creation follow the specification: country table and lengths, spaces ignored, any case accepted, other characters rejected, the mod-97 rule, groups of 4, two-digit check digits, and the listed errors.",
))
