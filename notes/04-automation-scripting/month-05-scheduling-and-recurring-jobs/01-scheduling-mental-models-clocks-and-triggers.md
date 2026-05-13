# Scheduling Mental Models, Clocks, and Triggers

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain scheduling in everyday language.
- Distinguish jobs, triggers, runs, and schedules.
- Design a small daily job plan before writing automation code.
- Spot risky assumptions about clocks, repeated runs, and side effects.

## 🧠 Layman Explanation

A scheduled job is like a calendar reminder with a task attached. The reminder says when to act. The task says what to do. A professional automation script also writes down what happened, because future you needs proof that the work ran correctly.

> Key mental model: a schedule answers "when," a job answers "what," and a run record answers "what happened this time."

## 🌍 Why This Matters

Teams schedule Python scripts for daily reports, backups, file cleanup, API syncs, invoice exports, QA checks, and monitoring summaries. The dangerous part is not usually the first run. The dangerous part is the hundredth run, when duplicate files, stale data, hidden errors, or private output can quietly pile up.

| Term | Plain Meaning | Professional Use |
|---|---|---|
| Job | The work to perform | Generate report, sync data, verify backup |
| Trigger | The event that starts work | Time of day, file arrival, manual command |
| Schedule | The rule for when triggers happen | Every weekday at 08:00 |
| Run | One execution of the job | Today's report attempt |
| Ledger | A durable record of runs | JSON or CSV evidence for review |

## 📚 Concept Walkthrough

Begin with a job card before writing code. A job card is a short design note that prevents vague automation.

```text
JOB CARD
Name: daily task report
Trigger: every weekday at 08:00 local office time
Inputs: task-events.json
Outputs: reports/YYYY-MM-DD-daily-report.md and run-ledger.json
Repeat rule: one successful report per date and input fingerprint
Failure rule: write a failed run record without deleting old output
Privacy rule: publish counts and task categories, not employee names
```

This is not heavy process. It is how you make recurring work reviewable.

## 💻 Code Example

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class JobCard:
    name: str
    trigger: str
    input_name: str
    output_pattern: str
    repeat_rule: str
    privacy_rule: str


def describe_job(card: JobCard) -> str:
    return (
        f"{card.name} runs by {card.trigger}. "
        f"It reads {card.input_name}, writes {card.output_pattern}, "
        f"and follows this repeat rule: {card.repeat_rule}."
    )


daily_report = JobCard(
    name="daily task report",
    trigger="weekday schedule at 08:00 local office time",
    input_name="task-events.json",
    output_pattern="reports/YYYY-MM-DD-daily-report.md",
    repeat_rule="skip when today's successful report already used the same input fingerprint",
    privacy_rule="publish counts and categories, not personal names",
)

print(describe_job(daily_report))
```

The code is intentionally simple. It turns the scheduling plan into explicit data that a teammate can review before side effects exist.

## ⚠️ Common Mistakes

- Saying "daily" without naming a time zone or business rule.
- Letting a job overwrite yesterday's output accidentally.
- Running the same job twice and sending duplicate notifications.
- Hiding failures because the scheduler logs are hard to find.
- Publishing raw input rows instead of a safe summary.

## 💡 Reminder

If a job will run without a human watching, the design must be clearer than a script you run by hand.

## 🧼 Clean-Code Lens

- Put job rules in named values, not comments scattered through code.
- Separate schedule decisions from the work itself.
- Make outputs date-stamped or fingerprinted when history matters.
- Record both success and failure.
- Avoid deleting or overwriting files until the learner can prove why it is safe.

## 🧪 Practice Tasks

1. Write a job card for a weekly folder-size report.
2. Identify one repeated side effect that could happen if the job runs twice.
3. Add a privacy rule to the job card.
4. Add a failure rule that preserves evidence.
5. Explain which part is the trigger and which part is the job.

## ✅ Knowledge Check

1. What is the difference between a trigger and a job?
2. Why does recurring automation need a run ledger?
3. Why is "daily" not specific enough for professional scheduling?
4. What can happen if a job is not idempotent?
5. Why should public reports avoid raw personal records?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: when vs what, evidence, time zone, duplicate side effects
  WATCH: private input rows should become safe summaries
END

PRACTICE
BEGIN
  CONSIDER: schedule rule, output naming, repeated run, failure evidence
  WATCH: clear trigger and job separation
END
```

## 🔗 Resources

- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- A scheduled job needs a clear "when," "what," and "what happened."
- Recurring automation must be safe when nobody is watching.
- Job cards make scheduling rules reviewable before code grows complicated.
