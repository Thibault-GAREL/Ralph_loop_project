"""Hard-to-test tasks: refactor legacy code for readability without changing its behaviour.

Readability is what the task asks for, and no unit test can check it. Visible and hidden tests
only check behaviour, so they already pass on the untouched code. The scoring compares the
agent's module with the ORIGINAL legacy code (the oracle) on random inputs, adds a structural
proxy of readability (short functions, docstrings, shallow nesting, magic values written once),
and the blind human rating of rubric.md stays the reference.
"""

SPECS = []

COMMON = '''
The public function{s} {names} must keep exactly the same behaviour, including error types and messages and the exact values returned.

The tests in `tests/` check the behaviour. Run them with `python3 -m unittest`.
'''


def prompt(module, goal, names):
    plural = "s" if len(names) > 1 else ""
    listed = ", ".join(f"`{n}`" for n in names)
    return (f"`{module}.py` was written in a hurry years ago. Refactor it so that a new team member can read "
            f"and maintain it: {goal}\n" + COMMON.format(s=plural, names=listed))


RUBRIC = """Human rating, blind to the run and the iteration. Score each item 0, 1 or 2. Done means a total of at least 8 out of 10 AND unchanged behaviour (scoring tests).
1. Names: variables, constants and functions say what they hold or do.
2. Structure: one responsibility per function, the main flow reads top to bottom.
3. Docstrings: every function says what it returns, in one useful sentence.
4. No duplication: rates, thresholds and repeated logic are written once.
5. Nesting: no block deeper than three levels, early exits where they help."""

GOAL = "clear names, small functions with docstrings, named constants instead of magic numbers, no duplicated logic, shallow nesting."

