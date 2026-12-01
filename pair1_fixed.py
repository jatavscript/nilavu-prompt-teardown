from datetime import date

def age_years(dob: date, on: date) -> int:
    if on < dob:
        raise ValueError("Reference date cannot be before date of birth")
    return (on.year - dob.year) - ((on.month, on.day) < (dob.month, dob.day))

# Boundary tests: day before, day of, day after 10th birthday
assert age_years(date(2016, 11, 13), date(2026, 11, 12)) == 9   # day before
assert age_years(date(2016, 11, 13), date(2026, 11, 13)) == 10  # day of
assert age_years(date(2016, 11, 13), date(2026, 11, 14)) == 10  # day after

# Leap-day birth boundary (born 2020-02-29)
assert age_years(date(2020, 2, 29), date(2024, 2, 28)) == 3
assert age_years(date(2020, 2, 29), date(2024, 2, 29)) == 4
assert age_years(date(2020, 2, 29), date(2024, 3, 1)) == 4
assert age_years(date(2020, 2, 29), date(2025, 2, 28)) == 4
assert age_years(date(2020, 2, 29), date(2025, 3, 1)) == 5

for label, d, o in [
    ("Day before 10th bday", date(2016, 11, 13), date(2026, 11, 12)),
    ("Day of 10th bday", date(2016, 11, 13), date(2026, 11, 13)),
    ("Day after 10th bday", date(2016, 11, 13), date(2026, 11, 14)),
]:
    print(f"{label}: age={age_years(d, o)}, under_10={age_years(d, o) < 10}")
print("All Pair 1 assertions passed.")
