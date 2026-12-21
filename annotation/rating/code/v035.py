"""Summarise plain-text log lines.

Each log line has the form::

    <id> <LEVEL> <duration_ms> <message...>

Blank lines and lines starting with ``#`` are ignored.
"""

VALID_LEVELS = ('DEBUG', 'INFO', 'WARN', 'ERROR')
ERROR_LEVEL = 'ERROR'

MIN_FIELDS = 4          # id, level, duration and at least one message word
LEVEL_INDEX = 1
DURATION_INDEX = 2
MESSAGE_START_INDEX = 3

SLOW_THRESHOLD_MS = 1000
MAX_ERROR_MESSAGE_LENGTH = 40
ELLIPSIS = '...'
MAX_REPORTED_ERRORS = 5
MEAN_DECIMAL_PLACES = 1


def summarize(lines):
    """Summarise log lines into counts, slow-request count, mean duration and errors.

    Returns a dict with keys:
        ``counts``   -- mapping of upper-case level to number of lines at that level
        ``slow``     -- number of lines whose duration exceeds SLOW_THRESHOLD_MS
        ``mean_ms``  -- mean duration rounded to one decimal place (0 if no entries)
        ``errors``   -- up to MAX_REPORTED_ERRORS distinct, shortened ERROR messages,
                        in order of first appearance

    Raises ValueError for lines with too few fields, an unknown level, or a
    duration that is not a non-negative integer.
    """
    counts = {}
    errors = []
    slow_count = 0
    total_ms = 0
    entry_count = 0

    for raw_line in lines:
        line = raw_line.strip()
        if _is_ignored(line):
            continue

        fields = line.split(' ')
        _check_field_count(line, fields)
        level = _parse_level(fields[LEVEL_INDEX])
        duration_ms = _parse_duration(fields[DURATION_INDEX])

        counts[level] = counts.get(level, 0) + 1
        total_ms += duration_ms
        entry_count += 1
        if duration_ms > SLOW_THRESHOLD_MS:
            slow_count += 1
        if level == ERROR_LEVEL:
            _record_error(errors, _shorten_message(fields[MESSAGE_START_INDEX:]))

    if entry_count == 0:
        return {'counts': {}, 'slow': 0, 'mean_ms': 0, 'errors': []}

    return {
        'counts': counts,
        'slow': slow_count,
        'mean_ms': round(total_ms / entry_count, MEAN_DECIMAL_PLACES),
        'errors': errors[:MAX_REPORTED_ERRORS],
    }


def _is_ignored(line):
    """Return True for blank lines and comment lines."""
    return line == '' or line[0] == '#'


def _check_field_count(line, fields):
    """Raise ValueError if a line has fewer than MIN_FIELDS fields."""
    if len(fields) < MIN_FIELDS:
        raise ValueError('bad line: ' + line)


def _parse_level(raw_level):
    """Return the upper-cased level, or raise ValueError if it is unknown."""
    level = raw_level.upper()
    if level not in VALID_LEVELS:
        raise ValueError('bad level: ' + raw_level)
    return level


def _parse_duration(raw_duration):
    """Return the duration as a non-negative int, or raise ValueError."""
    try:
        duration_ms = int(raw_duration)
    except ValueError:
        raise ValueError('bad duration: ' + raw_duration)
    if duration_ms < 0:
        raise ValueError('bad duration: ' + raw_duration)
    return duration_ms


def _shorten_message(words):
    """Join message words and truncate to MAX_ERROR_MESSAGE_LENGTH with an ellipsis."""
    message = ' '.join(words)
    if len(message) > MAX_ERROR_MESSAGE_LENGTH:
        keep = MAX_ERROR_MESSAGE_LENGTH - len(ELLIPSIS)
        message = message[:keep] + ELLIPSIS
    return message


def _record_error(errors, message):
    """Append message to errors unless it is already present."""
    if message not in errors:
        errors.append(message)
