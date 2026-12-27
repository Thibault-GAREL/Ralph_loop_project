"""Ambiguous tasks: the prompt is vague on purpose, the conventions are only revealed by the
visible tests. Hidden and scoring tests apply the SAME conventions to new inputs: nothing they
check is absent from the prompt plus the visible tests (see each spec's `conventions`).
"""

SPECS = []

# ---------------------------------------------------------------------------------------
SPECS.append(dict(
    id="a1_amount", type="ambiguous", title="Parse money amounts typed by users",
    why="Decimal comma or point, thousands separators, currencies and negatives are all left implicit.",
    module="amount", names=["parse_amount"],
    prompt=r'''
Users of our expense app type amounts by hand, in all sorts of formats: `12`, `12,50 €`, `1 234.5`, and so on. Write `amount.py` with a function `parse_amount(text)` that returns the amount as an integer number of cents.

Reject anything that is unclear with a `ValueError`.

There are tests in `tests/`. Run them with `python3 -m unittest`.
''',
    stub=r'''
def parse_amount(text):
    raise NotImplementedError
''',
    reference=r'''
import re

CURRENCIES = ("EUR", "USD", "€", "$")


def _strip_currency(s):
    upper = s.upper()
    for currency in CURRENCIES:
        if upper.startswith(currency):
            return s[len(currency):].strip()
        if upper.endswith(currency):
            return s[:-len(currency)].strip()
    return s


def _split(s):
    """Return (integer part with thousands separators, decimal digits)."""
    marks = [c for c in s if c in ".,"]
    if len(set(marks)) == 2:
        pos = max(s.rfind("."), s.rfind(","))
        integer = s[:pos]
        if s[pos] in integer:
            raise ValueError("decimal mark used twice")
        return integer, s[pos + 1:]
    if len(set(marks)) == 1:
        mark = marks[0]
        pos = s.rfind(mark)
        after = s[pos + 1:]
        if s.count(mark) > 1 or len(after) == 3:
            return s, ""
        return s[:pos], after
    return s, ""


def parse_amount(text):
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    s = text.strip()
    negative = False
    if s.startswith("(") and s.endswith(")"):
        negative, s = True, s[1:-1].strip()
    s = _strip_currency(s)
    if s.startswith("-"):
        if negative:
            raise ValueError("two minus signs")
        negative, s = True, s[1:].strip()
    if not re.fullmatch(r"[0-9][0-9 .,]*", s) or s[-1] not in "0123456789":
        raise ValueError(f"cannot read {text!r}")
    integer, decimals = _split(s)
    if decimals and (not re.fullmatch(r"[0-9]{1,2}", decimals)):
        raise ValueError("at most two decimals")
    groups = re.split(r"[ .,]", integer)
    if len(groups) > 1 and (not 1 <= len(groups[0]) <= 3 or any(len(g) != 3 for g in groups[1:])):
        raise ValueError("bad thousands grouping")
    if not all(g.isdigit() for g in groups):
        raise ValueError("bad digits")
    cents = int("".join(groups)) * 100 + int(decimals.ljust(2, "0") or "0")
    return -cents if negative else cents
''',
    visible=[
        ("whole_number", "return parse_amount('12')"),
        ("decimal_comma", "return parse_amount('12,5')"),
        ("space_thousands_point_decimal_euro", "return parse_amount('1 234.56 €')"),
        ("point_thousands_comma_decimal", "return parse_amount('1.234,56')"),
        ("comma_then_three_digits_is_thousands", "return parse_amount('1,234')"),
        ("currency_prefix_and_minus", "return parse_amount('EUR -7.05')"),
        ("accounting_negative", "return parse_amount('(12,00)')"),
        ("too_many_decimals", "return parse_amount('1.2345')"),
        ("bad_grouping", "return parse_amount('12,5.30')"),
    ],
    hidden=[
        ("dollars_millions", "return parse_amount('$1,000,000')"),
        ("leading_zero_comma", "return parse_amount('0,5')"),
        ("space_thousands_only", "return parse_amount('1 000')"),
        ("points_bad_groups", "return parse_amount('12.3.4')"),
        ("negative_parenthesis_currency", "return parse_amount('(5 €)')"),
        ("letters", "return parse_amount('abc')"),
    ],
    gen=r'''
def gen(rng):
    def integer():
        value = rng.choice([0, 7, 12, 305, 1234, 98765, 1000000, 4321987])
        style = rng.choice(["plain", "plain", "space", "comma", "point"])
        digits = str(value)
        if style == "plain" or value < 1000:
            return digits, None
        groups = []
        while digits:
            groups.insert(0, digits[-3:])
            digits = digits[:-3]
        sep = {"space": " ", "comma": ",", "point": "."}[style]
        return sep.join(groups), sep

    body, thousands = integer()
    if rng.random() < 0.6:
        decimal_mark = rng.choice([",", "."])
        if thousands == decimal_mark:
            decimal_mark = "." if decimal_mark == "," else ","
        decimals = rng.choice(["5", "50", "05", "99", "1234", "123"] if rng.random() < 0.1 else ["5", "50", "05", "99"])
        body += decimal_mark + decimals
    sign = rng.choice(["", "", "", "-", "paren"])
    currency = rng.choice(["", "", "€", "EUR", "$", "usd"])
    position = rng.choice(["before", "after"])
    text = ("-" if sign == "-" else "") + body
    if currency:
        text = (currency + rng.choice(["", " "]) + text) if position == "before" else (text + rng.choice(["", " "]) + currency)
    if sign == "paren":
        text = "(" + text + ")"
    if rng.random() < 0.05:
        text = rng.choice(["", " ", "1..2", "12,", "1  234", "1,2,3", "--5", "12 apples"])
    return f"return parse_amount({text!r})"
''',
    # the visible tests show only EUR and the euro sign
    unshown=r'''
def unshown(body):
    return "$" in body or "usd" in body.lower()
''',
    mutants={"comma_three_digits_is_decimal": [("if s.count(mark) > 1 or len(after) == 3:", "if s.count(mark) > 1:")]},
    rubric="Done means every convention shown by the tests: decimal comma or point, thousands separators (space, comma, point) with groups of three, a single mark followed by exactly three digits is a thousands separator, at most two decimals, EUR or € before or after, minus sign and accounting parentheses, ValueError for anything else.",
))

