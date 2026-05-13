# Priority, Retry, and Dead-Letter Queues

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain priority queues in everyday language.
- Use `PriorityQueue` for important work first.
- Track retry attempts without infinite loops.
- Send failed work to a dead-letter list for review.
- Keep retry logic deterministic and safe.

## 🧠 Layman Explanation

Not every task has the same urgency. A password-lockout ticket may need attention before a spelling fix. A priority queue is like sorting tickets by urgency before workers pick them up.

> Key mental model: priority changes order; retries change responsibility; dead letters protect evidence.

A dead-letter queue is a place for work that could not be completed after reasonable attempts. It prevents silent loss. It also prevents one bad item from blocking the whole system forever.

## 🌍 Why This Matters

Production systems fail in partial ways. Some jobs succeed, some need another attempt, and some must be saved for human review. A professional queue design records those outcomes instead of pretending the batch was simply "done."

| Pattern | Use Case | Risk To Avoid |
|---|---|---|
| Priority queue | Urgent tasks before routine tasks | Starving low-priority work |
| Retry limit | Temporary failures | Infinite retry loop |
| Dead-letter queue | Permanent or repeated failures | Silent data loss |
| Attempt count | Explain what happened | Guessing after the fact |
| Structured failure | Human review | Raw private data in logs |

Keep examples local and fictional. Retry code that touches real networks, payment systems, or production files needs stronger controls, permissions, and monitoring.

## 📚 Concept Walkthrough

| Queue Type | Ordering | Good Fit |
|---|---|---|
| `Queue` | First in, first out | Normal work order |
| `LifoQueue` | Last in, first out | Stack-like local work |
| `PriorityQueue` | Lowest priority value first | Urgent tasks, scheduled work |
| Dead-letter list | Not a processing order | Failed work awaiting review |

The official `PriorityQueue` docs show a dataclass wrapper for items when the priority should be compared but the payload itself should not. That keeps ordering clear and avoids accidental comparisons between complex objects.

## 💻 Code Example

This example processes fictional cleanup jobs. One job fails once and then succeeds; one job fails permanently and is recorded for review.

```python
from __future__ import annotations

from dataclasses import dataclass, field
from queue import Empty, PriorityQueue
from typing import Literal


@dataclass(frozen=True)
class CleanupJob:
    job_id: str
    label: str
    fail_mode: Literal["never", "once", "always"] = "never"


@dataclass(order=True)
class PrioritizedJob:
    priority: int
    attempt: int
    job: CleanupJob = field(compare=False)


@dataclass(frozen=True)
class JobOutcome:
    job_id: str
    status: str
    attempts: int


def handle_job(item: PrioritizedJob) -> JobOutcome:
    job = item.job
    if job.fail_mode == "always":
        raise RuntimeError("fictional permanent failure")
    if job.fail_mode == "once" and item.attempt == 1:
        raise RuntimeError("fictional temporary failure")
    return JobOutcome(job.job_id, "ok", item.attempt)


def process_with_retries(jobs: list[PrioritizedJob], max_attempts: int = 2) -> tuple[list[JobOutcome], list[JobOutcome]]:
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")

    queue: PriorityQueue[PrioritizedJob] = PriorityQueue()
    for job in jobs:
        queue.put(job)

    completed: list[JobOutcome] = []
    dead_letters: list[JobOutcome] = []

    while True:
        try:
            item = queue.get_nowait()
        except Empty:
            break

        try:
            completed.append(handle_job(item))
        except RuntimeError:
            if item.attempt >= max_attempts:
                dead_letters.append(JobOutcome(item.job.job_id, "dead-letter", item.attempt))
            else:
                queue.put(PrioritizedJob(item.priority, item.attempt + 1, item.job))
        finally:
            queue.task_done()

    return completed, dead_letters


if __name__ == "__main__":
    demo_jobs = [
        PrioritizedJob(2, 1, CleanupJob("C-002", "routine report")),
        PrioritizedJob(1, 1, CleanupJob("C-001", "urgent account fix", "once")),
        PrioritizedJob(3, 1, CleanupJob("C-003", "bad fixture", "always")),
    ]
    done, failed = process_with_retries(demo_jobs)
    print(f"Completed: {done}")
    print(f"Needs review: {failed}")
```

## ⚠️ Common Mistakes

- Using high numbers to mean "highest priority" without documenting the ordering.
- Retrying forever because the attempt count is not stored with the job.
- Dropping failed work after the final attempt.
- Logging raw private task payloads in a dead-letter report.
- Making retry tests depend on random failures or real network outages.

## 💡 Reminder

Retries are a reliability feature only when they are bounded, observable, and honest about final failure.

## 🧼 Clean-Code Lens

- Store priority and attempt count next to the job.
- Keep payload fields out of dataclass ordering with `field(compare=False)`.
- Use explicit retry limits.
- Save dead-letter summaries without sensitive raw details.
- Make retry behavior deterministic in tests.

## 🧪 Practice Tasks

1. Add a `reason` field to `JobOutcome`.
2. Change the retry limit to `3` and predict the attempts for each job.
3. Add a fourth job with priority `0`.
4. Add a check that prevents negative priority numbers.
5. Write a privacy note for dead-letter reports.

## ✅ Knowledge Check

1. How does `PriorityQueue` decide which item comes out first?
2. Why does `PrioritizedJob` use `field(compare=False)` for `job`?
3. What problem does a retry limit solve?
4. What belongs in a dead-letter summary?
5. Why should retry tests avoid random failures?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: lowest priority value, dataclass ordering, bounded attempts
  WATCH: dead-letter evidence, privacy-safe summaries, deterministic failures
END

PRACTICE
BEGIN
  EXTEND: reason, max attempts, priority validation
  KEEP: no infinite retry, no raw private payloads
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `PriorityQueue`](https://docs.python.org/3.14/library/queue.html#queue.PriorityQueue)
- [Official Python 3.14 documentation: dataclasses `field()`](https://docs.python.org/3.14/library/dataclasses.html#dataclasses.field)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/tutorial/errors.html)

## 🧭 Takeaways

- Priority queues are useful only when ordering rules are explicit.
- Retry loops need limits, attempt tracking, and reviewable failure records.
- Dead-letter handling protects evidence without blocking the whole queue.
