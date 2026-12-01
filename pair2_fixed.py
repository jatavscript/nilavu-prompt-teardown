import pandas as pd

df = pd.read_csv("appointments.csv")

# Drop direct identifiers & exact DOB (keep only birth_year + 3-digit PIN prefix for regional analytics)
df["birth_year"] = pd.to_datetime(df["dob"]).dt.year
df["pin_prefix"] = df["pin_code"].astype(str).str[:3] + "XXX"
df_out = df.drop(columns=["patient_name", "phone", "dob", "pin_code"])

df_out.to_csv("appointments_deidentified.csv", index=False)

# Verify no direct identifier columns remain
assert "patient_name" not in df_out.columns
assert "phone" not in df_out.columns
assert "dob" not in df_out.columns
assert len(df_out) == 5

print(df_out.to_string(index=False))
print("All Pair 2 assertions passed.")