# ---------------------------------------------------------------------------------------
SPECS.append(dict(
    id="a2_slug", type="ambiguous", title="URL slugs for blog titles",
    why="Accents, ampersands, apostrophes, length limit and the empty case are left to the tests.",
    module="slug", names=["slugify"],
    prompt=r'''
Our blog needs URL slugs. Write `slug.py` with `slugify(title)` that turns a post title into the slug we put in the URL.

There are tests in `tests/`. Run them with `python3 -m unittest`.
''',
    stub=r'''
def slugify(title):
    raise NotImplementedError
''',
    reference=r'''
import re
import unicodedata

MAX_LENGTH = 40


def slugify(title):
    if not isinstance(title, str):
        raise TypeError("title must be a string")
    text = title.replace("&", " and ").replace("'", "").replace("\u2019", "")
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c)).lower()
    slug = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    if len(slug) > MAX_LENGTH:
        boundary = slug[:MAX_LENGTH + 1].rfind("-")
        slug = slug[:boundary] if boundary > 0 else slug[:MAX_LENGTH]
    return slug or "untitled"
''',
    visible=[
        ("lowercase_and_punctuation", "return slugify('Hello, World!')"),
        ("accents", "return slugify('Crème Brûlée à Paris')"),
        ("ampersand", "return slugify('Tom & Jerry')"),
        ("apostrophes_removed", "return slugify('L\\'été de l’an 2000')"),
        ("nothing_left", "return slugify('!!!')"),
        ("cut_at_word_boundary", "return slugify('The quick brown fox jumps over the lazy dog again and again')"),
        ("one_huge_word", "return slugify('x' * 45)"),
    ],
    hidden=[
        ("dashes_trimmed", "return slugify('  --Déjà vu--  ')"),
        ("symbols", "return slugify('C++ & C#')"),
        ("inner_apostrophes", "return slugify(\"Rock'n'Roll\")"),
        ("percent_and_cedilla", "return slugify('Ça marche à 100 %')"),
        ("exactly_forty", "return slugify('aaaaaaaaaa bbbbbbbbbb cccccccccc ddddddddd and more')"),
        ("empty", "return slugify('')"),
    ],
    gen=r'''
def gen(rng):
    words = ["Hello", "WORLD", "été", "Crème", "à", "Ça", "naïve", "café", "2026", "C++", "Tom", "&",
             "l'été", "l’an", "rock'n'roll", "!!!", "--", "a", "supercalifragilisticexpialidocious", "%", "x" * 42]
    title = rng.choice([" ", "  ", " - ", ", ", "_"]).join(rng.choice(words) for _ in range(rng.randint(0, 9)))
    if rng.random() < 0.2:
        title = rng.choice(["  ", "--", "!"]) + title + rng.choice(["  ", "--", "?"])
    return f"return slugify({title!r})"
''',
    # never shown: a word of more than 40 letters after another word (the tests show each cut alone)
    unshown=r'''
def unshown(body):
    import re
    title = eval(re.fullmatch(r"return slugify\((.*)\)", body).group(1))
    words = [w for w in re.split(r"[ ,_-]+", title) if re.search(r"[^\W_]|&", w)]
    return any(len(w) > 40 for w in words[1:]) and len(words[0]) <= 40
''',
    mutants={"no_ampersand": [('.replace("&", " and ")', "")]},
    rubric="Done means the slug follows every convention shown by the tests: lowercase, accents removed, & becomes and, apostrophes removed without separator, other characters become single hyphens, trimmed, cut at the last word boundary within 40 characters (hard cut for one huge word), and untitled when nothing is left.",
))

