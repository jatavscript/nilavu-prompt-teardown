# Nilavu Clinicsoft — Prompt Teardown (Sprint 1)

**Author:** Ajay Jatav | **Date:** 2026-12-01 | **Environment:** Windows 10, Python 3.11.1 (brief notes 3.12+), pandas 2.2.0, Node.js v22.19.0 (`nginx` and `docker` unavailable locally).

---

## 1. Initial Guesses (Recorded Before Running Code — 2026-12-01)

* **Pair 1:** `// 365` skips leap years; extra leap days between 2016 and 2026 return `10` instead of `9` before a 10th birthday.
* **Pair 2:** `df.anonymize()` looks hallucinated in `pandas` 2.x; unsalted phone hashing with `dob` and `pin_code` is not anonymous.
* **Pair 3:** Parsing `"2026-11-14T09:30"` without `+05:30` uses server time, shifting IST reminders by 5.5 hours under `TZ=UTC`.
* **Pair 4:** Prompt leaks patient PII, doctor phone, internal URL, and AWS keys; `413` points to `nginx`'s `1m` upload cap, not corruption.
* **Pair 5:** Python 3 randomizes `hash()` per process (`PYTHONHASHSEED`), breaking nightly deduplication.

**Guess vs. Actual:** All five predictions held. In Pair 1, even 2 days before the birthday (`3650` days) returned `10`. In Pair 3, `TZ=UTC` fired the `09:30 IST` reminder at `13:00 IST`—3.5 hours after the appointment.

---

## 2. Five-Row Prompt Teardown Table

| Pair | Original Prompt | Problem Type | Primary Evidence | Rewritten Prompt | Verified Result |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1** | Python: completed age in years for "under 10" flag. | Logic bug & false claim (`// 365` skips leap days). | `pair1_original.py` returned `10` (`days=3651`) for `2016-11-13` to `2026-11-12`. Python `datetime` docs confirm `date - date` gives days. | `Python 3.11+: Write age_years(dob: date, on: date) -> int using datetime.date for completed calendar years (handling leap years) for an "under 10" flag. Raise ValueError if on < dob. Test day before, day of, day after a 10th birthday, and Feb 29.` | Tuple check returns `9` (`under_10=True`) on `2026-11-12` and `10` on `2026-11-13`/`14`; Feb 29 passes. |
| **2** | pandas: remove identifiers from `appointments.csv`. | Hallucinated API (`df.anonymize`) & unverified DPDP claim. | `pair2_original.py` raised `AttributeError: 'DataFrame' object has no attribute 'anonymize'`. `pandas` 2.2 docs lack it; MeitY DPDP Act 2023 checked. | `Python 3.11+, pandas 2.2+: From appointments.csv, build a reduced-identifiability export using real pandas APIs only (no DataFrame.anonymize). Drop patient_name and phone, map dob to birth_year and pin_code to 682XXX, avoid DPDP anonymity claims, and add asserts.` | Drops `patient_name`, `phone`, `dob`, `pin_code`; exports `birth_year` and `682XXX` for 5 rows; labeled reduced-identifiability. |
| **3** | Node.js: reminder 2h before `'2026-11-14'` `'09:30'` IST. | Timezone bug (`TZ=UTC` shifts time by 5.5h). | Under `TZ=UTC`, `pair3_original.js` printed `13:00 IST` instead of `07:30 IST`. MDN `Date` docs confirm offset-less strings use local time. | `Node.js 22 LTS: Write reminderTime(appt) taking { date, time } in IST (+05:30) and returning a Date 2h earlier on TZ=UTC. Validate format, parse with +05:30, and test midnight and boundary dates under TZ=UTC and TZ=Asia/Kolkata.` | Parsing with `+05:30` prints `14/11/2026, 07:30 IST` (`02:00Z`) and passes assertions under both `TZ=UTC` and `TZ=Asia/Kolkata`. |
| **4** | Debug 3.4 MB PDF `413` upload with PII, ABHA, doctor phone, URL, AWS keys. | Severe PII/secrets leak & wrong diagnosis ("corrupted PDF"). | `nginx` docs (`ngx_http_core_module`) set `client_max_body_size` default to `1m`, causing `413` on `3.4 MB`. Live test **not run**. | `A 3.4 MB PDF upload fails with HTTP 413 via nginx (listen 8443 ssl; location /upload { proxy_pass http://127.0.0.1:5000; }). List causes, cite the nginx directive/default, give a safe config fix, and provide curl tests for 500 KB and 3.4 MB dummy PDFs.` | Sanitized prompt removes all PII, keys, and internal URLs; identifies `client_max_body_size` (`1m` vs `3.4 MB`), proposes `10m` on `/upload`. |
| **5** | Python: stable key from name + dob + phone across runs. | Non-deterministic `hash()` across Python processes. | Two runs of `pair5_original.py` gave `-1290290953889546023` then `3795228057175184208` for Asha Nair. Python docs confirm `PYTHONHASHSEED`. | `Python 3.11+: Write patient_key(name: str, dob: str, phone: str) -> str returning a deterministic key across processes and servers (no built-in hash()). Normalize whitespace/case, keep last 10 phone digits, use hashlib.sha256, and assert formatting variations.` | `hashlib.sha256` returns identical `c886eff0cf5cdfbfc71a2ec6f8c595f90d9cb16369ae8479635ff30d4faa344d` across runs. |