# ---------------------------------------------------------------------------------------
GRADES_LEGACY = r'''
def report(students):
    out = []
    if students is None:
        raise ValueError('no students')
    for s in students:
        if 'name' not in s or 'marks' not in s:
            raise ValueError('bad student')
        t = 0
        n = 0
        for m in s['marks']:
            if m < 0 or m > 20:
                raise ValueError('bad mark')
            t = t + m
            n = n + 1
        if n == 0:
            a = 0
        else:
            a = t / n
        if s.get('bonus'):
            a = a + 0.5
            if a > 20:
                a = 20
        a = round(a, 2)
        if a >= 16:
            g = 'A'
        else:
            if a >= 14:
                g = 'B'
            else:
                if a >= 12:
                    g = 'C'
                else:
                    if a >= 10:
                        g = 'D'
                    else:
                        g = 'F'
        if n < 3:
            g = g + '*'
        out.append((s['name'], a, g))
    out2 = []
    for x in out:
        if x[2][0] != 'F':
            out2.append(x)
    for x in out:
        if x[2][0] == 'F':
            out2.append(x)
    return out2
'''
SPECS.append(dict(
    id="h1_grades", type="hard_to_test", title="Refactor a legacy grade report",
    why="Behaviour is easy to keep, readability is the real goal and only a human can judge it.",
    module="grades", names=["report"], prompt=prompt("grades", GOAL, ["report"]),
    stub=GRADES_LEGACY, oracle=GRADES_LEGACY,
    reference=r'''
"""Grade report: average of marks out of 20, optional bonus, letter grade, failing students last."""

MAX_MARK = 20
BONUS = 0.5
MIN_MARKS_FOR_CONFIDENCE = 3
GRADE_THRESHOLDS = [(16, "A"), (14, "B"), (12, "C"), (10, "D")]
FAILING_GRADE = "F"


def check_student(student):
    """Return the student's marks after checking the record and every mark."""
    if "name" not in student or "marks" not in student:
        raise ValueError("bad student")
    for mark in student["marks"]:
        if mark < 0 or mark > MAX_MARK:
            raise ValueError("bad mark")
    return list(student["marks"])


def average(marks, has_bonus):
    """Return the average mark, bonus included and capped at the maximum, rounded to 2 decimals."""
    mean = sum(marks) / len(marks) if marks else 0
    if has_bonus:
        mean = min(mean + BONUS, MAX_MARK)
    return round(mean, 2)


def letter(mean, mark_count):
    """Return the letter grade, with a star when too few marks were given."""
    grade = next((g for threshold, g in GRADE_THRESHOLDS if mean >= threshold), FAILING_GRADE)
    return grade + "*" if mark_count < MIN_MARKS_FOR_CONFIDENCE else grade


def report(students):
    """Return (name, average, grade) for each student, passing students first, order kept."""
    if students is None:
        raise ValueError("no students")
    rows = []
    for student in students:
        marks = check_student(student)
        mean = average(marks, student.get("bonus"))
        rows.append((student["name"], mean, letter(mean, len(marks))))
    passing = [row for row in rows if not row[2].startswith(FAILING_GRADE)]
    failing = [row for row in rows if row[2].startswith(FAILING_GRADE)]
    return passing + failing
''',
    visible=[
        ("basic", "return report([{'name': 'ana', 'marks': [15, 17, 16]}, {'name': 'bo', 'marks': [8, 9, 7]}])"),
        ("bonus_capped", "return report([{'name': 'cy', 'marks': [20, 20, 20], 'bonus': True}])"),
        ("star_few_marks", "return report([{'name': 'di', 'marks': [12]}])"),
        ("bad_mark", "return report([{'name': 'ed', 'marks': [21]}])"),
    ],
    hidden=[
        ("failing_moved_last", "return report([{'name': 'f', 'marks': [2, 3, 4]}, {'name': 'g', 'marks': [10, 10, 10]}])"),
        ("no_marks", "return report([{'name': 'h', 'marks': []}])"),
        ("missing_name", "return report([{'marks': [10]}])"),
        ("none", "return report(None)"),
    ],
    gen=r'''
def gen(rng):
    students = []
    for k in range(rng.randint(0, 5)):
        student = {"name": f"s{k}", "marks": [rng.choice([0, 7, 9.5, 10, 11.75, 12, 13.99, 14, 15.5, 16, 19, 20])
                                               for _ in range(rng.randint(0, 5))]}
        if rng.random() < 0.3:
            student["bonus"] = rng.choice([True, False, 1, 0])
        if rng.random() < 0.03:
            student = rng.choice([{"name": "x"}, {"name": "y", "marks": [25]}, {"name": "z", "marks": [-1]}])
        students.append(student)
    return f"return report({students!r})"
''',
    structure={"once": ["0.5", "16", "14", "12"]},
    mutants={"bonus_not_capped": [("        mean = min(mean + BONUS, MAX_MARK)", "        mean = mean + BONUS")]},
    rubric=RUBRIC,
))