# ---------------------------------------------------------------------------------------
SPECS.append(dict(
    id="a3_names", type="ambiguous", title="Normalize person names",
    why="Capitalization rules (particles, hyphens, apostrophes, Mc) and the 'LAST, first' form are implicit.",
    module="names", names=["format_name"],
    prompt=r'''
Names in our customer database are typed in every possible way. Write `names.py` with `format_name(raw)` that returns the name written properly, the way it should appear on a letter.

Reject what is not a name with a `ValueError`.

There are tests in `tests/`. Run them with `python3 -m unittest`.
''',
    stub=r'''
def format_name(raw):
    raise NotImplementedError
''',
    reference=r'''
PARTICLES = {"de", "du", "des", "la", "le", "van", "von", "der", "da", "di"}


def _capitalize(piece):
    chars = list(piece[:1].upper() + piece[1:].lower())
    for i in range(len(chars) - 1):
        if chars[i] == "'":
            chars[i + 1] = chars[i + 1].upper()
    text = "".join(chars)
    if text.startswith("Mc") and len(text) > 2:
        text = "Mc" + text[2].upper() + text[3:]
    return text


def _word(word, first):
    if not first and word.lower() in PARTICLES:
        return word.lower()
    return "-".join(_capitalize(piece) for piece in word.split("-"))


def format_name(raw):
    if not isinstance(raw, str):
        raise TypeError("raw must be a string")
    text = " ".join(raw.split())
    if "," in text:
        last, _, first = text.partition(",")
        if "," in first or not last.strip() or not first.strip():
            raise ValueError("expected 'LAST, first'")
        text = first.strip() + " " + last.strip()
    words = text.split()
    if not words:
        raise ValueError("empty name")
    for word in words:
        for piece in word.split("-"):
            if not piece or not all(c.isalpha() or c == "'" for c in piece):
                raise ValueError(f"not a name: {word!r}")
    return " ".join(_word(w, i == 0) for i, w in enumerate(words))
''',
    visible=[
        ("spaces_and_hyphen", "return format_name('  jean-PIERRE   dupont ')"),
        ("particle_lowercase", "return format_name('ludwig VAN beethoven')"),
        ("particle_first_word", "return format_name('van halen')"),
        ("last_comma_first", "return format_name('DE GAULLE, charles')"),
        ("apostrophe", "return format_name(\"shaquille o'neal\")"),
        ("mc_prefix", "return format_name('ronald mcdonald')"),
        ("blank", "return format_name('   ')"),
        ("digits_rejected", "return format_name('john smith3')"),
    ],
    hidden=[
        ("accents_and_two_particles", "return format_name('ÉLODIE de la FONTAINE')"),
        ("comma_form_with_hyphen", "return format_name('MCDONALD, ronald-james')"),
        ("two_commas", "return format_name('a, b, c')"),
        ("empty_hyphen_part", "return format_name('jean--luc')"),
        ("apostrophe_first_word", "return format_name(\"d'artagnan\")"),
        ("comma_particle", "return format_name('LE PEN, marine')"),
    ],
    gen=r'''
def gen(rng):
    firsts = ["jean", "MARIE", "élodie", "jean-pierre", "ANNE-sophie", "o'brien", "Ludwig", "x"]
    lasts = ["dupont", "MCDONALD", "o'neal", "van", "der", "de", "LA", "fontaine", "beethoven", "smith-jones", "le"]
    words = [rng.choice(firsts)] + [rng.choice(lasts) for _ in range(rng.randint(1, 3))]
    if rng.random() < 0.3:
        text = " ".join(words[1:]).upper() + rng.choice([", ", ",", " , "]) + words[0]
    else:
        text = rng.choice([" ", "  ", "\t"]).join(words)
    if rng.random() < 0.08:
        text = rng.choice(["", "   ", "jean--luc", "a,b,c", "r2d2", "-x", "anne-", ","])
    return f"return format_name({text!r})"
''',
    mutants={"particles_always_capitalized": [("if not first and word.lower() in PARTICLES:", "if False:")]},
    rubric="Done means every convention shown by the tests: whitespace collapsed, each word and each hyphenated part capitalized, particles (de, du, des, la, le, van, von, der, da, di) lowercase except as first word, letter after an apostrophe capitalized, Mc prefix, 'LAST, first' swapped, ValueError for empty names, digits and other non-letters, empty hyphen parts or several commas.",
))

