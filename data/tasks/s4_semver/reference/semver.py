import re

_NUM = r"(0|[1-9][0-9]*)"
_ID = r"[0-9A-Za-z-]+"
_PATTERN = re.compile(rf"{_NUM}\.{_NUM}\.{_NUM}(?:-({_ID}(?:\.{_ID})*))?(?:\+({_ID}(?:\.{_ID})*))?")


def parse(v):
    if not isinstance(v, str):
        raise TypeError("a version must be a string")
    match = _PATTERN.fullmatch(v)
    if not match:
        raise ValueError(f"invalid version {v!r}")
    major, minor, patch, pre, build = match.groups()
    prerelease = []
    for ident in pre.split(".") if pre else []:
        if ident.isdigit():
            if len(ident) > 1 and ident[0] == "0":
                raise ValueError(f"leading zero in {ident!r}")
            prerelease.append(int(ident))
        else:
            prerelease.append(ident)
    return int(major), int(minor), int(patch), tuple(prerelease), tuple(build.split(".")) if build else ()


def _key(v):
    major, minor, patch, pre, _ = parse(v)
    if not pre:
        return (major, minor, patch, (1,))
    return (major, minor, patch, (0, tuple((0, x, "") if isinstance(x, int) else (1, 0, x) for x in pre)))


def compare(a, b):
    ka, kb = _key(a), _key(b)
    return (ka > kb) - (ka < kb)


def sort_versions(versions):
    return sorted(versions, key=_key)