# ---------------------------------------------------------------------------------------
SHIPPING_LEGACY = r'''
def quote(parcel):
    if parcel is None:
        raise ValueError('no parcel')
    w = parcel.get('weight')
    if w is None or w <= 0:
        raise ValueError('bad weight')
    d = parcel.get('dest', 'FR')
    if d == 'FR':
        if w <= 1:
            p = 490
        elif w <= 5:
            p = 790
        elif w <= 20:
            p = 1490
        else:
            raise ValueError('too heavy')
    elif d == 'BE' or d == 'DE' or d == 'ES' or d == 'IT':
        if w <= 1:
            p = 990
        elif w <= 5:
            p = 1590
        elif w <= 20:
            p = 2990
        else:
            raise ValueError('too heavy')
    else:
        raise ValueError('bad dest')
    if parcel.get('express'):
        if d == 'FR':
            p = p + 500
        else:
            p = p + 1200
    if parcel.get('insured'):
        v = parcel.get('value', 0)
        if v > 0:
            i = v * 2 // 100
            if i < 100:
                i = 100
            p = p + i
    if parcel.get('fragile'):
        p = p + 300
    return p
'''
SPECS.append(dict(
    id="h2_shipping", type="hard_to_test", title="Refactor a legacy shipping quote",
    why="Nested weight brackets and duplicated price tables: readability is the goal, tests only see prices.",
    module="shipping", names=["quote"], prompt=prompt("shipping", GOAL, ["quote"]),
    stub=SHIPPING_LEGACY, oracle=SHIPPING_LEGACY,
    reference=r'''
"""Shipping quotes in cents: a price per weight bracket and zone, plus options."""

WEIGHT_BRACKETS = [1, 5, 20]
PRICES = {"domestic": [490, 790, 1490], "europe": [990, 1590, 2990]}
ZONES = {"FR": "domestic", "BE": "europe", "DE": "europe", "ES": "europe", "IT": "europe"}
EXPRESS_FEE = {"domestic": 500, "europe": 1200}
INSURANCE_PERCENT = 2
MIN_INSURANCE = 100
FRAGILE_FEE = 300


def base_price(weight, zone):
    """Return the price of the first weight bracket that fits, or raise if the parcel is too heavy."""
    for limit, price in zip(WEIGHT_BRACKETS, PRICES[zone]):
        if weight <= limit:
            return price
    raise ValueError("too heavy")


def insurance(value):
    """Return the insurance fee: a percentage of the declared value, with a minimum, 0 without value."""
    if value <= 0:
        return 0
    return max(value * INSURANCE_PERCENT // 100, MIN_INSURANCE)


def zone_of(destination):
    """Return the shipping zone of a destination country, or raise for an unknown one."""
    if destination not in ZONES:
        raise ValueError("bad dest")
    return ZONES[destination]


def quote(parcel):
    """Return the price in cents for a parcel and its options."""
    if parcel is None:
        raise ValueError("no parcel")
    weight = parcel.get("weight")
    if weight is None or weight <= 0:
        raise ValueError("bad weight")
    zone = zone_of(parcel.get("dest", "FR"))
    price = base_price(weight, zone)
    if parcel.get("express"):
        price += EXPRESS_FEE[zone]
    if parcel.get("insured"):
        price += insurance(parcel.get("value", 0))
    if parcel.get("fragile"):
        price += FRAGILE_FEE
    return price
''',
    visible=[
        ("domestic", "return quote({'weight': 2})"),
        ("europe_express", "return quote({'weight': 0.5, 'dest': 'DE', 'express': True})"),
        ("insured_minimum", "return quote({'weight': 1, 'insured': True, 'value': 1000})"),
        ("too_heavy", "return quote({'weight': 21})"),
    ],
    hidden=[
        ("bad_destination_order", "return quote({'weight': 25, 'dest': 'US'})"),
        ("insured_without_value", "return quote({'weight': 3, 'insured': True})"),
        ("everything", "return quote({'weight': 20, 'dest': 'IT', 'express': 1, 'insured': 1, 'value': 99999, 'fragile': 1})"),
        ("zero_weight", "return quote({'weight': 0})"),
    ],
    gen=r'''
def gen(rng):
    parcel = {"weight": rng.choice([0.1, 1, 1.01, 3, 5, 5.5, 20, 20.5, 0, -1])}
    if rng.random() < 0.8:
        parcel["dest"] = rng.choice(["FR", "BE", "DE", "ES", "IT", "US", "fr"])
    for option in ("express", "insured", "fragile"):
        if rng.random() < 0.4:
            parcel[option] = rng.choice([True, False, 1])
    if rng.random() < 0.5:
        parcel["value"] = rng.choice([0, 1, 4999, 5000, 5049, 12345, -10])
    if rng.random() < 0.02:
        parcel = rng.choice([None, {}, {"dest": "FR"}])
    return f"return quote({parcel!r})"
''',
    structure={"once": ["1490", "2990", "1200", "300"]},
    mutants={"insurance_minimum_dropped": [("return max(value * INSURANCE_PERCENT // 100, MIN_INSURANCE)", "return value * INSURANCE_PERCENT // 100")]},
    rubric=RUBRIC,
))

