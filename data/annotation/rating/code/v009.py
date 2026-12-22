"""Detect conflicts between calendar events.

Each event is a dict with the keys:

* ``name``   -- a string identifying the event.
* ``room``   -- the room the event takes place in.
* ``start`` / ``end`` -- numeric times, with ``end`` strictly after ``start``.
* ``people`` -- optional list of attendees (defaults to nobody).

Three kinds of conflict are reported:

* ``'room'``   -- two overlapping events in the same room.
* ``'people'`` -- two overlapping events in different rooms sharing an attendee.
* ``'travel'`` -- two non-overlapping events in different rooms, sharing an
  attendee, with less than ``TRAVEL_GAP_LIMIT`` between them.
"""

# Minimum gap between two events in different rooms (shared attendee) before
# the attendee is considered to have no time to travel between them.
TRAVEL_GAP_LIMIT = 15

ROOM_CONFLICT = 'room'
PEOPLE_CONFLICT = 'people'
TRAVEL_CONFLICT = 'travel'


def conflicts(events):
    """Return a sorted list of ``(name_a, name_b, kind)`` conflict tuples.

    ``name_a`` is always alphabetically before ``name_b``.

    Raises ``ValueError`` if an event does not end after it starts.
    """
    found = []
    for i in range(len(events)):
        first = events[i]
        _check_event(first)
        for j in range(i + 1, len(events)):
            second = events[j]
            _check_event(second)
            found.extend(_pair_conflicts(first, second))
    found.sort()
    return found


def _check_event(event):
    """Raise ``ValueError`` if the event's end is not after its start."""
    if event['end'] <= event['start']:
        raise ValueError('bad event ' + event['name'])


def _people(event):
    """Return the set of attendees of an event (empty if none are listed)."""
    return set(event.get('people', []))


def _pair_conflicts(first, second):
    """Return the conflict tuples (zero or one) between two valid events."""
    same_room = first['room'] == second['room']
    if not same_room and not (_people(first) & _people(second)):
        return []

    if _overlaps(first, second):
        kind = ROOM_CONFLICT if same_room else PEOPLE_CONFLICT
    elif first['room'] != second['room'] and _gap(first, second) < TRAVEL_GAP_LIMIT:
        kind = TRAVEL_CONFLICT
    else:
        return []
    return [_ordered_pair(first, second, kind)]


def _overlaps(first, second):
    """Return True if the two events' time intervals overlap."""
    return first['start'] < second['end'] and second['start'] < first['end']


def _gap(first, second):
    """Return the time between two non-overlapping events."""
    if second['start'] >= first['end']:
        return second['start'] - first['end']
    return first['start'] - second['end']


def _ordered_pair(first, second, kind):
    """Return ``(name, name, kind)`` with the names in alphabetical order."""
    if first['name'] < second['name']:
        return (first['name'], second['name'], kind)
    return (second['name'], first['name'], kind)