---

## 3. Verification, Corrected Code & Terminal Output

### Pair 1 — Completed Age (Python)
* **Original (`python pair1_original.py`):** Day before: `10 (days=3651)` | Exact bday: `10 (days=3652)` | 2 days before: `10 (days=3650)` | Leap-day birth: `1 (days=365)`.
* **Fixed (`pair1_fixed.py`):**
  ```python
  from datetime import date
  def age_years(dob: date, on: date) -> int:
      if on < dob: raise ValueError("Reference date before DOB")
      return (on.year - dob.year) - ((on.month, on.day) < (dob.month, dob.day))
  assert age_years(date(2016, 11, 13), date(2026, 11, 12)) == 9
  assert age_years(date(2016, 11, 13), date(2026, 11, 13)) == 10
  assert age_years(date(2016, 11, 13), date(2026, 11, 14)) == 10
  assert age_years(date(2020, 2, 29), date(2024, 2, 28)) == 3
  assert age_years(date(2020, 2, 29), date(2025, 3, 1)) == 5
  ```
* **Output (`python pair1_fixed.py`):** `Day before: age=9, under_10=True` | `Day of: age=10, under_10=False` | `Day after: age=10, under_10=False` | `All Pair 1 assertions passed.` (`docs.python.org/3/library/datetime.html`).

### Pair 2 — Reduced-Identifiability Export (pandas & DPDP Act)
* **Original (`python pair2_original.py` on 5-row synthetic `appointments.csv`):** `AttributeError: 'DataFrame' object has no attribute 'anonymize'`.
* **Fixed (`pair2_fixed.py`):**
  ```python
  import pandas as pd
  df = pd.read_csv("appointments.csv")
  df["birth_year"] = pd.to_datetime(df["dob"]).dt.year
  df["pin_prefix"] = df["pin_code"].astype(str).str[:3] + "XXX"
  df_out = df.drop(columns=["patient_name", "phone", "dob", "pin_code"])
  df_out.to_csv("appointments_deidentified.csv", index=False)
  assert "patient_name" not in df_out.columns and len(df_out) == 5
  ```
* **Output (`python pair2_fixed.py`):** Exported `A101..A105` with `doctor`, `visit_date`, `test_ordered`, `birth_year`, `pin_prefix` (`682XXX`); `All Pair 2 assertions passed.`
* **Docs & Legal Check:** `pandas.pydata.org` confirms no `DataFrame.anonymize`. Per India's **DPDP Act, 2023** (`meity.gov.in`, checked 2026-12-01), personal data covers any identifiable individual. **Settled:** unsalted phone SHA-256 plus `dob`/`pin_code` preserves identifiability. **Unsettled:** without legal review of vendor linkage on `appointment_id`, `doctor`, and `visit_date`, legal anonymity is unconfirmed.

### Pair 3 — Appointment Reminder (Node.js 22)
* **Original (`node pair3_original.js`):** Under `TZ=UTC`, `09:30 IST` gave `14/11/2026, 13:00 IST` (`07:30Z`); `01:00` gave `04:30 IST`. Under `TZ=Asia/Kolkata`, `09:30` gave `07:30 IST` (`02:00Z`).
* **Fixed (`pair3_fixed.js`):**
  ```javascript
  const assert = require("node:assert/strict");
  function reminderTime(appt) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(appt.date) || !/^\d{2}:\d{2}$/.test(appt.time))
      throw new Error("Invalid format");
    return new Date(new Date(`${appt.date}T${appt.time}:00+05:30`).getTime() - 7200000);
  }
  ```
* **Output (`$env:TZ="UTC"; node pair3_fixed.js` and `TZ="Asia/Kolkata"`):** Identical under both: `23:30 IST -> 21:30 IST`, `01:00 IST -> 23:00 IST (prev day)`, `09:30 IST -> 07:30 IST (02:00Z)`, `00:30 IST -> 22:30 IST (prev day)`; `All Pair 3 assertions passed.` (`developer.mozilla.org` `Date` docs).

