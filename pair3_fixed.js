const assert = require("node:assert/strict");

function reminderTime(appt) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(appt.date) || !/^\d{2}:\d{2}$/.test(appt.time)) {
    throw new Error(`Invalid date/time format: ${appt.date} ${appt.time}`);
  }
  const apptAt = new Date(`${appt.date}T${appt.time}:00+05:30`);
  return new Date(apptAt.getTime() - 2 * 60 * 60 * 1000);
}

function formatIST(d) {
  return d.toLocaleString("en-IN", {
    timeZone: "Asia/Kolkata",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  });
}

// Boundary tests: day before, day of (early morning crossing midnight), day after
const tests = [
  { label: "Day before boundary", date: "2026-11-13", time: "23:30", expectedUtc: "2026-11-13T16:00:00.000Z" },
  { label: "Day of (midnight cross)", date: "2026-11-14", time: "01:00", expectedUtc: "2026-11-13T17:30:00.000Z" },
  { label: "Day of (clinic example)", date: "2026-11-14", time: "09:30", expectedUtc: "2026-11-14T02:00:00.000Z" },
  { label: "Day after boundary", date: "2026-11-15", time: "00:30", expectedUtc: "2026-11-14T17:00:00.000Z" },
];

console.log("Server TZ:", process.env.TZ || "(system default)");
for (const t of tests) {
  const rem = reminderTime(t);
  assert.equal(rem.toISOString(), t.expectedUtc);
  console.log(`${t.label} (${t.date} ${t.time} IST) -> IST: ${formatIST(rem)} | UTC: ${rem.toISOString()}`);
}
console.log("All Pair 3 assertions passed.");
