"""Detect conflicts between calendar events.

An event is a dict with keys:
    name   -- str, unique label used for ordering and reporting
    room   -- any hashable room identifier
    start  -- number, start time
    end    -- number, end time (must be greater than start)
    people -- optional list of attendee identifiers

Two events can conflict in three ways:
    room   -- same room and overlapping times
    people -- a shared attendee and overlapping times in different rooms
    travel -- a shared attendee in different rooms with less than
              MIN_TRAVEL_GAP between the end of one and the start of the other
"""

ROOM_CONFLICT = 'room'
PEOPLE_CONFLICT = 'people'
TRAVEL_CONFLICT = 'travel'

# Minimum time needed to move between rooms; gaps below this are flagged.
MIN_TRAVEL_GAP = 15


def conflicts(events):
    """Return a sorted list of (name_a, name_b, reason) tuples for all conflicts.

    Within each tuple, name_a sorts before name_b. Raises ValueError if any
    event has an end time that is not after its start time.
    """
    found = []
    for index, first in enumerate(events):
        _validate(first)
        for later in events[index + 1:]:
            _validate(later)
            reason = _classify(first, later)
            if reason is not None:
                found.append(_label(first, later, reason))
    found.sort()
    return found


def _validate(event):
    """Raise ValueError if the event does not end after it starts."""
    if event['end'] <= event['start']:
        raise ValueError('bad event ' + event['name'])


def _shares_person(first, second):
    """Return True if the two events have at least one attendee in common."""
    return bool(set(first.get('people', [])) & set(second.get('people', [])))


def _overlaps(first, second):
    """Return True if the two time intervals overlap."""
    return first['start'] < second['end'] and second['start'] < first['end']


def _gap_between(first, second):
    """Return the time between the end of one event and the start of the other.

    Assumes the events do not overlap.
    """
    if second['start'] >= first['end']:
        return second['start'] - first['end']
    return first['start'] - second['end']


def _classify(first, second):
    """Return the conflict reason for two events, or None if they do not conflict."""
    same_room = first['room'] == second['room']
    if same_room:
        if _overlaps(first, second):
            return ROOM_CONFLICT
        return None
    if not _shares_person(first, second):
        return None
    if _overlaps(first, second):
        return PEOPLE_CONFLICT
    if _gap_between(first, second) < MIN_TRAVEL_GAP:
        return TRAVEL_CONFLICT
    return None


def _label(first, second, reason):
    """Build the (name_a, name_b, reason) tuple with names in sorted order."""
    if first['name'] < second['name']:
        return (first['name'], second['name'], reason)
    return (second['name'], first['name'], reason)
