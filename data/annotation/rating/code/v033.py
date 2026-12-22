"""Password strength checking.

The public entry point is :func:`check`, which returns a tuple
``(verdict, problems)`` where ``verdict`` is ``'strong'``, ``'ok'`` or
``'weak'``, and ``problems`` is a list of human-readable reasons.
"""

MIN_LENGTH = 12
MAX_LENGTH = 64
STRONG_MIN_LENGTH = 16
REQUIRED_CHARACTER_KINDS = 3
ALL_CHARACTER_KINDS = 4
REPEAT_RUN_LENGTH = 3
COMMON_WORDS = ('password', 'azerty', 'qwerty', '123456')

MSG_TYPE_ERROR = 'password must be a string'
MSG_TOO_SHORT = 'too short'
MSG_TOO_LONG = 'too long'
MSG_TOO_FEW_KINDS = f'needs {REQUIRED_CHARACTER_KINDS} kinds of characters'
MSG_REPEATED = 'repeated characters'
MSG_USER_NAME = 'contains user name'
MSG_COMMON_WORD = 'common word'

VERDICT_STRONG = 'strong'
VERDICT_OK = 'ok'
VERDICT_WEAK = 'weak'


def character_kinds(pw):
    """Return how many of the four character kinds (upper, lower, digit, other) appear in ``pw``."""
    kinds = set()
    for ch in pw:
        kinds.add(_kind_of(ch))
    return len(kinds)


def _kind_of(ch):
    """Classify a single character as 'upper', 'lower', 'digit' or 'other'."""
    if ch.isupper():
        return 'upper'
    if ch.islower():
        return 'lower'
    if ch.isdigit():
        return 'digit'
    return 'other'


def has_repeated_run(pw):
    """Return True if any character appears REPEAT_RUN_LENGTH times in a row."""
    for start in range(len(pw) - REPEAT_RUN_LENGTH + 1):
        window = pw[start:start + REPEAT_RUN_LENGTH]
        if window == window[0] * REPEAT_RUN_LENGTH:
            return True
    return False


def contains_user_name(pw, user):
    """Return True if ``user`` (case-insensitive) appears in ``pw``."""
    return user.lower() in pw.lower()


def contains_common_word(pw):
    """Return True if ``pw`` contains a common word (case-insensitive)."""
    lowered = pw.lower()
    return any(word in lowered for word in COMMON_WORDS)


def find_problems(pw, user):
    """Return the list of problems found with ``pw``; empty if none."""
    problems = []
    if len(pw) < MIN_LENGTH:
        problems.append(MSG_TOO_SHORT)
    if len(pw) > MAX_LENGTH:
        problems.append(MSG_TOO_LONG)
    if character_kinds(pw) < REQUIRED_CHARACTER_KINDS:
        problems.append(MSG_TOO_FEW_KINDS)
    if has_repeated_run(pw):
        problems.append(MSG_REPEATED)
    if user and contains_user_name(pw, user):
        problems.append(MSG_USER_NAME)
    if contains_common_word(pw):
        problems.append(MSG_COMMON_WORD)
    return problems


def grade(pw):
    """Grade a password that has no problems: 'strong' or 'ok'."""
    if len(pw) >= STRONG_MIN_LENGTH and character_kinds(pw) == ALL_CHARACTER_KINDS:
        return VERDICT_STRONG
    return VERDICT_OK


def check(pw, user=None):
    """Check a password and return ``(verdict, problems)``.

    Raises TypeError if ``pw`` is not a string. ``user``, if given and
    non-empty, is a user name the password must not contain.
    """
    if not isinstance(pw, str):
        raise TypeError(MSG_TYPE_ERROR)
    problems = find_problems(pw, user)
    if problems:
        return (VERDICT_WEAK, problems)
    return (grade(pw), [])
