"""Grade reporting for a list of students and their marks.

Each mark is between MIN_MARK and MAX_MARK. A student's average is rounded to
two decimals, optionally boosted by a bonus (capped at MAX_MARK), and turned
into a letter grade. Students with fewer than MIN_MARKS_FOR_FULL_GRADE marks
get a '*' appended to their grade. Failing students ('F' grades) are listed
after everyone else.
"""

MIN_MARK = 0
MAX_MARK = 20
BONUS_POINTS = 0.5
MIN_MARKS_FOR_FULL_GRADE = 3
AVERAGE_DECIMALS = 2
FAIL_GRADE = 'F'
PARTIAL_MARKER = '*'

# (minimum average, letter) pairs, highest first. Anything below the last
# threshold gets FAIL_GRADE.
GRADE_THRESHOLDS = [
    (16, 'A'),
    (14, 'B'),
    (12, 'C'),
    (10, 'D'),
]


def report(students):
    """Return (name, average, grade) tuples for the given students.

    Passing students keep their input order, followed by failing students.

    Raises:
        ValueError: if students is None, a student lacks 'name' or 'marks',
            or a mark is outside [MIN_MARK, MAX_MARK].
    """
    if students is None:
        raise ValueError('no students')
    passing = []
    failing = []
    for student in students:
        result = _student_result(student)
        if _is_failing(result[2]):
            failing.append(result)
        else:
            passing.append(result)
    return passing + failing


def _student_result(student):
    """Validate one student and return its (name, average, grade) tuple."""
    _check_student_fields(student)
    marks = student['marks']
    for mark in marks:
        _check_mark(mark)
    average = _average(marks)
    if student.get('bonus'):
        average = _apply_bonus(average)
    average = round(average, AVERAGE_DECIMALS)
    grade = _letter_grade(average)
    if len(marks) < MIN_MARKS_FOR_FULL_GRADE:
        grade += PARTIAL_MARKER
    return (student['name'], average, grade)


def _check_student_fields(student):
    """Raise ValueError if the student is missing 'name' or 'marks'."""
    if 'name' not in student or 'marks' not in student:
        raise ValueError('bad student')


def _check_mark(mark):
    """Raise ValueError if the mark is outside the allowed range."""
    if mark < MIN_MARK or mark > MAX_MARK:
        raise ValueError('bad mark')


def _average(marks):
    """Return the arithmetic mean of marks, or 0 when there are none."""
    if not marks:
        return 0
    return sum(marks) / len(marks)


def _apply_bonus(average):
    """Add the bonus, capping the result at MAX_MARK."""
    return min(average + BONUS_POINTS, MAX_MARK)


def _letter_grade(average):
    """Map a numeric average to its letter grade."""
    for threshold, letter in GRADE_THRESHOLDS:
        if average >= threshold:
            return letter
    return FAIL_GRADE


def _is_failing(grade):
    """Return True if the grade (possibly with a '*' marker) is a fail."""
    return grade.startswith(FAIL_GRADE)