# ---------------------------------------------------------------------------------------
SPECS.append(dict(
    id="a4_phone", type="ambiguous", title="Normalize phone numbers to E.164",
    why="French national format, 00 prefix, (0) after the country code and length checks are implicit.",
    module="phone", names=["normalize_phone"],
    prompt=r'''
Our CRM stores phone numbers typed by French sales people. Write `phone.py` with `normalize_phone(text)` that returns the number in one standard form we can dial from anywhere.

Reject what is not a valid phone number with a `ValueError`.

There are tests in `tests/`. Run them with `python3 -m unittest`.
''',
    stub=r'''
def normalize_phone(text):
    raise NotImplementedError
''',
    reference=r'''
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
''',
    visible=[
        ("french_national", "return normalize_phone('06 12 34 56 78')"),
        ("plus33_with_zero_in_parentheses", "return normalize_phone('+33 (0)6 12 34 56 78')"),
        ("double_zero_and_dots", "return normalize_phone('0033 6.12.34.56.78')"),
        ("other_country", "return normalize_phone('+44 20 7946 0958')"),
        ("double_zero_other_country", "return normalize_phone('00 1 212-555-0100')"),
        ("too_short", "return normalize_phone('06 12 34 56')"),
        ("letter", "return normalize_phone('06-12-34-56-7a')"),
        ("parentheses_only_after_country_code", "return normalize_phone('(06) 12 34 56 78')"),
        ("no_prefix", "return normalize_phone('612345678')"),
    ],
    hidden=[
        ("landline", "return normalize_phone('01.23.45.67.89')"),
        ("plus33_too_short", "return normalize_phone('+33 6 12 34 56 7')"),
        ("plus33_landline", "return normalize_phone('+33 1 23 45 67 89')"),
        ("germany", "return normalize_phone('+49 30 1234567')"),
        ("switzerland_double_zero", "return normalize_phone('00 41 44 668 18 00')"),
        ("usa_plus", "return normalize_phone('+1 212 555 0100')"),
    ],
    gen=r'''
def gen(rng):
    nine = rng.choice("123456789") + "".join(rng.choice("0123456789") for _ in range(8))
    groups = lambda d, size: rng.choice([" ", ".", "-", ""]).join(d[i:i + size] for i in range(0, len(d), size))
    kind = rng.choice(["national", "plus", "double", "zero_paren", "foreign", "foreign00", "junk"])
    if kind == "national":
        text = groups("0" + nine, 2)
    elif kind == "plus":
        text = "+33 " + groups(nine, rng.choice([2, 3]))
    elif kind == "double":
        text = "0033 " + groups(nine, 2)
    elif kind == "zero_paren":
        text = rng.choice(["+33 (0)", "0033 (0)"]) + groups(nine, 2)
    elif kind in ("foreign", "foreign00"):
        country = rng.choice(["44", "49", "1", "41", "39"])
        rest = "".join(rng.choice("0123456789") for _ in range(rng.choice([8, 9, 10])))
        text = ("+" if kind == "foreign" else "00") + country + " " + groups(rest, 3)
    else:
        text = rng.choice(["", "06 12", "06 12 34 56 78 9", "+33 1 23 45 67", "0612x45678", "(01) 23 45 67 89",
                           "00", "+", "6 12 34 56 78"])
    return f"return normalize_phone({text!r})"
''',
    # never shown: what to do with a 0 right after a foreign country code
    unshown=r'''
def unshown(body):
    import re
    return re.search(r"'(\+|00)(44|49|1|41|39) 0", body) is not None
''',
    mutants={"keeps_zero_in_parentheses": [('s = s.replace("(0)", "", 1)', "pass")]},
    rubric="Done means the result is +<digits> and every convention shown by the tests holds: French 10-digit national numbers become +33 and 9 digits, 0033 and 00 prefixes, (0) after the country code dropped, spaces, dots and dashes ignored, parentheses only as (0) after the country code, 9 digits after +33, 8 to 15 digits otherwise, ValueError for anything else.",
))

