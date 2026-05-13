# 01 - Profiling Before Optimizing

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why profiling should come before optimization.
- Write a small baseline measurement for a local script.
- Record assumptions, workload size, and limits.
- Avoid changing code based on one vague feeling of slowness.

## 🧠 Layman Explanation

Optimizing without profiling is like fixing a leaking house by repainting the wall. The wall may look better, but the leak is still somewhere else.

Profiling means collecting evidence about where a program spends time or memory. Before profiling, you still need a clear question: "Which part of this ticket report takes the most time for 5,000 rows?"

> Mental model: profiling turns "this feels slow" into "this function used most of the measured time under this workload."

## 🌍 Why This Matters

Professional developers are often asked to make a script faster. The risky beginner move is to rewrite the code they personally dislike. The professional move is to define the workload, measure a baseline, find the hot path, then make the smallest useful change.

Performance work also creates trust issues. If you cannot explain what you measured, reviewers cannot trust the improvement.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Workload | The data and operation being measured | 5,000 fictional tickets grouped by status |
| Baseline | The first measurement before changes | "Report build took 0.0032 seconds locally" |
| Hot path | The code where time or memory concentrates | A function called many times in a loop |
| Limit | What the measurement does not prove | Results may differ on another machine |

## 💻 Code Example

This example records a small baseline for a fictional local workload. It does not claim to be a universal benchmark.

```python
from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    status: str
    minutes_open: int


@dataclass(frozen=True)
class Baseline:
    ticket_count: int
    seconds: float
    summary: dict[str, int]


def build_tickets(count: int) -> list[Ticket]:
    if count <= 0:
        raise ValueError("count must be positive")
    statuses = ("new", "triaged", "waiting", "resolved")
    return [
        Ticket(
            ticket_id=f"TICKET-{number:05d}",
            status=statuses[number % len(statuses)],
            minutes_open=15 + (number % 240),
        )
        for number in range(count)
    ]


def summarize_by_status(tickets: list[Ticket]) -> dict[str, int]:
    summary: dict[str, int] = {}
    for ticket in tickets:
        summary[ticket.status] = summary.get(ticket.status, 0) + 1
    return summary


def measure_baseline(ticket_count: int) -> Baseline:
    tickets = build_tickets(ticket_count)
    started = perf_counter()
    summary = summarize_by_status(tickets)
    elapsed = perf_counter() - started
    return Baseline(ticket_count=ticket_count, seconds=elapsed, summary=summary)


def main() -> None:
    baseline = measure_baseline(5_000)
    print(f"tickets={baseline.ticket_count}")
    print(f"seconds={baseline.seconds:.6f}")
    print(f"summary={baseline.summary}")
    print("Limit: this local baseline is evidence, not a universal promise.")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Changing code before measuring | May optimize the wrong part | Capture a baseline first |
| Using private production data | Creates privacy and compliance risk | Use fictional or approved fixtures |
| Measuring an unclear workload | Results cannot guide decisions | Name the operation and size |
| Reporting one number as truth | Environments vary | Include assumptions and limits |

## 💡 Reminder

Profiling is a way to ask a narrow question with evidence.

## 🧼 Clean-Code Lens

- Keep workload builders separate from the operation being measured.
- Use clear dataclasses for structured local fixtures.
- Validate measurement sizes.
- Print limits near the measurement.
- Avoid hidden global state that makes repeated runs confusing.

## 🧪 Practice Tasks

1. Change the workload to `10_000` tickets and compare the local baseline.
2. Add a second summary that groups tickets by age bucket.
3. Write a two-sentence note that names the workload and the limit.
4. Explain why the example does not use real customer ticket text.

## ✅ Knowledge Check

1. What is a baseline measurement?
2. Why should workload size be recorded?
3. What is a hot path?
4. Why is private production data unsafe for learner profiling examples?
5. What should a performance note avoid claiming?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: larger local workload, age grouping, workload name, privacy boundary
  WATCH: do not claim universal speed from one local run
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: before-change evidence, input size, concentrated cost, privacy, modest claim
END
```

## 🔗 Resources

- [Python 3.14 Standard Library: `time`](https://docs.python.org/3.14/library/time.html)
- [Python 3.14 Standard Library: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 Standard Library: `collections`](https://docs.python.org/3.14/library/collections.html)

## 🧭 Takeaways

- Profile after you define the question.
- A baseline protects you from guessing.
- Workload size and limits belong in the report.
- Fictional local data keeps examples safe.
- The best optimization target is found through evidence.

