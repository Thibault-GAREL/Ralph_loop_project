# Plan: A small regular expression engine, built in eight steps

- [ ] Step 1: literals and the dot

`match(pattern, text)` returns `True` if the WHOLE text matches the pattern, else `False`.
Metacharacters are `. ^ $ * + ? { } [ ] ( ) | \`. Any other character of the pattern is a literal that matches itself. `.` matches any one character except a newline. A `\` followed by a metacharacter matches that character literally (`\.` matches a dot).

- [ ] Step 2: repetition

`*` (zero or more), `+` (one or more) and `?` (zero or one) repeat the atom just before them (a literal, `.` or an escaped character, and in later steps a class or a group).

- [ ] Step 3: character classes

`[...]` matches one character of the set, `[^...]` one character NOT in the set. Inside the brackets, an item is a single character, a range `x-y` of two single characters (`x <= y`, else the pattern is invalid), or an escape: `\]`, `\[`, `\\`, `\-`, `\^` for that character, `\d`, `\w`, `\s`, `\D`, `\W`, `\S` for the sets below. A `^` that is not the first character is a literal.
Outside brackets too: `\d` is a digit `0-9`, `\w` a letter `a-z` or `A-Z`, a digit or `_`, `\s` a space, tab, newline, carriage return, form feed or vertical tab. `\D`, `\W` and `\S` are their complements.

- [ ] Step 4: groups and alternation

`( ... )` groups a sub-pattern so that it can be repeated. `|` separates alternatives, at the top level or inside a group, and binds less tightly than anything else (`ab|cd` is `ab` or `cd`). A group and an alternative may be empty (they match the empty string). In the tests, a group that is repeated (by `*`, `+`, `?` or, in a later step, a count) can never match the empty string, so you do not need a rule for that case.

- [ ] Step 5: counted repetition

`{m}` repeats exactly `m` times, `{m,}` at least `m` times, `{m,n}` between `m` and `n` times. `m` and `n` are written in ASCII digits with no space, and `m <= n`.

- [ ] Step 6: search

`search(pattern, text)` returns `(start, end)`, the span of the first match found in the text, or `None`. The first match is the one with the smallest start. At that start, the match is the first one found by a backtracking matcher that tries the alternatives of `|` from left to right and repetitions from the MOST to the fewest (greedy). It is not necessarily the longest match.

- [ ] Step 7: anchors

`^` matches at the start of the text and `$` at the end, outside brackets. They match no character.

- [ ] Step 8: invalid patterns

Both functions raise `ValueError` for an invalid pattern, even before reading the text, and for a pattern or a text that is not a `str`. A pattern is invalid when it has: unbalanced parentheses, an unterminated or empty class, a `[` or an unescaped `-` inside a class that is not part of a range, a range `x-y` with `x > y`, a `\` at the end, an escape not listed above (outside brackets: a metacharacter or `dwsDWS`), an unescaped `]` or `}` outside a class, a `{` that does not start a valid count, or a quantifier (`*`, `+`, `?` or a count) with nothing to repeat: at the start of the pattern, of a group or of an alternative, after `^` or `$`, or right after another quantifier.
