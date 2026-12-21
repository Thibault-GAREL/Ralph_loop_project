# Plan: Calendar arithmetic without datetime, built in eight steps

- [ ] Step 1: parsing dates

A date is a tuple `(year, month, day)` of `int`. Valid dates go from `(1, 1, 1)` to `(9999, 12, 31)` in the Gregorian calendar: February has 29 days in a leap year, a year divisible by 4, except years divisible by 100 that are not divisible by 400 (1900 is not a leap year, 2000 is).
`parse(text)` reads `"YYYY-MM-DD"`: exactly 4, 2 and 2 ASCII digits separated by `-`, and returns the date. A text that is not a `str`, has another shape or gives an invalid date raises `ValueError`.

- [ ] Step 2: day of the week

`weekday(date)` returns `0` for Monday up to `6` for Sunday. From now on, every function that takes a date raises `ValueError` if it is not a valid date tuple (a tuple of three `int`, not `bool`, that is a valid date). January 1st of year 1 was a Monday.

- [ ] Step 3: adding days

`add_days(date, n)` returns the date `n` days later (`n` is an `int`, not a `bool`, and may be negative or zero). A result outside the valid range raises `ValueError`.

- [ ] Step 4: days between two dates

`days_between(a, b)` returns the number of days from `a` to `b`, negative when `b` is before `a`.

- [ ] Step 5: adding months

`add_months(date, n)` moves the month by `n` (an `int`, may be negative), changing the year when needed. If the day does not exist in the new month, it becomes the last day of that month (`(2024, 1, 31)` plus one month is `(2024, 2, 29)`). A result outside the valid range raises `ValueError`.

- [ ] Step 6: ISO weeks

`iso_week(date)` returns `(iso_year, week, iso_weekday)` of ISO 8601: weeks start on Monday (`iso_weekday` 1) and end on Sunday (7), week 1 is the week that contains the first Thursday of the year, so the first days of January can belong to the last week of the previous ISO year, and the last days of December to week 1 of the next one.

- [ ] Step 7: formatting

`format(date, pattern)` copies `pattern` (a `str`, else `ValueError`) and replaces each directive: `%Y` year on 4 digits, `%m` month and `%d` day on 2 digits, `%j` day of the year on 3 digits, `%a` and `%A` the day name (`Mon`, `Monday`), `%b` and `%B` the month name (`Jan`, `January`, English names), `%u` the ISO weekday (1 to 7), `%V` the ISO week on 2 digits, `%G` the ISO year on 4 digits, `%%` a percent sign. Numbers are padded with zeros. A `%` followed by anything else, or at the end, raises `ValueError`.

- [ ] Step 8: month grid

`month_calendar(year, month)` returns the weeks of that month as lists of 7 `int` (Monday first): the day numbers, and `0` for the days of the week that belong to the previous or next month. `year` must be an `int` from 1 to 9999 and `month` from 1 to 12 (not `bool`), else `ValueError`.