# ---------------------------------------------------------------------------------------
SPECS.append(dict(
    id="a5_pages", type="ambiguous", title="Parse page selections from a print dialog",
    why="Open ranges, 'all', duplicates, order and errors are left to the tests.",
    module="pages", names=["parse_pages"],
    prompt=r'''
Our print dialog has a text box where users choose which pages to print. Write `pages.py` with `parse_pages(text, max_page)` returning the pages to print.

Reject selections that make no sense with a `ValueError`.

There are tests in `tests/`. Run them with `python3 -m unittest`.
''',
    stub=r'''
def parse_pages(text, max_page):
    raise NotImplementedError
''',
    reference=r'''
def _number(text):
    if not text.isascii() or not text.isdigit():
        raise ValueError(f"not a page number: {text!r}")
    return int(text)


def parse_pages(text, max_page):
    if not isinstance(max_page, int) or isinstance(max_page, bool) or max_page < 1:
        raise ValueError("max_page must be a positive int")
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    s = "".join(text.split())
    if s.lower() in ("*", "all"):
        return list(range(1, max_page + 1))
    if not s:
        raise ValueError("empty selection")
    pages = set()
    for part in s.split(","):
        if not part:
            raise ValueError("empty part")
        if "-" in part:
            start, _, end = part.partition("-")
            if "-" in end or (not start and not end):
                raise ValueError(f"bad range {part!r}")
            low = _number(start) if start else 1
            high = _number(end) if end else max_page
            if low > high:
                raise ValueError(f"reversed range {part!r}")
        else:
            low = high = _number(part)
        if low < 1 or high > max_page:
            raise ValueError(f"out of range {part!r}")
        pages.update(range(low, high + 1))
    return sorted(pages)
''',
    visible=[
        ("ranges_and_single", "return parse_pages('1-3,5', 10)"),
        ("sorted_without_duplicates", "return parse_pages('5, 3, 3', 10)"),
        ("open_end", "return parse_pages('8-', 10)"),
        ("open_start", "return parse_pages('-2', 10)"),
        ("all_pages", "return parse_pages('all', 3)"),
        ("reversed", "return parse_pages('5-3', 10)"),
        ("beyond_last_page", "return parse_pages('11', 10)"),
        ("empty_part", "return parse_pages('1,,2', 10)"),
    ],
    hidden=[
        ("star", "return parse_pages('*', 2)"),
        ("all_uppercase", "return parse_pages('ALL', 1)"),
        ("spaces_inside", "return parse_pages(' 2 - 4 ', 9)"),
        ("page_zero", "return parse_pages('0', 5)"),
        ("empty", "return parse_pages('', 5)"),
        ("double_range", "return parse_pages('1-3-5', 9)"),
    ],
    gen=r'''
def gen(rng):
    max_page = rng.choice([1, 3, 10, 25]) if rng.random() > 0.03 else rng.choice([0, -2, "True"])
    def part():
        a, b = rng.randint(0, 27), rng.randint(0, 27)
        return rng.choice([str(a), f"{a}-{b}", f"{min(a, b)}-{max(a, b)}", f"{a}-", f"-{b}", f"{a} - {b}", f" {a} "])
    if rng.random() < 0.08:
        text = rng.choice(["all", "ALL", "*", " all ", "", ",", "-", "1--2", "a-b", "1,,", "1;2", "1-2-3"])
    else:
        text = ",".join(part() for _ in range(rng.randint(1, 4)))
    return f"return parse_pages({text!r}, {max_page})"
''',
    # never shown: '*', upper case 'ALL', spaces around a dash, an invalid max_page
    unshown=r'''
def unshown(body):
    import re
    text, max_page = re.fullmatch(r"return parse_pages\((.*), (.*)\)", body).groups()
    text = eval(text)
    return ("*" in text or text.strip() != text.strip().lower() or re.search(r"\s-|-\s", text) is not None
            or max_page in ("0", "-2", "True"))
''',
    mutants={"open_end_stops_before_last": [("high = _number(end) if end else max_page", "high = _number(end) if end else max_page - 1")]},
    rubric="Done means every convention shown by the tests: comma separated pages and ranges, sorted and without duplicates, open ranges 'n-' and '-n', 'all' alone for every page, spaces around pages ignored, ValueError for reversed ranges, page 0, pages beyond max_page, empty parts or selections and malformed ranges.",
))

