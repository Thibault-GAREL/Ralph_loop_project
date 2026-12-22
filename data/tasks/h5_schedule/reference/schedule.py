"""Meeting conflicts: same room or shared people at the same time, or too little time to change rooms."""

from itertools import combinations

TRAVEL_MINUTES = 15


def check_event(event):
    """Return the event after checking that it ends after it starts."""
    if event["end"] <= event["start"]:
        raise ValueError("bad event " + event["name"])
    return event


def overlap(first, second):
    """Return True when the two events share some time."""
    return first["start"] < second["end"] and second["start"] < first["end"]


def gap_minutes(first, second):
    """Return the minutes between two events that do not overlap."""
    if second["start"] >= first["end"]:
        return second["start"] - first["end"]
    return first["start"] - second["end"]


def reason(first, second):
    """Return why two events conflict ('room', 'people', 'travel'), or None."""
    same_room = first["room"] == second["room"]
    shared_people = set(first.get("people", [])) & set(second.get("people", []))
    if not (same_room or shared_people):
        return None
    if overlap(first, second):
        return "room" if same_room else "people"
    if not same_room and gap_minutes(first, second) < TRAVEL_MINUTES:
        return "travel"
    return None


def conflicts(events):
    """Return the sorted list of (name, name, reason) for every conflicting pair, names in order."""
    for event in events:
        check_event(event)
    found = []
    for first, second in combinations(events, 2):
        why = reason(first, second)
        if why:
            low, high = sorted([first["name"], second["name"]])
            found.append((low, high, why))
    return sorted(found)
