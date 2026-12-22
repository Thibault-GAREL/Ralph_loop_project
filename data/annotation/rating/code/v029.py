"""Password strength checking.

The public entry point is `check(pw, user=None)`, which returns a tuple of
``(verdict, problems)`` where verdict is one of ``'weak'``, ``'ok'`` or
``'strong'``. Problems is a list of human-readable messages and is only
non-empty for weak passwords.
"""

MIN_LENGTH = 12
MAX_LENGTH = 64
STRONG_MIN_LENGTH = 16
REQUIRED_CHARACTER_KINDS = 3
REPEAT_LIMIT = 3  # three identical characters in a row is a problem

COMMON_WORDS = ('password', 'azerty', 'qwerty', '123456')

UPPER = 'upper'
LOWER = 'lower'
DIGIT = 'digit'
OTHER = 'other'
ALL_CHARACTER_KINDS = (UPPER, LOWER, DIGIT, OTHER)

MSG_TOO_SHORT = 'too short'
MSG_TOO_LONG = 'too long'
MSG_TOO_FEW_KINDS = f'needs {REQUIRED_CHARACTER_KINDS} kinds of characters'
MSG_REPEATED = 'repeated characters'
MSG_USER_NAME = 'contains user name'
MSG_COMMON_WORD = 'common word'

VERDICT_WEAK = 'weak'
VERDICT_OK = 'ok'
VERDICT_STRONG = 'strong'


def character_kind(ch):
    """Return the category of a single character: upper, lower, digit or other."""
    if ch.isupper():
        return UPPER
    if ch.islower():
        return LOWER
    if ch.isdigit():
        return DIGIT
    return OTHER


def count_character_kinds(pw):
    """Return how many distinct character categories appear in `pw`."""
    return len({character_kind(ch) for ch in pw})


def has_repeated_characters(pw):
    """Return True if any character appears REPEAT_LIMIT times in a row."""
    return any(
        len(set(pw[i:i + REPEAT_LIMIT])) == 1
        for i in range(len(pw) - REPEAT_LIMIT + 1)
    )


def contains_user_name(pw, user):
    """Return True if a non-empty `user` appears in `pw`, ignoring case."""
    return bool(user) and user.lower() in pw.lower()


def contains_common_word(pw):
    """Return True if any common word appears in `pw`, ignoring case."""
    lowered = pw.lower()
    return any(word in lowered for word in COMMON_WORDS)


def collect_problems(pw, user):
    """Return the list of problem messages for `pw`, in a fixed order."""
    problems = []
    if len(pw) < MIN_LENGTH:
        problems.append(MSG_TOO_SHORT)
    if len(pw) > MAX_LENGTH:
        problems.append(MSG_TOO_LONG)
    if count_character_kinds(pw) < REQUIRED_CHARACTER_KINDS:
        problems.append(MSG_TOO_FEW_KINDS)
    if has_repeated_characters(pw):
        problems.append(MSG_REPEATED)
    if contains_user_name(pw, user):
        problems.append(MSG_USER_NAME)
    if contains_common_word(pw):
        problems.append(MSG_COMMON_WORD)
    return problems


def acceptable_verdict(pw):
    """Return 'strong' for long, fully varied passwords, otherwise 'ok'."""
    uses_all_kinds = count_character_kinds(pw) == len(ALL_CHARACTER_KINDS)
    if len(pw) >= STRONG_MIN_LENGTH and uses_all_kinds:
        return VERDICT_STRONG
    return VERDICT_OK


def check(pw, user=None):
    """Check a password and return ``(verdict, problems)``.

    Raises TypeError if `pw` is not a string. `user`, if given, is a user
    name that must not appear in the password.
    """
    if not isinstance(pw, str):
        raise TypeError('password must be a string')
    problems = collect_problems(pw, user)
    if problems:
        return (VERDICT_WEAK, problems)
    return (acceptable_verdict(pw), [])