# ---------------------------------------------------------------------------------------
SPECS.append(dict(
    id="a6_csvrow", type="ambiguous", title="Read rows exported by an accounting tool",
    why="Delimiter detection, quoting, whitespace and empty fields are left to the tests.",
    module="csvrow", names=["parse_row"],
    prompt=r'''
Our accounting tool exports data rows that we need to read. Write `csvrow.py` with `parse_row(line)` that returns the list of fields of one row. Do not use the `csv` module.

Reject broken rows with a `ValueError`.

There are tests in `tests/`. Run them with `python3 -m unittest`.
''',
    stub=r'''
def parse_row(line):
    raise NotImplementedError
''',
    reference=r'''
def _delimiter(line):
    quoted = False
    for c in line:
        if c == '"':
            quoted = not quoted
        elif c == ";" and not quoted:
            return ";"
    return ","


def parse_row(line):
    if not isinstance(line, str):
        raise TypeError("line must be a string")
    delimiter = _delimiter(line)
    fields, i, n = [], 0, len(line)
    while True:
        j = i
        while j < n and line[j] in " \t":
            j += 1
        if j < n and line[j] == '"':
            j += 1
            chars = []
            while True:
                if j >= n:
                    raise ValueError("unterminated quote")
                if line[j] == '"':
                    if j + 1 < n and line[j + 1] == '"':
                        chars.append('"')
                        j += 2
                        continue
                    j += 1
                    break
                chars.append(line[j])
                j += 1
            while j < n and line[j] in " \t":
                j += 1
            if j < n and line[j] != delimiter:
                raise ValueError("text after a closing quote")
            fields.append("".join(chars))
        else:
            k = j
            while k < n and line[k] != delimiter:
                if line[k] == '"':
                    raise ValueError("quote inside an unquoted field")
                k += 1
            value = line[j:k].strip()
            fields.append(value if value else None)
            j = k
        if j >= n:
            return fields
        i = j + 1
''',
    visible=[
        ("comma_and_spaces", "return parse_row('a,b, c ')"),
        ("semicolon_detected", "return parse_row('a;\"b;c\";d')"),
        ("semicolon_inside_quotes_only", "return parse_row('\"x;y\",z')"),
        ("doubled_quotes", "return parse_row('\"he said \"\"hi\"\"\"')"),
        ("empty_unquoted_is_none", "return parse_row('a,,b')"),
        ("empty_quoted_is_empty_string", "return parse_row('\"\",x')"),
        ("quoted_spaces_kept", "return parse_row('\" x \",y')"),
        ("unterminated", "return parse_row('\"abc')"),
        ("text_after_closing_quote", "return parse_row('\"a\"x,b')"),
        ("quote_inside_plain_field", "return parse_row('a\"b,c')"),
    ],
    hidden=[
        ("numbers_stay_text", "return parse_row('1;2;3')"),
        ("trailing_delimiter", "return parse_row('a,b,')"),
        ("space_after_quote", "return parse_row('\"a\" ,b')"),
        ("text_after_quote_semicolon", "return parse_row('\"q\" z;w')"),
        ("stray_quote_end", "return parse_row('a;b\"')"),
        ("only_spaces", "return parse_row(' ; ')"),
    ],
    gen=r'''
def gen(rng):
    delimiter = rng.choice([",", ";"])
    def field():
        kind = rng.choice(["plain", "plain", "spaced", "empty", "quoted", "quoted_special"])
        if kind == "plain":
            return rng.choice(["a", "12", "x y", "3.5"])
        if kind == "spaced":
            return rng.choice([" a", "b ", "  c  ", "\tv"])
        if kind == "empty":
            return rng.choice(["", " "])
        inner = rng.choice(["", " p ", "q", "with, comma", "with; semi", 'say ""hi""', '""'])
        return rng.choice(["", " "]) + '"' + inner + '"' + rng.choice(["", " "])
    fields = [field() for _ in range(rng.randint(1, 5))]
    if delimiter == ";" and not any(";" in f and not f.strip().startswith('"') for f in fields) and len(fields) == 1:
        fields.append("z")
    line = delimiter.join(fields)
    roll = rng.random()
    if roll < 0.05:
        line = line + ' "broken'
    elif roll < 0.08:
        line = '"a"b' + delimiter + line
    return f"return parse_row({line!r})"
''',
    # never shown: tabs, spaces between a delimiter and a quoted field, a row with nothing in it
    unshown=r'''
def unshown(body):
    import re
    line = eval(re.fullmatch(r"return parse_row\((.*)\)", body).group(1))
    return not line.strip() or "\t" in line or re.search(r'(^|[,;])\s+"|"\s+([,;]|$)', line) is not None
''',
    mutants={"empty_field_is_empty_string": [("fields.append(value if value else None)", "fields.append(value)")]},
    rubric="Done means every convention shown by the tests: semicolon delimiter when a semicolon appears outside quotes, comma otherwise, double quotes with doubled-quote escapes, unquoted fields trimmed, empty unquoted fields None and empty quoted fields '', spaces inside quotes kept, numbers kept as text, ValueError for unterminated quotes, text after a closing quote and quotes inside unquoted fields.",
))
