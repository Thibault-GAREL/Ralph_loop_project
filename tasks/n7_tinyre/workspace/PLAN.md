# Plan: A small regular expression engine, terse plan in eight steps

- [ ] Step 1: literals and the dot

`match` with literals, `.` and a `\` before a metacharacter.

- [ ] Step 2: repetition

`*`, `+` and `?`.

- [ ] Step 3: character classes

Classes `[...]` and `[^...]` with ranges, and `\d`, `\w`, `\s`, `\D`, `\W`, `\S`, ASCII only.

- [ ] Step 4: groups and alternation

Groups `( ... )` and alternation `|`.

- [ ] Step 5: counted repetition

Counts `{m}`, `{m,}` and `{m,n}`.

- [ ] Step 6: search

`search`.

- [ ] Step 7: anchors

Anchors `^` and `$`.

- [ ] Step 8: invalid patterns

Both functions raise `ValueError` for a pattern or text that is not a `str` and for an invalid pattern. This subset is stricter than `re`: a pattern is invalid when it has unbalanced parentheses, an unterminated or empty class, a `[` or an unescaped `-` inside a class that is not part of a range, a range `x-y` with `x > y`, a `\` at the end, an escape other than a metacharacter or `dwsDWS` (inside a class: `\]`, `\[`, `\\`, `\-`, `\^` or `dwsDWS`), an unescaped `]` or `}` outside a class, a `{` that does not start a count with `m <= n`, or a quantifier with nothing to repeat (at the start of the pattern, of a group or of an alternative, after `^` or `$`, or right after another quantifier).
