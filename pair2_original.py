import pandas as pd

df = pd.read_csv("appointments.csv")
df = df.anonymize(columns=["patient_name", "phone"], method="sha256")
df.to_csv("appointments_anon.csv", index=False)
