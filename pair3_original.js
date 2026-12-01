function reminderTime(appt) {
  const apptAt = new Date(`${appt.date}T${appt.time}`);
  return new Date(apptAt.getTime() - 2 * 60 * 60 * 1000);
}

const tests = [
  { label: "AI claimed example", date: "2026-11-14", time: "09:30" },
  { label: "Midnight IST boundary", date: "2026-11-14", time: "01:00" },
  { label: "Year boundary", date: "2027-01-01", time: "01:00" },
];

console.log("Server TZ:", process.env.TZ || "(system default)");
for (const appt of tests) {
  const rem = reminderTime(appt);
  const ist = rem.toLocaleString("en-IN", {
    timeZone: "Asia/Kolkata",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  });
  console.log(`${appt.label} (${appt.date} ${appt.time}) -> IST: ${ist} | UTC: ${rem.toISOString()}`);
}
