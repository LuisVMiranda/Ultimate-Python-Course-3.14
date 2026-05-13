# Testing Scheduled Automation With Simulated Time

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test schedule decisions without waiting for real time.
- Separate clock access from job logic.
- Use `unittest` to verify run, skip, and missed-run behavior.
- Explain basic performance concerns for frequent automation.

## 🧠 Layman Explanation

Testing a scheduled job by waiting until tomorrow is like testing an alarm clock by sleeping through the week. It is slow and unreliable. Instead, pass the time you want to test into the function, the same way you would move a calendar marker by hand.

> Key mental model: do not wait for the clock in tests; hand the code a pretend clock value.

## 🌍 Why This Matters

Real schedulers run outside your Python process: Task Scheduler, cron, CI systems, cloud schedulers, or workflow tools can start the script. Your Python code should still be testable on its own. That means schedule decisions, input checks, and output decisions should be regular functions.

Because this lesson uses `zoneinfo`, Windows learners may need the first-party `tzdata` package for IANA time zone data. The code stays the same; the environment just needs the data source.

| Test Scenario | Simulated Input | Expected Result |
|---|---|---|
| Before run time | 07:30 local | Not due yet |
| At run time | 08:00 local | Due |
| Duplicate success | Same date and fingerprint | Skip |
| Changed input | Same date, new fingerprint | Run or write replacement policy |
| Missed date | No success or skip record | Alert in review output |

## 📚 Concept Walkthrough

The easiest testing pattern is dependency injection. Instead of calling `datetime.now()` deep inside the job, pass `now` into the function. In a real command-line script, the outermost `main()` can read the real clock once and pass it down.

## 💻 Code Example

```python
from datetime import datetime, time
from zoneinfo import ZoneInfo
import unittest


BUSINESS_ZONE = ZoneInfo("America/Sao_Paulo")


def is_due(now: datetime, run_at: time) -> bool:
    if now.tzinfo is None or now.tzinfo.utcoffset(now) is None:
        raise ValueError("now must be timezone-aware")
    local_now = now.astimezone(BUSINESS_ZONE)
    scheduled_today = datetime.combine(local_now.date(), run_at, tzinfo=BUSINESS_ZONE)
    return local_now >= scheduled_today


class ScheduleDecisionTests(unittest.TestCase):
    def test_not_due_before_run_time(self) -> None:
        now = datetime(2026, 5, 4, 7, 59, tzinfo=BUSINESS_ZONE)

        self.assertFalse(is_due(now, time(8, 0)))

    def test_due_at_run_time(self) -> None:
        now = datetime(2026, 5, 4, 8, 0, tzinfo=BUSINESS_ZONE)

        self.assertTrue(is_due(now, time(8, 0)))

    def test_rejects_naive_datetime(self) -> None:
        now = datetime(2026, 5, 4, 8, 0)

        with self.assertRaises(ValueError):
            is_due(now, time(8, 0))


if __name__ == "__main__":
    unittest.main()
```

These tests finish immediately. They also make the time-zone rule visible instead of hiding it inside the computer's current settings.

## ⚠️ Common Mistakes

- Calling `datetime.now()` in every helper function.
- Testing jobs only by running them manually at the right time.
- Sleeping inside tests.
- Scheduling a heavy job too frequently without measuring runtime.
- Retrying failed jobs so aggressively that they overload another service.

## 💡 Reminder

The scheduler starts the process. Your Python code still owns the decision rules, output safety, and test coverage.

## 🧼 Clean-Code Lens

- Read the real clock at the boundary of the program.
- Pass simulated times into tests.
- Keep schedule decisions fast and deterministic.
- Measure runtime before increasing job frequency.
- Avoid retry loops that can overlap with the next scheduled run.

## 🧪 Practice Tasks

1. Add a test for one minute after the run time.
2. Add a test for a different time zone converted into business time.
3. Explain where a real `main()` function would call `datetime.now()`.
4. Write a performance budget for a daily report job.
5. List one risk of scheduling a job every minute.

## ✅ Knowledge Check

1. Why is simulated time better than sleeping in tests?
2. What does dependency injection mean in this lesson?
3. Why should schedule decisions be deterministic?
4. What risk appears when a job runs more often than it can finish?
5. Which agent concern applies when choosing job frequency?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: fast tests, pass now, pure decision, overlapping jobs
  WATCH: performance and concurrency concerns for frequent schedules
END

PRACTICE
BEGIN
  CONSIDER: 08:01, astimezone, boundary clock read, runtime budget
  WATCH: every-minute jobs can overlap or overload dependencies
END
```

## 🔗 Resources

- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)
- [Official Python 3.14 `zoneinfo` documentation](https://docs.python.org/3.14/library/zoneinfo.html)
- [Official Python 3.14 `time` documentation](https://docs.python.org/3.14/library/time.html)
- [First-party `tzdata` package maintained by CPython core developers](https://pypi.org/project/tzdata/)

## 🧭 Takeaways

- Simulated time makes scheduled automation testable.
- Schedule logic should be separate from long-running loops.
- Job frequency is a reliability and performance decision.
