from datetime import date

def age_years(dob: date, on: date) -> int:
    return (on - dob).days // 365

tests = [
    ("AI claimed example (day before 10th bday)", date(2016, 11, 13), date(2026, 11, 12)),
    ("Exact 10th birthday", date(2016, 11, 13), date(2026, 11, 13)),
    ("2 days before 10th bday", date(2016, 11, 13), date(2026, 11, 11)),
    ("Leap-day birth (before bday)", date(2020, 2, 29), date(2021, 2, 28)),
]

for label, dob, on in tests:
    print(f"{label}: {age_years(dob, on)} (days={(on - dob).days})")
