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
