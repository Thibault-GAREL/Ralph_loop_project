"""Password strength checker.

The public entry point is :func:`check`, which returns a tuple
``(verdict, problems)`` where ``verdict`` is ``'strong'``, ``'ok'`` or
``'weak'`` and ``problems`` is a list of human-readable reasons.
"""

MIN_LENGTH = 12
MAX_LENGTH = 64
STRONG_MIN_LENGTH = 16
REQUIRED_CHARACTER_KINDS = 3
ALL_CHARACTER_KINDS = 4
REPEAT_RUN_LENGTH = 3
COMMON_WORDS = ('password', 'azerty', 'qwerty', '123456')

MSG_TOO_SHORT = 'too short'
MSG_TOO_LONG = 'too long'
MSG_TOO_FEW_KINDS = 'needs 3 kinds of characters'
MSG_REPEATED = 'repeated characters'
MSG_USER_NAME = 'contains user name'
MSG_COMMON_WORD = 'common word'

VERDICT_STRONG = 'strong'
VERDICT_OK = 'ok'
VERDICT_WEAK = 'weak'


def character_kinds(password):
    """Return how many of the four character kinds appear in ``password``.

    Kinds are: uppercase, lowercase, digit, and everything else (symbols).
    Each kind counts at most once, so the result is between 0 and 4.
    """
    kinds = set()
    for ch in password:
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


def has_repeated_run(password):
    """Return True if the same character appears REPEAT_RUN_LENGTH times in a row."""
    for start in range(len(password) - REPEAT_RUN_LENGTH + 1):
        window = password[start:start + REPEAT_RUN_LENGTH]
        if window == window[0] * REPEAT_RUN_LENGTH:
            return True
    return False


def contains_user_name(password, user):
    """Return True if ``user`` appears in ``password``, ignoring case."""
    return user.lower() in password.lower()


def contains_common_word(password):
    """Return True if any entry of COMMON_WORDS appears in ``password``, ignoring case."""
    lowered = password.lower()
    return any(word in lowered for word in COMMON_WORDS)


def find_problems(password, user=None):
    """Return the list of problem messages for ``password``, in a fixed order."""
    problems = []
    if len(password) < MIN_LENGTH:
        problems.append(MSG_TOO_SHORT)
    if len(password) > MAX_LENGTH:
        problems.append(MSG_TOO_LONG)
    if character_kinds(password) < REQUIRED_CHARACTER_KINDS:
        problems.append(MSG_TOO_FEW_KINDS)
    if has_repeated_run(password):
        problems.append(MSG_REPEATED)
    if user and contains_user_name(password, user):
        problems.append(MSG_USER_NAME)
    if contains_common_word(password):
        problems.append(MSG_COMMON_WORD)
    return problems


def is_strong(password):
    """Return True if a problem-free password is long and uses all four kinds."""
    return (len(password) >= STRONG_MIN_LENGTH
            and character_kinds(password) == ALL_CHARACTER_KINDS)


def check(pw, user=None):
    """Check a password and return ``(verdict, problems)``.

    Raises TypeError if ``pw`` is not a string. ``user``, if given and
    non-empty, is a user name that must not appear in the password.
    """
    if not isinstance(pw, str):
        raise TypeError('password must be a string')
    problems = find_problems(pw, user)
    if problems:
        return (VERDICT_WEAK, problems)
    if is_strong(pw):
        return (VERDICT_STRONG, [])
    return (VERDICT_OK, [])
