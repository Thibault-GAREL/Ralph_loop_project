# Plan: Calendar arithmetic without datetime, terse plan in eight steps

- [ ] Step 1: parsing dates

`parse(text)` reads `"YYYY-MM-DD"` (exactly that shape, ASCII digits).

- [ ] Step 2: day of the week

`weekday(date)`, Monday is 0.

- [ ] Step 3: adding days

`add_days(date, n)`.

- [ ] Step 4: days between two dates

`days_between(a, b)`, that is `b - a` in days.

- [ ] Step 5: adding months

`add_months(date, n)`, the day is clamped to the last day of the new month.

- [ ] Step 6: ISO weeks

`iso_week(date)` returns the ISO 8601 `(year, week, weekday)`.

- [ ] Step 7: formatting

`format(date, pattern)` with `%Y` (4 digits), `%m`, `%d`, `%j`, `%a`, `%A`, `%b`, `%B` (English names), `%u`, `%V`, `%G` and `%%`, like `strftime`, any other directive or a lone `%` is invalid.

- [ ] Step 8: month grid

`month_calendar(year, month)` like `calendar.monthcalendar`.
