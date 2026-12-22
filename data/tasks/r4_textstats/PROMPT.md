Write `textstats.py` with four functions on a text (`TypeError` if it is not a `str`).

Words: a word is a maximal run of letters and digits (as recognized by Python's `str.isalnum`), where an apostrophe `'` between two such characters belongs to the word (`don't` and `rock'n'roll` are one word each, but in `'quoted'` the apostrophes are not part of the word). Words are compared in lowercase.

- `word_count(text)` returns the number of words.
- `sentence_count(text)` returns the number of sentences. A sentence ends at a run of one or more of `.`, `!`, `?` (so `"..."` or `"?!"` end only one sentence). Only parts containing at least one word count, including the part after the last terminator.
- `average_word_length(text)` returns the mean number of letters and digits per word (apostrophes are not counted), rounded with `round(x, 2)`, or `0.0` when there is no word.
- `top_words(text, k)` returns the `k` most frequent words, most frequent first, as a list of lowercase strings. Words with the same frequency are ordered alphabetically. If there are fewer than `k` distinct words, return them all. `k` must be an `int >= 0`, otherwise raise `ValueError`.

The tests in `tests/` check your work. Run them with `python3 -m unittest`. Do not modify the tests.
