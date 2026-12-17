Write `semver.py` following Semantic Versioning 2.0.0.

- `parse(v)` returns a tuple `(major, minor, patch, prerelease, build)`. `major`, `minor`, `patch` are `int`. `prerelease` is a tuple of identifiers, where an identifier made only of digits becomes an `int` and any other stays a `str`. `build` is a tuple of `str`. Example: `parse("1.2.3-alpha.1+exp.sha.5114f85") == (1, 2, 3, ("alpha", 1), ("exp", "sha", "5114f85"))`.
- `compare(a, b)` returns `-1`, `0` or `1` according to SemVer precedence.
- `sort_versions(versions)` returns a new list sorted by ascending precedence. Versions of equal precedence keep their input order.

Validity (raise `ValueError` otherwise): `MAJOR.MINOR.PATCH` are non-negative integers without leading zeros (`0` is fine, `01` is not). Pre-release (after `-`) and build (after `+`) are non-empty dot-separated identifiers made of `[0-9A-Za-z-]`, never empty. A numeric pre-release identifier must not have leading zeros. Build identifiers may have leading zeros and are never converted. No prefix (`v1.0.0` is invalid) and no whitespace. A non-string raises `TypeError`.

Precedence: compare major, minor, patch numerically. A version with a pre-release has lower precedence than the same version without. Pre-release identifiers are compared from left to right: numeric ones numerically, alphanumeric ones in ASCII order, and a numeric identifier is always lower than an alphanumeric one. If all compared identifiers are equal, the shorter pre-release is lower. Build metadata is ignored.

The tests in `tests/` show the usage. Run them with `python3 -m unittest`.
