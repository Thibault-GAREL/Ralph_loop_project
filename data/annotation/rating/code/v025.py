"""Detect scheduling conflicts between calendar events.

An event is a dict with keys:
    name   -- label used to order and report conflicts
    room   -- room identifier
    start, end -- numeric times, with end strictly greater than start
    people -- optional list of attendee identifiers

Three kinds of conflict are reported:
    'room'   -- two events overlap in time in the same room
    'people' -- two events overlap in time in different rooms and share an attendee
    'travel' -- two events in different rooms share an attendee and are
                separated by less than TRAVEL_GAP_MINUTES
"""

# Minimum minutes an attendee needs to walk between two rooms.
TRAVEL_GAP_MINUTES = 15

# Conflict kinds reported in each result tuple.
ROOM_CONFLICT = 'room'
PEOPLE_CONFLICT = 'people'
TRAVEL_CONFLICT = 'travel'


def conflicts(events):
    """Return a sorted list of (name_a, name_b, kind) tuples for all conflicting pairs.

    Each pair is ordered so that name_a sorts before name_b.
    Raises ValueError if any event has an end time not after its start time.
    """
    found = []
    for i in range(len(events)):
        first = events[i]
        _validate_event(first)
        for j in range(i + 1, len(events)):
            second = events[j]
            _validate_event(second)
            conflict = _classify_pair(first, second)
            if conflict is not None:
                found.append(conflict)
    found.sort()
    return found


def _validate_event(event):
    """Raise ValueError if the event does not end after it starts."""
    if event['end'] <= event['start']:
        raise ValueError('bad event ' + event['name'])


def _classify_pair(first, second):
    """Return (name_a, name_b, kind) for a conflicting pair of events, or None."""
    same_room = first['room'] == second['room']
    if not same_room and not _shares_person(first, second):
        return None

    kind = _conflict_kind(first, second, same_room)
    if kind is None:
        return None

    name_a, name_b = _ordered_names(first['name'], second['name'])
    return (name_a, name_b, kind)


def _conflict_kind(first, second, same_room):
    """Return the conflict kind for two events that may clash, or None if they do not."""
    if _overlaps_in_time(first, second):
        return ROOM_CONFLICT if same_room else PEOPLE_CONFLICT
    if not same_room and _gap_between(first, second) < TRAVEL_GAP_MINUTES:
        return TRAVEL_CONFLICT
    return None


def _shares_person(first, second):
    """Return True if the two events have at least one attendee in common."""
    people_first = set(first.get('people', []))
    people_second = set(second.get('people', []))
    return len(people_first & people_second) > 0


def _overlaps_in_time(first, second):
    """Return True if the two events intersect in time."""
    return first['start'] < second['end'] and second['start'] < first['end']


def _gap_between(first, second):
    """Return the time between two non-overlapping events, as a non-negative number."""
    if second['start'] >= first['end']:
        return second['start'] - first['end']
    return first['start'] - second['end']


def _ordered_names(name_a, name_b):
    """Return the two names as a tuple with the smaller one first."""
    if name_a < name_b:
        return (name_a, name_b)
    return (name_b, name_a)