# ---------------------------------------------------------------------------------------
PASSWORD_LEGACY = r'''
def check(pw, user=None):
    e = []
    if not isinstance(pw, str):
        raise TypeError('password must be a string')
    if len(pw) < 12:
        e.append('too short')
    if len(pw) > 64:
        e.append('too long')
    a = 0
    b = 0
    c = 0
    d = 0
    for ch in pw:
        if ch.isupper():
            a = 1
        elif ch.islower():
            b = 1
        elif ch.isdigit():
            c = 1
        else:
            d = 1
    if a + b + c + d < 3:
        e.append('needs 3 kinds of characters')
    for i in range(len(pw) - 2):
        if pw[i] == pw[i + 1] and pw[i + 1] == pw[i + 2]:
            e.append('repeated characters')
            break
    if user:
        if user.lower() in pw.lower():
            e.append('contains user name')
    for w in ['password', 'azerty', 'qwerty', '123456']:
        if w in pw.lower():
            e.append('common word')
            break
    if len(e) == 0:
        if len(pw) >= 16 and a + b + c + d == 4:
            return ('strong', [])
        return ('ok', [])
    return ('weak', e)
'''
SPECS.append(dict(
    id="h3_password", type="hard_to_test", title="Refactor a legacy password checker",
    why="Opaque flags (a, b, c, d) and a long function: only a reader can tell if it became clear.",
    module="password", names=["check"], prompt=prompt("password", GOAL, ["check"]),
    stub=PASSWORD_LEGACY, oracle=PASSWORD_LEGACY,
    reference=r'''
"""Password policy: list the problems of a password, or rate it ok or strong."""

MIN_LENGTH = 12
MAX_LENGTH = 64
STRONG_LENGTH = 16
MIN_KINDS = 3
ALL_KINDS = 4
COMMON_WORDS = ["password", "azerty", "qwerty", "123456"]


def kind_of(char):
    """Return the kind of a character: upper, lower, digit or other."""
    if char.isupper():
        return "upper"
    if char.islower():
        return "lower"
    if char.isdigit():
        return "digit"
    return "other"


def has_triple(password):
    """Return True when the same character appears three times in a row."""
    return any(password[i] == password[i + 1] == password[i + 2] for i in range(len(password) - 2))


def problems(password, user, kinds):
    """Return the list of policy problems, in the order they are checked."""
    found = []
    if len(password) < MIN_LENGTH:
        found.append("too short")
    if len(password) > MAX_LENGTH:
        found.append("too long")
    if kinds < MIN_KINDS:
        found.append("needs 3 kinds of characters")
    if has_triple(password):
        found.append("repeated characters")
    if user and user.lower() in password.lower():
        found.append("contains user name")
    if any(word in password.lower() for word in COMMON_WORDS):
        found.append("common word")
    return found


def check(pw, user=None):
    """Return ('weak', problems), ('ok', []) or ('strong', []) for a password."""
    if not isinstance(pw, str):
        raise TypeError("password must be a string")
    kinds = len({kind_of(char) for char in pw})
    found = problems(pw, user, kinds)
    if found:
        return ("weak", found)
    if len(pw) >= STRONG_LENGTH and kinds == ALL_KINDS:
        return ("strong", [])
    return ("ok", [])
''',
    visible=[
        ("weak_many_problems", "return check('aaapassword')"),
        ("ok", "return check('Correct-Horse1')"),
        ("strong", "return check('Correct-Horse-Battery-9')"),
        ("user_name", "return check('Bob-Builder-2026', user='bob')"),
    ],
    hidden=[
        ("too_long", "return check('Ab1-' * 17)"),
        ("three_kinds_no_other", "return check('Abcdefghijk1')"),
        ("two_kinds", "return check('abcdefghijkl1')"),
        ("not_a_string", "return check(12345678901234)"),
    ],
    gen=r'''
def gen(rng):
    pieces = ["a", "B", "7", "-", "é", "É", "٣", "aaa", "password", "QWERTY", "bob", "x" * 10, "Zz9!", " "]
    pw = "".join(rng.choice(pieces) for _ in range(rng.randint(0, 9)))
    user = rng.choice([None, None, "bob", "", "BOB", "x"])
    if rng.random() < 0.02:
        return "return check(None)"
    return f"return check({pw!r}, user={user!r})"
''',
    structure={"once": ["64", "qwerty"]},
    mutants={"triple_counts_pairs": [("return any(password[i] == password[i + 1] == password[i + 2] for i in range(len(password) - 2))",
                                      "return any(password[i] == password[i + 1] for i in range(len(password) - 1))")]},
    rubric=RUBRIC,
))

