Write `textwrap2.py` with `wrap(text, width)` and `justify(text, width)`, both returning a list of lines (strings without newline). Do not use the standard `textwrap` module.

Paragraphs: the text is split into lines on `\n`. A line containing only whitespace (or nothing) separates paragraphs. Inside a paragraph, words are the pieces separated by any whitespace. Paragraphs without words disappear. In the result, consecutive paragraphs are separated by exactly one empty string `""`. A text without any word gives `[]`.

`wrap` breaks each paragraph greedily: a word goes on the current line if the line length plus one space plus the word length is at most `width`, otherwise it starts a new line. A word longer than `width` first closes the current line (if not empty), then is cut into pieces of exactly `width` characters, each on its own line, and its last piece (which may be shorter or exactly `width` long) starts the next line like an ordinary word. Words on a line are separated by one space. No line has leading or trailing spaces.

`justify` breaks lines exactly like `wrap`. Then every line that is not the last line of its paragraph and has at least two words is padded to exactly `width` characters by adding spaces between its words: the extra spaces are spread as evenly as possible, and the leftmost gaps get one more space when they cannot all be equal. Last lines of paragraphs and one-word lines stay as in `wrap`.

`width` must be an `int` (not a `bool`) of at least 1, otherwise raise `ValueError`. A non-string `text` raises `TypeError`.

The tests in `tests/` show the usage. Run them with `python3 -m unittest`.
