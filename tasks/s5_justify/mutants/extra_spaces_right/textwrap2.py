def _check(text, width):
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    if not isinstance(width, int) or isinstance(width, bool) or width < 1:
        raise ValueError("width must be a positive int")


def _paragraphs(text):
    paragraphs, current = [], []
    for line in text.split("\n"):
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
            line += word + " " * (base + (1 if g >= gaps - extra else 0))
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