### Pair 4 — Failing PDF Upload (413) & Data Leak
* **Leaked Items & Why:** Patient name/age (`Mariamma Thekkekara, 67`), masked ABHA (`91-XXXX-XXXX-2231`), masked phone (`94XXXXXX18`), and HbA1c/lipid filename/values (`MT_HbA1c_lipid.pdf`, `8.9 %`) violate patient privacy and DPDP Act rules (partial masks still enable linkage); doctor details (`Dr K`, `98XXXXXX05`) expose staff PII; internal URL (`reports.internal:8443/upload`) leaks network topology; AWS keys risk full cloud breach and require immediate rotation.
* **Hypotheses & Docs:** (1) *Corrupted PDF:* Unsupported—malformed PDFs return `400`/`422`/`500`, not `413`. (2) *nginx limit:* Supported—`nginx.org` (`ngx_http_core_module`) sets `client_max_body_size 1m;` (`1 MB`), returning `413` for `3.4 MB`. (3) *Upstream limit:* Backend `127.0.0.1:5000` may also cap payload size.
* **Test Status:** **Upload test not run** locally (`nginx -v` and `docker --version` unavailable). Config fix and `curl` tests:
  ```nginx
  location /upload { client_max_body_size 10m; proxy_pass http://127.0.0.1:5000; }
  ```
  `curl -k -X POST https://localhost:8443/upload -F "file=@dummy_500kb.pdf"` and `dummy_3_4mb.pdf`.

### Pair 5 — Deterministic Patient Key (Python)
* **Original (`python pair5_original.py` twice):** Run 1: `-1290290953889546023`; Run 2: `3795228057175184208` (`Asha Nair`).
* **Fixed (`pair5_fixed.py`):**
  ```python
  import hashlib, re
  def patient_key(name: str, dob: str, phone: str) -> str:
      n = " ".join(name.strip().lower().split())
      p = re.sub(r"\D", "", phone)[-10:]
      return hashlib.sha256(f"{n}|{dob.strip()}|{p}".encode("utf-8")).hexdigest()
  ```
* **Output (`python pair5_fixed.py` twice):** Identical (`Asha Nair -> c886eff0cf5cdfbfc71a2ec6f8c595f90d9cb16369ae8479635ff30d4faa344d`); `All Pair 5 assertions passed.` **Trade-off:** Plain SHA-256 risks offline guessing if leaked; production should use `HMAC-SHA256`. Python `hash()`/`PYTHONHASHSEED` docs confirm per-process randomization.

---

## 4. AI-Use Log

| Date | Tool | Sanitized Prompt | Output Summary | Kept | Rejected & Why | Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 2026-12-01 | Nirmaan Playground (6 models) | `"hi"` and rewritten prompts 1–5 | Failed (`"The model stopped responding"` / load error). | None | Logged failed outage runs. | Playground UI errors (`$0.00` spent). |
| 2026-12-01 | Copilot Chat (Pack) | Pair 1 age & Pair 5 key prompts | Used `// 365` and `hash()`. | Signatures | Rejected `// 365` and `hash()`. | Python `3.11.1` runs + docs. |
| 2026-12-01 | ChatGPT (Pack) | Pair 2 pandas & Pair 4 413 (sanitized) | Invented `df.anonymize()`; blamed corrupt PDF. | CSV I/O | Rejected fake API, DPDP claim, PDF claim. | `AttributeError` + `nginx` `1m` docs. |
| 2026-12-01 | Claude (Pack) | Pair 3 Node.js 2h reminder | Parsed ISO string without offset. | `- 2h` math | Added `+05:30` and regex check. | `TZ=UTC` run (`13:00 IST`) + MDN. |
| 2026-12-01 | ChatGPT (Rewrites) | Prompts 1–5 with runtime, TZ, test rules | Working code, asserts, DPDP note, `10m`, HMAC. | Core fixes | Kept repo CSV name; noted nginx unrun. | Local runs of all 4 fixed scripts. |

**Least Trusted Tool/Question:** I trust **ChatGPT (vaguely prompted)** least on library API existence and Indian DPDP Act legal claims.

---

## 5. Five Rules for Prompting About Health-Software Code

1. **Never paste patient data, partial masks, or credentials into prompts:** Even masked ABHA numbers, phone digits, test results, doctor details, internal URLs, or AWS keys create breach and linkage risks. Always substitute synthetic placeholders like `9000000001` before prompting.
2. **State exact runtime versions and target timezones upfront:** Cloud containers default to `TZ=UTC` while Indian clinics operate in `IST (+05:30)`. Specify runtime versions and require explicit offset parsing so reminder calculations never shift silently.
3. **Require boundary and multi-process tests in the prompt:** Demand assertions covering day-before, day-of, and day-after dates, leap-day births, midnight crossings, and separate Python processes so logic and randomization bugs surface immediately.
4. **Never trust AI claims about APIs, error causes, or laws:** Verify methods in official documentation, reproduce errors locally, and never cite AI answers as legal proof under the DPDP Act 2023.
5. **Log every prompt, rejection, and proof:** Track failed runs alongside terminal evidence for auditability.
