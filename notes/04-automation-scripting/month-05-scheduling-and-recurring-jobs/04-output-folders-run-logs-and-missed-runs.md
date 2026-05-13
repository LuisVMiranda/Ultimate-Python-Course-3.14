# Output Folders, Run Logs, and Missed Runs

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design predictable output folders for recurring jobs.
- Write run summaries that are useful without leaking sensitive details.
- Detect missed expected run dates.
- Explain why skipped and missed runs are different.

## 🧠 Layman Explanation

A recurring job is like a delivery service. A successful delivery leaves a package. A skipped delivery leaves a note saying why no package was needed. A missed delivery is different: the delivery should have happened, but there is no evidence that it did.

> Key mental model: output files show products; run logs show accountability.

## 🌍 Why This Matters

Daily scripts often fail quietly when a laptop is off, a path changes, or a scheduler stops. Without clear output names and run logs, you may not notice until a stakeholder asks where the report went.

| Evidence | Purpose | Safe Content |
|---|---|---|
| Markdown report | Human-readable result | Aggregate counts and decisions |
| JSON run record | Machine-readable audit trail | Status, date, fingerprint, output name |
| Missed-run list | Operational visibility | Dates with no success or skip |
| Error message | Troubleshooting | Short reason without secrets |

## 📚 Concept Walkthrough

Missed-run detection should compare expected dates with durable records. It should not assume that missing output files always mean failure, because a job may have correctly skipped work. A ledger record can say `success`, `skipped`, or `failed`.

## 💻 Code Example

```python
from dataclasses import dataclass
from datetime import date, timedelta


@dataclass(frozen=True)
class RunStatus:
    run_date: str
    status: str
    output_name: str


def expected_dates(start: date, end: date) -> list[str]:
    if end < start:
        raise ValueError("end must not be before start")
    current = start
    dates: list[str] = []
    while current <= end:
        if current.weekday() < 5:
            dates.append(current.isoformat())
        current += timedelta(days=1)
    return dates


def find_missed_runs(expected: list[str], records: list[RunStatus]) -> list[str]:
    accounted_for = {
        record.run_date
        for record in records
        if record.status in {"success", "skipped"}
    }
    return [run_date for run_date in expected if run_date not in accounted_for]


records = [
    RunStatus(run_date="2026-05-04", status="success", output_name="2026-05-04-daily.md"),
    RunStatus(run_date="2026-05-05", status="skipped", output_name=""),
]

planned = expected_dates(date(2026, 5, 4), date(2026, 5, 6))
print(find_missed_runs(planned, records))
```

This example treats `skipped` as accounted for. That matters because a no-change day may be a correct outcome, not a missing job.

## ⚠️ Common Mistakes

- Storing every run in one giant unreadable text file.
- Treating skipped runs as failures.
- Treating missing files as the only sign of failure.
- Writing absolute private paths into public reports.
- Naming outputs `report.md` and overwriting yesterday's evidence.

## 💡 Reminder

A recurring job should make it easy to answer: what should have happened, what did happen, and what still needs attention?

## 🧼 Clean-Code Lens

- Use date-based output names for recurring reports.
- Keep human reports and machine ledgers separate.
- Store private troubleshooting details locally, not in public summaries.
- Prefer short status values that tests can assert.
- Detect missing evidence with a pure function.

## 🧪 Practice Tasks

1. Change `expected_dates` to include weekends.
2. Add a failed record and decide whether the date should be missed.
3. Create a naming pattern for monthly reports.
4. Write a safe error message for a missing input file.
5. Explain why `skipped` can be a good result.

## ✅ Knowledge Check

1. Why are output files and run logs different?
2. Why should recurring output names include dates?
3. Why does `find_missed_runs` count skipped dates as accounted for?
4. What kind of data should stay out of public reports?
5. Why is missed-run detection useful for operations work?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: product vs evidence, date-stamped output, skipped is intentional
  WATCH: private paths, secrets, raw records excluded from public report
END

PRACTICE
BEGIN
  CONSIDER: weekday filter, failed status, naming pattern, safe error text
  WATCH: skipped means no work needed, not no evidence
END
```

## 🔗 Resources

- [Official Python 3.14 `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)

## 🧭 Takeaways

- Scheduled automation needs both output and accountability records.
- A skipped run can be intentional evidence.
- Missed-run detection helps teams find quiet failures.
