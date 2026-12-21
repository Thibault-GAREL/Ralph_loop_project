"""Summarise log lines written in the form ``<id> <LEVEL> <duration_ms> <message...>``.

Blank lines and lines starting with ``#`` are ignored. Malformed lines raise
``ValueError``.
"""

VALID_LEVELS = ('DEBUG', 'INFO', 'WARN', 'ERROR')
LEVEL_ERROR = 'ERROR'

# Lines starting with this prefix are comments and are skipped.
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
    counts = {}
    error_messages = []
    slow_count = 0
    total_ms = 0
    entry_count = 0

    for raw_line in lines:
        line = raw_line.strip()
        if _is_ignored(line):
            continue

        level, duration_ms, message = _parse_line(line)
        entry_count += 1
        counts[level] = counts.get(level, 0) + 1
        total_ms += duration_ms
        if duration_ms > SLOW_THRESHOLD_MS:
            slow_count += 1
        if level == LEVEL_ERROR:
            _add_error(error_messages, _shorten(message))

    return {
        'counts': counts,
        'slow': slow_count,
        'mean_ms': _mean_ms(total_ms, entry_count),
        'errors': error_messages[:MAX_ERRORS_REPORTED],
    }


def _is_ignored(line):
    """Return True for blank lines and comment lines."""
    return line == '' or line.startswith(COMMENT_PREFIX)


def _parse_line(line):
    """Split a log line into ``(level, duration_ms, message)``.

    Raises ``ValueError`` if the line is malformed.
    """
    fields = line.split(FIELD_SEPARATOR)
    if len(fields) < MIN_FIELDS:
        raise ValueError('bad line: ' + line)
    level = _parse_level(fields[LEVEL_FIELD_INDEX])
    duration_ms = _parse_duration(fields[DURATION_FIELD_INDEX])
    message = FIELD_SEPARATOR.join(fields[MESSAGE_START_INDEX:])
    return level, duration_ms, message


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


def _mean_ms(total_ms, entry_count):
    """Return the mean duration rounded to ``MEAN_DECIMAL_PLACES``, or 0 if there are no entries."""
    if entry_count == 0:
        return 0
    return round(total_ms / entry_count, MEAN_DECIMAL_PLACES)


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
