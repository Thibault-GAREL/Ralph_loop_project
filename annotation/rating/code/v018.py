"""Grade reporting for a class of students.

Each student is a dict with:
    name   -- the student's name (any value)
    marks  -- an iterable of marks, each between MIN_MARK and MAX_MARK
    bonus  -- optional; a truthy value adds BONUS_POINTS to the average

``report`` returns one ``(name, average, grade)`` tuple per student. Students
with a passing grade come first, followed by failing students; within each
group the input order is kept.
"""

MIN_MARK = 0
MAX_MARK = 20
BONUS_POINTS = 0.5
MIN_MARKS_FOR_FULL_GRADE = 3   # fewer marks than this gets PROVISIONAL_SUFFIX
DECIMAL_PLACES = 2
FAILING_GRADE = 'F'
PROVISIONAL_SUFFIX = '*'

# (lowest average earning the grade, grade letter), highest threshold first.
GRADE_BANDS = (
    (16, 'A'),
    (14, 'B'),
    (12, 'C'),
    (10, 'D'),
)


def _check_students_given(students):
    """Raise ValueError if no list of students was supplied."""
    if students is None:
        raise ValueError('no students')


def _average_mark(marks):
    """Return (average, number_of_marks) for a student's marks.

    Each mark is range-checked. An empty list gives an average of 0.
    """
    total = 0
    count = 0
    for mark in marks:
        if mark < MIN_MARK or mark > MAX_MARK:
            raise ValueError('bad mark')
        total = total + mark
        count = count + 1
    if count == 0:
        return 0, count
    return total / count, count


def _apply_bonus(average):
    """Add the bonus to an average, capping the result at MAX_MARK."""
    average = average + BONUS_POINTS
    if average > MAX_MARK:
        average = MAX_MARK
    return average


def _letter_grade(average):
    """Return the grade letter for an average, or FAILING_GRADE."""
    for threshold, letter in GRADE_BANDS:
        if average >= threshold:
            return letter
    return FAILING_GRADE


def _is_failing(grade):
    """Return True if a grade string denotes a failing result."""
    return grade.startswith(FAILING_GRADE)


def _report_student(student):
    """Build the (name, average, grade) tuple for one student dict."""
    if 'name' not in student or 'marks' not in student:
        raise ValueError('bad student')

    average, mark_count = _average_mark(student['marks'])
    if student.get('bonus'):
        average = _apply_bonus(average)
    average = round(average, DECIMAL_PLACES)

    grade = _letter_grade(average)
    if mark_count < MIN_MARKS_FOR_FULL_GRADE:
        grade = grade + PROVISIONAL_SUFFIX
    return (student['name'], average, grade)


def report(students):
    """Return (name, average, grade) tuples, passing students first.

    Raises ValueError for missing students, malformed student records,
    or marks outside MIN_MARK..MAX_MARK.
    """
    _check_students_given(students)
    rows = [_report_student(student) for student in students]
    passing = [row for row in rows if not _is_failing(row[2])]
    failing = [row for row in rows if _is_failing(row[2])]
    return passing + failing
