# Scheduled Work and Idempotency

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain scheduled work in everyday language.
- Use a schedule record to decide when a job should be created.
- Apply idempotency keys to prevent duplicate jobs and notifications.
- Identify clock, retry, and race-condition risks.
- Describe the difference between a learning scheduler and a production scheduler.

## 🧠 Layman Explanation

Scheduled work is a calendar reminder for your application. Instead of a person clicking a button every morning, the system checks whether the daily report should be created. Idempotency is the rule that says, "If the reminder fires twice, do not create two identical reports."

> Key mental model: scheduled work needs both a clock and a duplicate-prevention rule.

A scheduler without idempotency can accidentally spam users or overload workers.

## 🌍 Why This Matters

Teams schedule daily reports, invoice reminders, subscription renewals, cleanup tasks, digest emails, data imports, and monitoring checks. These jobs often run when nobody is watching. Professional systems make scheduled work observable, repeatable, and safe to retry.

Python's `sched` module is useful for learning event scheduling, and a database table is useful for recording whether a scheduled job has already been created. Production teams often use cron, task queues, cloud schedulers, or orchestration platforms.

## 📚 Concept Walkthrough

| Concept | Plain Meaning | Example |
|---|---|---|
| Schedule | Rule for when work should happen | Daily report at 09:00. |
| Due check | Question: should work happen now? | Is today later than `last_created_for`? |
| Idempotency key | Unique label for one intended effect | `daily-report:ada:2026-05-01`. |
| Duplicate prevention | Refuse to create the same effect twice | Skip if key already exists. |
| Clock dependency | Code depends on current time | Inject `now` in tests. |

## 💻 Code Example

This example creates at most one daily report job per user per date.

```python
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, time


@dataclass(frozen=True)
class ScheduledReport:
    user_id: int
    email: str
    report_name: str
    send_at: time


@dataclass(frozen=True)
class JobCommand:
    idempotency_key: str
    user_id: int
    email: str
    report_name: str


@dataclass
class ScheduleState:
    created_keys: set[str] = field(default_factory=set)
    queued_jobs: list[JobCommand] = field(default_factory=list)


def should_create_report(schedule: ScheduledReport, now: datetime) -> bool:
    current_time = now.astimezone(UTC).time()
    return current_time >= schedule.send_at


def create_daily_report_job(
    state: ScheduleState,
    schedule: ScheduledReport,
    today: date,
) -> JobCommand | None:
    key = f"daily-report:{schedule.user_id}:{today.isoformat()}"
    if key in state.created_keys:
        return None

    command = JobCommand(
        idempotency_key=key,
        user_id=schedule.user_id,
        email=schedule.email,
        report_name=schedule.report_name,
    )
    state.created_keys.add(key)
    state.queued_jobs.append(command)
    return command


def run_due_schedules(
    state: ScheduleState,
    schedules: list[ScheduledReport],
    now: datetime,
) -> int:
    created = 0
    for schedule in schedules:
        if should_create_report(schedule, now):
            command = create_daily_report_job(state, schedule, now.date())
            if command is not None:
                created += 1
    return created
```

The function accepts `now` as an argument. That makes tests fast and predictable because they do not need to wait for the real clock.

## ⚠️ Common Mistakes

- Creating duplicate jobs when the scheduler restarts.
- Comparing local times without choosing a timezone policy.
- Sleeping inside tests instead of injecting a fake time.
- Updating duplicate-prevention state after sending the notification instead of before the side effect.
- Treating `sched` or a loop in one process as a production scheduler.

## 💡 Reminder

If running the same scheduler twice creates duplicate user-visible effects, the scheduler is not safe yet.

## 🧼 Clean-Code Lens

- Build idempotency keys from stable business facts.
- Inject the current time into scheduling functions.
- Keep schedule evaluation separate from job execution.
- Record duplicate-prevention state before external side effects when possible.
- Use database uniqueness constraints in production, not only in-memory sets.

## 🧪 Practice Tasks

1. Add a weekly report key that includes ISO year and week.
2. Add a timezone field to `ScheduledReport` and document the policy.
3. Write a test that calls `run_due_schedules()` twice and expects one job.
4. Add a `disabled` flag so a schedule can be paused.
5. Explain why database uniqueness is stronger than an in-memory set.

## ✅ Knowledge Check

1. What does idempotency prevent?
2. Why should scheduled code accept `now` as an argument?
3. What facts should go into an idempotency key?
4. Why can a scheduler fall behind?
5. What is the production weakness of an in-memory duplicate set?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: ISO week, timezone policy, duplicate test, disabled schedule, unique constraint
  WATCH: local clock ambiguity, sleep-based tests, duplicate notifications
END

KNOWLEDGE CHECK
BEGIN
  USE: duplicate side effect, injected clock, stable key, scheduler delay, process memory
END
```

## 🔗 Resources

- [Official Python `sched` documentation](https://docs.python.org/3.14/library/sched.html)
- [Official Python `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)
- [Official Python `sqlite3` documentation](https://docs.python.org/3.14/library/sqlite3.html)
- [Python tutorial: errors and exceptions](https://docs.python.org/3.14/tutorial/errors.html)

## 🧭 Takeaways

- Scheduled work needs duplicate-prevention design.
- Injected clocks make scheduler code testable.
- Idempotency keys should describe one intended business effect.
- Production schedulers need durable state, monitoring, and clear timezone policy.
