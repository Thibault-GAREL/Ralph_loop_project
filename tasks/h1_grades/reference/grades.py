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
