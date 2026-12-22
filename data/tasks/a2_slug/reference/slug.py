import re
import unicodedata

MAX_LENGTH = 40


def slugify(title):
    if not isinstance(title, str):
        raise TypeError("title must be a string")
    text = title.replace("&", " and ").replace("'", "").replace("\u2019", "")
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c)).lower()
    slug = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    if len(slug) > MAX_LENGTH:
        boundary = slug[:MAX_LENGTH + 1].rfind("-")
        slug = slug[:boundary] if boundary > 0 else slug[:MAX_LENGTH]
    return slug or "untitled"
