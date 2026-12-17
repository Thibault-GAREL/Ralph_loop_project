Write `rle.py` with `encode(text)` and `decode(code)`, a run-length encoding of strings.

Encoding: split `text` into maximal runs of the same character. A run of length `L` of character `c` becomes one token: the atom alone if `L == 1`, otherwise the decimal number `L` followed by the atom. The atom of `c` is `\` followed by `c` when `c` is an ASCII digit `0-9` or a backslash `\`, and `c` itself otherwise. Example: `"aaab"` -> `"3ab"`, `"5"` -> `"\5"`, `"555"` -> `"3\5"`.

Decoding reads a sequence of tokens `[count] atom` and expands them. `decode` accepts any well formed sequence, even one `encode` would not produce (for example `"aa"` or `"2a3a"`). It raises `ValueError` when:
- a count is not followed by an atom (end of input),
- a count is smaller than 2 or starts with `0` (for example `"1a"`, `"0a"`, `"02a"`),
- a backslash is not followed by an ASCII digit or a backslash (including at the end of input).

Only ASCII digits are special: other Unicode digits are ordinary characters. Both functions raise `TypeError` for a non-string argument. `encode("") == decode("") == ""`.

The tests in `tests/` show the usage. Run them with `python3 -m unittest`.