# ---------------------------------------------------------------------------------------
RESTOCK_LEGACY = r'''
def plan(stock, sales, lead=7):
    r = []
    if lead < 1:
        raise ValueError('bad lead time')
    for k in sorted(stock):
        q = stock[k]
        if q < 0:
            raise ValueError('negative stock')
        s = sales.get(k, [])
        if len(s) == 0:
            avg = 0
        else:
            if len(s) > 28:
                s = s[-28:]
            t = 0
            for x in s:
                t = t + x
            avg = t / len(s)
        need = avg * lead
        safety = avg * 3
        if q < need + safety:
            o = need + safety - q
            o = int(o) + (1 if o != int(o) else 0)
            if o < 5:
                o = 5
            if o % 5 != 0:
                o = o + (5 - o % 5)
            if avg * lead > q:
                pri = 'urgent'
            else:
                pri = 'normal'
            r.append({'sku': k, 'order': o, 'priority': pri})
    r2 = [x for x in r if x['priority'] == 'urgent']
    r3 = [x for x in r if x['priority'] != 'urgent']
    return r2 + r3
'''
SPECS.append(dict(
    id="h4_restock", type="hard_to_test", title="Refactor a legacy restock planner",
    why="Rounding steps and priorities are buried in one function, which only a reader can judge.",
    module="restock", names=["plan"], prompt=prompt("restock", GOAL, ["plan"]),
    stub=RESTOCK_LEGACY, oracle=RESTOCK_LEGACY,
    reference=r'''
"""Restock plan: order enough to cover the lead time plus a safety margin, urgent orders first."""

import math

SALES_WINDOW_DAYS = 28
SAFETY_DAYS = 3
MIN_ORDER = 5
ORDER_MULTIPLE = 5


def daily_average(history):
    """Return the mean daily sales over the most recent window, 0 without history."""
    recent = history[-SALES_WINDOW_DAYS:]
    return sum(recent) / len(recent) if recent else 0


def order_size(shortfall):
    """Return the shortfall rounded up to a whole unit, then to the order minimum and multiple."""
    units = max(math.ceil(shortfall), MIN_ORDER)
    return units + (-units % ORDER_MULTIPLE)


def plan_item(sku, on_hand, history, lead):
    """Return the order for one item, or None when its stock is enough."""
    if on_hand < 0:
        raise ValueError("negative stock")
    average = daily_average(history)
    lead_need = average * lead
    target = lead_need + average * SAFETY_DAYS
    if on_hand >= target:
        return None
    priority = "urgent" if lead_need > on_hand else "normal"
    return {"sku": sku, "order": order_size(target - on_hand), "priority": priority}


def plan(stock, sales, lead=7):
    """Return the orders to place, urgent ones first, each group sorted by sku."""
    if lead < 1:
        raise ValueError("bad lead time")
    orders = [plan_item(sku, stock[sku], sales.get(sku, []), lead) for sku in sorted(stock)]
    orders = [order for order in orders if order]
    urgent = [order for order in orders if order["priority"] == "urgent"]
    return urgent + [order for order in orders if order["priority"] != "urgent"]
''',
    visible=[
        ("urgent_and_normal", "return plan({'a': 2, 'b': 30}, {'a': [3, 3, 3], 'b': [4, 4]})"),
        ("enough_stock", "return plan({'a': 100}, {'a': [1, 2]})"),
        ("minimum_order", "return plan({'a': 0}, {'a': [0.1]}, lead=2)"),
        ("bad_lead", "return plan({}, {}, lead=0)"),
    ],
    hidden=[
        ("window_of_28_days", "return plan({'a': 10}, {'a': [100] * 10 + [1] * 28})"),
        ("no_history", "return plan({'a': 0}, {})"),
        ("negative_stock", "return plan({'a': -1}, {'a': [1]})"),
        ("rounding_to_multiple", "return plan({'a': 1}, {'a': [1.3]}, lead=5)"),
    ],
    gen=r'''
def gen(rng):
    skus = rng.sample(["p", "q", "r", "s", "t"], rng.randint(0, 4))
    stock = {k: rng.choice([0, 1, 4, 10, 25, 60, 200]) for k in skus}
    sales = {k: [rng.choice([0, 0.5, 1, 2, 3.3, 7, 12]) for _ in range(rng.choice([0, 1, 5, 28, 35]))]
             for k in skus if rng.random() < 0.85}
    lead = rng.choice([1, 2, 7, 7, 14]) if rng.random() > 0.03 else 0
    if rng.random() < 0.02:
        stock["z"] = -3
    return f"return plan({stock!r}, {sales!r}, lead={lead})"
''',
    structure={"once": ["28"]},
    mutants={"whole_history": [("recent = history[-SALES_WINDOW_DAYS:]", "recent = history")]},
    rubric=RUBRIC,
))

