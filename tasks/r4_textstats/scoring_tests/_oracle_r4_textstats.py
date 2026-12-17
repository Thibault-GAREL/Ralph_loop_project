import re
from collections import Counter

_WORD = re.compile(r"[^\W_]+(?:'[^\W_]+)*")


def _words(text):
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    return [w.lower() for w in _WORD.findall(text)]


def word_count(text):
    return len(_words(text))


def sentence_count(text):
    _words(text)
    return sum(1 for part in re.split(r"[.!?]+", text) if _WORD.search(part))


def average_word_length(text):
    words = _words(text)
    if not words:
        return 0.0
    return round(sum(len(w.replace("'", "")) for w in words) / len(words), 2)


def top_words(text, k):
    if not isinstance(k, int) or isinstance(k, bool) or k < 0:
        raise ValueError("k must be an int >= 0")
    counts = Counter(_words(text))
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return [word for word, _ in ranked[:k]]
