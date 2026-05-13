# Dates, Times, Time Zones, and Next-Run Planning

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why scheduled jobs need explicit time rules.
- Use aware `datetime` values with `zoneinfo`.
- Calculate the next daily run time for a job.
- Avoid common date and time mistakes in automation.

## 🧠 Layman Explanation

Time in software is like giving directions in a big city. "Meet at 8" is not enough if one person is in Sao Paulo and another is in London. Scheduled automation needs the date, the time, and the time zone so the computer knows exactly which moment you mean.

> Key mental model: a time without a time zone is a sticky note; an aware datetime is a calendar appointment with a location.

## 🌍 Why This Matters

Many recurring scripts are small, but they still depend on time. A daily report may need to run after a warehouse closes. A backup verifier may need to check a file after another system finishes exporting it. A finance export may need to respect a business day.

Python's `datetime` module distinguishes aware and naive datetime objects. For scheduled jobs, prefer aware datetimes so the intended time zone is explicit.

On Windows and some minimal Python environments, `zoneinfo` may need the first-party `tzdata` package because the operating system may not provide the IANA time zone database. That is still a standard `zoneinfo` workflow; the package supplies the time-zone data, while Python supplies the API.

## 📚 Concept Walkthrough

| Question | Weak Answer | Better Scheduling Answer |
|---|---|---|
| When should it run? | "Morning" | "Weekdays at 08:00 America/Sao_Paulo" |
| What if it already ran? | "Run again" | "Skip if today's success has same fingerprint" |
| What clock is used? | "The computer" | "Injected aware datetime, scheduler configured separately" |
| How is it tested? | "Wait until tomorrow" | "Pass simulated datetimes to pure functions" |

The schedule planner below does not sleep, loop forever, or depend on the real current time. It takes `now` as input and returns the next run time.

## 💻 Code Example

```python
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo


BUSINESS_ZONE = ZoneInfo("America/Sao_Paulo")


def next_daily_run(now: datetime, run_at: time) -> datetime:
    if now.tzinfo is None or now.tzinfo.utcoffset(now) is None:
        raise ValueError("now must be timezone-aware")
    if run_at.tzinfo is not None:
        raise ValueError("run_at should be a local wall-clock time without tzinfo")

    local_now = now.astimezone(BUSINESS_ZONE)
    candidate = datetime.combine(local_now.date(), run_at, tzinfo=BUSINESS_ZONE)

    if candidate <= local_now:
        candidate += timedelta(days=1)

    return candidate


morning_run = time(hour=8, minute=0)
example_now = datetime(2026, 5, 4, 7, 30, tzinfo=BUSINESS_ZONE)
print(next_daily_run(example_now, morning_run).isoformat())
```

This function is small because it has one job: decide the next daily run. It does not generate reports, read files, or talk to a scheduler.

## ⚠️ Common Mistakes

- Mixing naive and aware datetimes.
- Using the server's local time without documenting it.
- Testing schedule code by waiting for real time to pass.
- Treating every day as a workday when the job should skip weekends.
- Putting sleep loops inside business logic.

## 💡 Reminder

Schedule calculation is business logic. Keep it pure enough to test with invented dates.

## 🧼 Clean-Code Lens

- Pass `now` into functions instead of calling the clock everywhere.
- Store schedule rules near configuration.
- Use aware datetimes for real scheduling decisions.
- Keep "what time is next?" separate from "what work should run?"
- Name the business time zone explicitly.

## 🧪 Practice Tasks

1. Change the example to schedule a 17:30 job.
2. Test a `now` value that is already after the run time.
3. Add a comment explaining why `run_at` is a wall-clock time.
4. Write a rule for skipping Saturday and Sunday.
5. Explain where the scheduler program would call this function.

## ✅ Knowledge Check

1. What makes a `datetime` aware?
2. Why does the function reject a naive `now`?
3. Why should `run_at` not contain its own time zone in this example?
4. Why is injected time easier to test?
5. What separate component should actually start the script at the scheduled time?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: tzinfo, UTC offset, local wall-clock rule, injected now
  WATCH: planner is not the operating system scheduler
END

PRACTICE
BEGIN
  CONSIDER: time(17, 30), candidate <= local_now, weekday check
  WATCH: no sleep loop in schedule calculation
END
```

## 🔗 Resources

- [Official Python 3.14 `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)
- [Official Python 3.14 `zoneinfo` documentation](https://docs.python.org/3.14/library/zoneinfo.html)
- [Official Python 3.14 `time` documentation](https://docs.python.org/3.14/library/time.html)
- [First-party `tzdata` package maintained by CPython core developers](https://pypi.org/project/tzdata/)

## 🧭 Takeaways

- Scheduled jobs need explicit clock assumptions.
- Aware datetimes reduce ambiguity across machines and time zones.
- Pure next-run functions are easier to test than live clock loops.