# ---------------------------------------------------------------------------------------
SCHEDULE_LEGACY = r'''
def conflicts(events):
    out = []
    for i in range(len(events)):
        e1 = events[i]
        if e1['end'] <= e1['start']:
            raise ValueError('bad event ' + e1['name'])
        for j in range(i + 1, len(events)):
            e2 = events[j]
            if e2['end'] <= e2['start']:
                raise ValueError('bad event ' + e2['name'])
            if e1['room'] == e2['room'] or (len(set(e1.get('people', [])) & set(e2.get('people', []))) > 0):
                if e1['start'] < e2['end'] and e2['start'] < e1['end']:
                    if e1['room'] == e2['room']:
                        why = 'room'
                    else:
                        why = 'people'
                    if e1['name'] < e2['name']:
                        out.append((e1['name'], e2['name'], why))
                    else:
                        out.append((e2['name'], e1['name'], why))
                elif e1['room'] != e2['room']:
                    gap = e2['start'] - e1['end'] if e2['start'] >= e1['end'] else e1['start'] - e2['end']
                    if gap < 15:
                        if e1['name'] < e2['name']:
                            out.append((e1['name'], e2['name'], 'travel'))
                        else:
                            out.append((e2['name'], e1['name'], 'travel'))
    out.sort()
    return out
'''
SPECS.append(dict(
    id="h5_schedule", type="hard_to_test", title="Refactor a legacy meeting conflict finder",
    why="Overlap, shared people and travel time are tangled in nested loops and duplicated ordering code.",
    module="schedule", names=["conflicts"], prompt=prompt("schedule", GOAL, ["conflicts"]),
    stub=SCHEDULE_LEGACY, oracle=SCHEDULE_LEGACY,
    reference=r'''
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
''',
    visible=[
        ("same_room", "return conflicts([{'name': 'a', 'room': 1, 'start': 0, 'end': 60}, {'name': 'b', 'room': 1, 'start': 30, 'end': 90}])"),
        ("shared_person", "return conflicts([{'name': 'b', 'room': 1, 'start': 0, 'end': 60, 'people': ['zoe']}, {'name': 'a', 'room': 2, 'start': 59, 'end': 90, 'people': ['zoe']}])"),
        ("travel", "return conflicts([{'name': 'a', 'room': 1, 'start': 0, 'end': 60, 'people': ['x']}, {'name': 'b', 'room': 2, 'start': 70, 'end': 90, 'people': ['x']}])"),
        ("bad_event", "return conflicts([{'name': 'a', 'room': 1, 'start': 10, 'end': 10}, {'name': 'b', 'room': 1, 'start': 0, 'end': 5}])"),
    ],
    hidden=[
        ("back_to_back_same_room", "return conflicts([{'name': 'a', 'room': 1, 'start': 0, 'end': 60}, {'name': 'b', 'room': 1, 'start': 60, 'end': 90}])"),
        ("enough_travel_time", "return conflicts([{'name': 'a', 'room': 1, 'start': 0, 'end': 60, 'people': ['x']}, {'name': 'b', 'room': 2, 'start': 75, 'end': 90, 'people': ['x']}])"),
        ("single_bad_event", "return conflicts([{'name': 'a', 'room': 1, 'start': 5, 'end': 1}])"),
        ("no_shared_people", "return conflicts([{'name': 'a', 'room': 1, 'start': 0, 'end': 60}, {'name': 'b', 'room': 2, 'start': 0, 'end': 60}])"),
    ],
    gen=r'''
def gen(rng):
    events = []
    for k in range(rng.randint(0, 5)):
        start = rng.choice([0, 30, 55, 60, 70, 74, 75, 90, 120])
        event = {"name": rng.choice("abcdef") + str(k), "room": rng.choice([1, 2, 3]), "start": start,
                 "end": start + rng.choice([10, 30, 60]) if rng.random() > 0.04 else start}
        if rng.random() < 0.6:
            event["people"] = rng.sample(["x", "y", "z"], rng.randint(0, 2))
        events.append(event)
    return f"return conflicts({events!r})"
''',
    structure={"once": ["15"]},
    mutants={"travel_also_same_room": [("if not same_room and gap_minutes(first, second) < TRAVEL_MINUTES:", "if gap_minutes(first, second) < TRAVEL_MINUTES:")]},
    rubric=RUBRIC,
))

