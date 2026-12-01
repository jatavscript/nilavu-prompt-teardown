import hashlib
import re

def patient_key(name: str, dob: str, phone: str) -> str:
    norm_name = " ".join(name.strip().lower().split())
    norm_dob = dob.strip()
    norm_phone = re.sub(r"\D", "", phone)[-10:]
    payload = f"{norm_name}|{norm_dob}|{norm_phone}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()

assert patient_key(" Asha  Nair ", "1992-04-12", "+91-90000 00001") == patient_key("asha nair", "1992-04-12", "9000000001")

samples = [
    ("Asha Nair", "1992-04-12", "9000000001"),
    ("Rohan Das", "1985-09-23", "9000000002"),
    ("Meera Pillai", "2016-11-13", "9000000003"),
]

for name, dob, phone in samples:
    print(name, "->", patient_key(name, dob, phone))
print("All Pair 5 assertions passed.")
