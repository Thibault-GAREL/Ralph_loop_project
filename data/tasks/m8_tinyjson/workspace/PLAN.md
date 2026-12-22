# Plan: A strict JSON reader and writer, built in eight steps

- [ ] Step 1: literals and integers

`loads(text)` reads one JSON value from a `str` (anything else raises `ValueError`). Whitespace (space, tab, `\n`, `\r`) is allowed before and after the value, nothing else may follow it. `true`, `false` and `null` give `True`, `False` and `None`. An integer is an optional `-` then `0` or a digit `1-9` followed by digits, and gives an `int` (`-0` gives `0`). Any text that is not valid JSON raises `ValueError` (for example `01`, `+1`, an empty text, `True`).

- [ ] Step 2: fractions and exponents

A number may have a fraction (`.` and at least one digit) and an exponent (`e` or `E`, an optional `+` or `-`, at least one digit). A number with a fraction or an exponent gives `float(number_text)`. `1.`, `.5`, `1e` and `1.e3` are invalid.

- [ ] Step 3: strings

A string is written between double quotes. Escapes: `\"`, `\\`, `\/`, `\b`, `\f`, `\n`, `\r`, `\t`, and `\u` followed by exactly four hexadecimal digits (upper or lower case) for that code point. Any other escape, an unterminated string and a raw character below U+0020 (such as a real newline) inside a string are invalid.

- [ ] Step 4: surrogate pairs

A `\uD800`-`\uDBFF` escape directly followed by a `\uDC00`-`\uDFFF` escape is a surrogate pair: together they give ONE character, the code point `0x10000 + (high - 0xD800) * 0x400 + (low - 0xDC00)`. A surrogate escape that is not part of such a pair gives that code point as is.

- [ ] Step 5: arrays and objects

Arrays `[v1, v2, ...]` give a `list`, objects `{"key": value, ...}` give a `dict`. Whitespace is allowed around every value, comma and colon. Object keys must be strings. A key that appears twice keeps the position of its first occurrence and the value of its last one. A missing or extra comma (`[1,]`), a missing colon and an unclosed bracket are invalid.

- [ ] Step 6: writing compact JSON

`dumps(value)` returns the JSON text of `None`, `bool`, `int`, `float`, `str`, `list`, `tuple` (written as an array) and `dict` with `str` keys, in insertion order. Separators are `", "` between items and `": "` after a key: `[1, 2]`, `{"a": 1}`. An `int` is written with `str()`, a `float` with `repr()`. In strings, `"` and `\` are escaped as `\"` and `\\`, the characters `\n`, `\r`, `\t`, `\b`, `\f` as those short escapes, and every other character outside the printable ASCII range (space to `~`) as `\u` plus four LOWER case hexadecimal digits, using a surrogate pair above U+FFFF. `/` is not escaped. A key that is not a `str`, or a value of another type, raises `TypeError`.

- [ ] Step 7: indent and sorted keys

`dumps(value, indent=None, sort_keys=False)`: with `indent` an `int >= 0` (not a `bool`, else `ValueError`), every item of a non-empty array or object goes on its own line, indented by `indent` spaces per level, the separators become `","` (no space, the line break follows) and `": "`, and the closing bracket goes on its own line at the indentation of its opening line. Empty arrays and objects stay `[]` and `{}`. `indent=0` puts line breaks without spaces. With `sort_keys` true, the keys of every object are written in sorted order. An invalid `indent` raises `ValueError` before the value is looked at.

- [ ] Step 8: no NaN or infinity

`loads` rejects `NaN`, `Infinity` and `-Infinity` with `ValueError`. `dumps` raises `ValueError` for a `float` that is NaN or infinite, anywhere in the value.
