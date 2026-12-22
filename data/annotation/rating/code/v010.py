"""Grade report generation for students and their marks.

Each student is a mapping with a ``name`` and a list of ``marks``, and may set
``bonus`` to add a small bonus to the average. ``report`` returns one tuple per
student, ``(name, average, grade)``, with passing students listed before failing
ones.
"""

MIN_MARK = 0
MAX_MARK = 20
MAX_AVERAGE = 20
BONUS_POINTS = 0.5
AVERAGE_DECIMALS = 2
MIN_MARKS_FOR_FULL_GRADE = 3
PARTIAL_GRADE_SUFFIX = '*'
FAIL_GRADE = 'F'

# Lowest average for each passing grade, best grade first.
GRADE_THRESHOLDS = [
    (16, 'A'),
    (14, 'B'),
    (12, 'C'),
    (10, 'D'),
]


def _check_student_shape(student):
    """Raise ValueError if the student lacks a name or marks."""
    if 'name' not in student or 'marks' not in student:
        raise ValueError('bad student')


def _total_and_count(marks):
    """Validate each mark and return (sum of marks, number of marks)."""
    total = 0
    count = 0
    for mark in marks:
        if mark < MIN_MARK or mark > MAX_MARK:
            raise ValueError('bad mark')
        total = total + mark
        count = count + 1
    return total, count


def _average(total, count):
    """Return the mean mark, or 0 when there are no marks."""
    if count == 0:
        return 0
    return total / count


def _apply_bonus(average):
    """Add the bonus, capping the result at the maximum average."""
    average = average + BONUS_POINTS
    if average > MAX_AVERAGE:
        average = MAX_AVERAGE
    return average


def _letter_grade(average):
    """Map an average to its letter grade."""
    for threshold, letter in GRADE_THRESHOLDS:
        if average >= threshold:
            return letter
    return FAIL_GRADE


def _grade_with_marker(letter, count):
    """Append the partial-grade marker when there are too few marks."""
    if count < MIN_MARKS_FOR_FULL_GRADE:
        return letter + PARTIAL_GRADE_SUFFIX
    return letter


def _score_student(student):
    """Return the (name, average, grade) tuple for one student."""
    _check_student_shape(student)
    total, count = _total_and_count(student['marks'])
    average = _average(total, count)
    if student.get('bonus'):
        average = _apply_bonus(average)
    average = round(average, AVERAGE_DECIMALS)
    grade = _grade_with_marker(_letter_grade(average), count)
    return (student['name'], average, grade)


def _is_failing(result):
    """Return True if the (name, average, grade) result is a fail grade."""
    return result[2].startswith(FAIL_GRADE)


def _passing_first(scored):
    """Stable-partition results so failing grades come last."""
    passing = [row for row in scored if not _is_failing(row)]
    failing = [row for row in scored if _is_failing(row)]
    return passing + failing


def report(students):
    """Return (name, average, grade) tuples, passing students first.

    Raises ValueError if ``students`` is None, a student lacks a name or
    marks, or any mark is outside the allowed range.
    """
    if students is None:
        raise ValueError('no students')
    scored = [_score_student(student) for student in students]
    return _passing_first(scored)