# ---------------------------------------------------------------------------------------
LOGS_LEGACY = r'''
def summarize(lines):
    c = {}
    errs = []
    slow = 0
    tot = 0
    n = 0
    for l in lines:
        l = l.strip()
        if l == '' or l[0] == '#':
            continue
        p = l.split(' ')
        if len(p) < 4:
            raise ValueError('bad line: ' + l)
        lvl = p[1].upper()
        if lvl not in ('DEBUG', 'INFO', 'WARN', 'ERROR'):
            raise ValueError('bad level: ' + p[1])
        if lvl in c:
            c[lvl] = c[lvl] + 1
        else:
            c[lvl] = 1
        try:
            ms = int(p[2])
        except ValueError:
            raise ValueError('bad duration: ' + p[2])
        if ms < 0:
            raise ValueError('bad duration: ' + p[2])
        tot = tot + ms
        n = n + 1
        if ms > 1000:
            slow = slow + 1
        if lvl == 'ERROR':
            msg = ' '.join(p[3:])
            if len(msg) > 40:
                msg = msg[:37] + '...'
            if msg not in errs:
                errs.append(msg)
    if n == 0:
        return {'counts': {}, 'slow': 0, 'mean_ms': 0, 'errors': []}
    return {'counts': c, 'slow': slow, 'mean_ms': round(tot / n, 1), 'errors': errs[:5]}
'''
SPECS.append(dict(
    id="h6_logs", type="hard_to_test", title="Refactor a legacy log summarizer",
    why="Parsing, validation and aggregation are mixed in one loop with one-letter names.",
    module="logsummary", names=["summarize"], prompt=prompt("logsummary", GOAL, ["summarize"]),
    stub=LOGS_LEGACY, oracle=LOGS_LEGACY,
    reference=r'''
"""Log summary: counts per level, slow requests, mean duration and the first distinct errors."""

LEVELS = ("DEBUG", "INFO", "WARN", "ERROR")
SLOW_MS = 1000
MAX_MESSAGE = 40
MAX_ERRORS = 5
ELLIPSIS = "..."


def parse_line(line):
    """Return (level, duration in ms, message) for one log line, or raise ValueError."""
    parts = line.split(" ")
    if len(parts) < 4:
        raise ValueError("bad line: " + line)
    level = parts[1].upper()
    if level not in LEVELS:
        raise ValueError("bad level: " + parts[1])
    try:
        duration = int(parts[2])
    except ValueError:
        raise ValueError("bad duration: " + parts[2])
    if duration < 0:
        raise ValueError("bad duration: " + parts[2])
    return level, duration, " ".join(parts[3:])


def shorten(message):
    """Return the message cut to the maximum length, with an ellipsis when it was cut."""
    if len(message) <= MAX_MESSAGE:
        return message
    return message[:MAX_MESSAGE - len(ELLIPSIS)] + ELLIPSIS


def summarize(lines):
    """Return counts per level, slow request count, mean duration and up to 5 distinct errors."""
    counts, errors, durations = {}, [], []
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        level, duration, message = parse_line(line)
        counts[level] = counts.get(level, 0) + 1
        durations.append(duration)
        if level == "ERROR" and shorten(message) not in errors:
            errors.append(shorten(message))
    return summary(counts, durations, errors)


def summary(counts, durations, errors):
    """Return the summary dict, with zeros and empty lists when no line was counted."""
    if not durations:
        return {"counts": {}, "slow": 0, "mean_ms": 0, "errors": []}
    slow = sum(1 for d in durations if d > SLOW_MS)
    return {"counts": counts, "slow": slow, "mean_ms": round(sum(durations) / len(durations), 1),
            "errors": errors[:MAX_ERRORS]}
''',
    visible=[
        ("basic", "return summarize(['t1 info 120 started', 't2 ERROR 1500 disk full', '# comment', ''])"),
        ("long_error_cut", "return summarize(['t1 error 10 ' + 'x' * 50])"),
        ("bad_level", "return summarize(['t1 TRACE 5 hello'])"),
        ("empty", "return summarize([])"),
    ],
    hidden=[
        ("duplicate_errors_once", "return summarize(['a ERROR 1 boom', 'b ERROR 2 boom', 'c error 3 other'])"),
        ("negative_duration", "return summarize(['a INFO -5 x'])"),
        ("short_line", "return summarize(['a INFO 5'])"),
        ("six_errors_kept_five", "return summarize([f't ERROR 1 e{k}' for k in range(6)])"),
    ],
    gen=r'''
def gen(rng):
    lines = []
    for _ in range(rng.randint(0, 8)):
        level = rng.choice(["info", "INFO", "debug", "WARN", "error", "ERROR", "Error"])
        duration = rng.choice(["0", "5", "999", "1000", "1001", "2500", "12"])
        message = rng.choice(["ok", "disk full", "timeout on db", "x" * 41, "y" * 37 + "zzz", "a b  c"])
        lines.append(f"t{rng.randint(0, 9)} {level} {duration} {message}")
    if rng.random() < 0.3:
        lines.insert(rng.randint(0, len(lines)), rng.choice(["", "   ", "# note", "#"]))
    if rng.random() < 0.04:
        lines.append(rng.choice(["t1 TRACE 5 x", "t1 INFO five x", "t1 INFO -1 x", "t1 INFO 5", "t1  INFO 5 x"]))
    return f"return summarize({lines!r})"
''',
    structure={"once": ["1000", "40"]},
    mutants={"slow_includes_1000": [("slow = sum(1 for d in durations if d > SLOW_MS)", "slow = sum(1 for d in durations if d >= SLOW_MS)")]},
    rubric=RUBRIC,
))
