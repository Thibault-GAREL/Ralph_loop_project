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
            high = _number(end) if end else max_page - 1
            if low > high:
                raise ValueError(f"reversed range {part!r}")
        else:
            low = high = _number(part)
        if low < 1 or high > max_page:
            raise ValueError(f"out of range {part!r}")
        pages.update(range(low, high + 1))
    return sorted(pages)
