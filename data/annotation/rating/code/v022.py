"""Summarise log lines written in the form ``<id> <LEVEL> <duration_ms> <message...>``.

Blank lines and lines starting with ``#`` are ignored. Malformed lines raise
``ValueError``.
"""

VALID_LEVELS = ('DEBUG', 'INFO', 'WARN', 'ERROR')
LEVEL_ERROR = 'ERROR'

# Lines starting with this character are comments and are skipped.
COMMENT_PREFIX = '#'

# Fields in a log line are separated by single spaces.
FIELD_SEPARATOR = ' '
MIN_FIELDS = 4
LEVEL_FIELD_INDEX = 1
DURATION_FIELD_INDEX = 2
MESSAGE_START_INDEX = 3

# A duration above this many milliseconds counts as slow.
SLOW_THRESHOLD_MS = 1000

# Error messages longer than this are shortened.
MAX_ERROR_LENGTH = 40
ELLIPSIS = '...'
MAX_ERRORS_REPORTED = 5

MEAN_DECIMAL_PLACES = 1


def summarize(lines):
    """Return counts, slow-line count, mean duration and distinct errors for ``lines``.

    The result is a dict with keys:
      * ``counts``: number of lines per upper-cased level.
      * ``slow``: number of lines whose duration exceeds ``SLOW_THRESHOLD_MS``.
      * ``mean_ms``: mean duration, rounded to one decimal place (0 if no lines).
      * ``errors``: up to ``MAX_ERRORS_REPORTED`` distinct ERROR messages, in order.

    Raises ``ValueError`` for a line with too few fields, an unknown level, or
    a duration that is not a non-negative integer.
    """
    level_counts = {}
    error_messages = []
    slow_count = 0
    total_ms = 0
    line_count = 0

    for raw_line in lines:
        line = raw_line.strip()
        if _is_ignored(line):
            continue

        fields = line.split(FIELD_SEPARATOR)
        _check_field_count(line, fields)
        level = _parse_level(fields[LEVEL_FIELD_INDEX])
        duration_ms = _parse_duration(fields[DURATION_FIELD_INDEX])

        level_counts[level] = level_counts.get(level, 0) + 1
        total_ms += duration_ms
        line_count += 1
        if duration_ms > SLOW_THRESHOLD_MS:
            slow_count += 1
        if level == LEVEL_ERROR:
            _add_error(error_messages, _shorten(_message_of(fields)))

    if line_count == 0:
        return {'counts': {}, 'slow': 0, 'mean_ms': 0, 'errors': []}

    return {
        'counts': level_counts,
        'slow': slow_count,
        'mean_ms': round(total_ms / line_count, MEAN_DECIMAL_PLACES),
        'errors': error_messages[:MAX_ERRORS_REPORTED],
    }


def _is_ignored(line):
    """Return True for blank lines and comment lines."""
    return line == '' or line.startswith(COMMENT_PREFIX)


def _check_field_count(line, fields):
    """Raise ValueError if a line has fewer than ``MIN_FIELDS`` fields."""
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


def _message_of(fields):
    """Return the message part of a split log line."""
    return FIELD_SEPARATOR.join(fields[MESSAGE_START_INDEX:])


def _shorten(message):
    """Cut ``message`` to ``MAX_ERROR_LENGTH`` characters, ending with an ellipsis."""
    if len(message) <= MAX_ERROR_LENGTH:
        return message
    keep = MAX_ERROR_LENGTH - len(ELLIPSIS)
    return message[:keep] + ELLIPSIS


def _add_error(error_messages, message):
    """Append ``message`` to ``error_messages`` unless it is already present."""
    if message not in error_messages:
        error_messages.append(message)
