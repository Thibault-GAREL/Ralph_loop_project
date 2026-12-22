"""Summarise plain-text log lines.

Each record is a line of the form::

    <id> <LEVEL> <duration_ms> <message words...>

Blank lines and lines starting with ``#`` are ignored. Any other malformed
line raises ``ValueError``.
"""

KNOWN_LEVELS = ('DEBUG', 'INFO', 'WARN', 'ERROR')
ERROR_LEVEL = 'ERROR'

COMMENT_PREFIX = '#'
FIELD_SEPARATOR = ' '

# Field positions within a split record line.
LEVEL_FIELD = 1
DURATION_FIELD = 2
MESSAGE_FIELD = 3
MIN_FIELDS = 4

SLOW_THRESHOLD_MS = 1000
MAX_REPORTED_ERRORS = 5
MAX_MESSAGE_LENGTH = 40
ELLIPSIS = '...'
MEAN_DECIMAL_PLACES = 1


def summarize(lines):
    """Summarise log lines.

    Returns a dict with keys:
      - ``counts``: mapping of upper-cased level to number of records.
      - ``slow``: number of records whose duration exceeds the slow threshold.
      - ``mean_ms``: mean duration rounded to one decimal place (0 if no records).
      - ``errors``: up to five distinct, truncated ERROR messages in order seen.

    Raises ``ValueError`` on a malformed record line.
    """
    counts = {}
    error_messages = []
    slow_count = 0
    total_ms = 0
    record_count = 0

    for raw_line in lines:
        line = raw_line.strip()
        if _is_ignored(line):
            continue
        level, duration_ms, fields = _parse_record(line)

        counts[level] = counts.get(level, 0) + 1
        total_ms += duration_ms
        record_count += 1
        if duration_ms > SLOW_THRESHOLD_MS:
            slow_count += 1
        if level == ERROR_LEVEL:
            _remember_error(error_messages, fields[MESSAGE_FIELD:])

    if record_count == 0:
        return {'counts': {}, 'slow': 0, 'mean_ms': 0, 'errors': []}

    return {
        'counts': counts,
        'slow': slow_count,
        'mean_ms': round(total_ms / record_count, MEAN_DECIMAL_PLACES),
        'errors': error_messages[:MAX_REPORTED_ERRORS],
    }


def _is_ignored(line):
    """Return True for blank lines and comment lines."""
    return line == '' or line.startswith(COMMENT_PREFIX)


def _parse_record(line):
    """Validate a record line and return ``(level, duration_ms, fields)``.

    ``level`` is upper-cased; ``fields`` is the line split on single spaces.
    """
    fields = line.split(FIELD_SEPARATOR)
    if len(fields) < MIN_FIELDS:
        raise ValueError('bad line: ' + line)

    raw_level = fields[LEVEL_FIELD]
    level = raw_level.upper()
    if level not in KNOWN_LEVELS:
        raise ValueError('bad level: ' + raw_level)

    duration_ms = _parse_duration(fields[DURATION_FIELD])
    return level, duration_ms, fields


def _parse_duration(text):
    """Parse a non-negative integer duration in milliseconds."""
    try:
        duration_ms = int(text)
    except ValueError:
        raise ValueError('bad duration: ' + text)
    if duration_ms < 0:
        raise ValueError('bad duration: ' + text)
    return duration_ms


def _remember_error(error_messages, message_fields):
    """Append the truncated message to ``error_messages`` if not already present."""
    message = _truncate(FIELD_SEPARATOR.join(message_fields))
    if message not in error_messages:
        error_messages.append(message)


def _truncate(message):
    """Shorten ``message`` to the maximum length, ending it with an ellipsis."""
    if len(message) <= MAX_MESSAGE_LENGTH:
        return message
    keep = MAX_MESSAGE_LENGTH - len(ELLIPSIS)
    return message[:keep] + ELLIPSIS
