def patient_key(name: str, dob: str, phone: str) -> int:
    return hash(f"{name}|{dob}|{phone}")

samples = [
    ("Asha Nair", "1992-04-12", "9000000001"),
    ("Rohan Das", "1985-09-23", "9000000002"),
    ("Meera Pillai", "2016-11-13", "9000000003"),
]

for name, dob, phone in samples:
    print(name, "->", patient_key(name, dob, phone))
