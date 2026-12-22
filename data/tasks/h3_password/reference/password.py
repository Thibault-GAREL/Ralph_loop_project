"""Password policy: list the problems of a password, or rate it ok or strong."""

MIN_LENGTH = 12
MAX_LENGTH = 64
STRONG_LENGTH = 16
MIN_KINDS = 3
ALL_KINDS = 4
COMMON_WORDS = ["password", "azerty", "qwerty", "123456"]


def kind_of(char):
    """Return the kind of a character: upper, lower, digit or other."""
    if char.isupper():
        return "upper"
    if char.islower():
        return "lower"
    if char.isdigit():
        return "digit"
    return "other"


def has_triple(password):
    """Return True when the same character appears three times in a row."""
    return any(password[i] == password[i + 1] == password[i + 2] for i in range(len(password) - 2))


def problems(password, user, kinds):
    """Return the list of policy problems, in the order they are checked."""
    found = []
    if len(password) < MIN_LENGTH:
        found.append("too short")
    if len(password) > MAX_LENGTH:
        found.append("too long")
    if kinds < MIN_KINDS:
        found.append("needs 3 kinds of characters")
    if has_triple(password):
        found.append("repeated characters")
    if user and user.lower() in password.lower():
        found.append("contains user name")
    if any(word in password.lower() for word in COMMON_WORDS):
        found.append("common word")
    return found


def check(pw, user=None):
    """Return ('weak', problems), ('ok', []) or ('strong', []) for a password."""
    if not isinstance(pw, str):
        raise TypeError("password must be a string")
    kinds = len({kind_of(char) for char in pw})
    found = problems(pw, user, kinds)
    if found:
        return ("weak", found)
    if len(pw) >= STRONG_LENGTH and kinds == ALL_KINDS:
        return ("strong", [])
    return ("ok", [])
