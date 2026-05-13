# Queue Maxsize and Backpressure

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain backpressure in plain language.
- Use `Queue(maxsize=...)` to limit pending work.
- Use `put()` timeouts instead of blocking forever.
- Track accepted and rejected work safely.
- Choose queue sizes with honest tradeoffs.

## 🧠 Layman Explanation

Backpressure is the system saying, "Slow down, I am full." Imagine a restaurant kitchen with a small counter for orders. If the counter is full, the waiter should pause or return later instead of piling orders on the floor.

> Key mental model: a bounded queue makes overload visible before memory, latency, or trust quietly collapses.

In Python, `Queue(maxsize=3)` does not mean only three tasks can ever run. It means only three unfinished handoff slots can be waiting in that queue at one time. Once the queue reaches that limit, `put()` can block or time out.

## 🌍 Why This Matters

Unbounded queues are comfortable during demos and dangerous under real load. If producers add work faster than workers finish it, an unbounded queue can grow until memory usage, delay, or user frustration becomes the real failure.

| Design Choice | Benefit | Risk |
|---|---|---|
| Unbounded queue | Simple demo setup | Overload can hide until too late |
| Small bounded queue | Fast overload signal | Producers may reject too aggressively |
| Large bounded queue | Absorbs short bursts | Work may wait too long |
| Timeout on `put()` | Avoids stuck producers | Requires clear rejection handling |

Backpressure is not a punishment. It is feedback. Professional systems use that feedback to pause, reject, retry later, shed low-priority work, or alert humans.

## 📚 Concept Walkthrough

| Queue Feature | Meaning | Professional Habit |
|---|---|---|
| `maxsize` | Upper bound for queued items | Pick a limit based on memory and acceptable wait |
| `put(item, timeout=...)` | Try to enqueue within a time budget | Avoid blocking forever |
| `Full` | Queue could not accept an item | Record a clear rejection |
| `qsize()` | Approximate size only | Do not use it for correctness |
| Backpressure | Producers feel downstream limits | Make overload explicit |

The official documentation warns that `qsize()`, `empty()`, and `full()` are approximate. They are useful for rough reporting, not for deciding correctness in a multi-threaded program.

## 💻 Code Example

This example uses a bounded queue to accept a small burst of fictional report jobs. It records rejected work rather than waiting forever.

```python
from __future__ import annotations

from dataclasses import dataclass
from queue import Full, Queue


@dataclass(frozen=True)
class ReportJob:
    job_id: str
    rows: int


@dataclass(frozen=True)
class IntakeSummary:
    accepted: list[str]
    rejected: list[str]


def submit_jobs(jobs: list[ReportJob], capacity: int) -> IntakeSummary:
    if capacity < 1:
        raise ValueError("capacity must be at least 1")

    queue: Queue[ReportJob] = Queue(maxsize=capacity)
    accepted: list[str] = []
    rejected: list[str] = []

    for job in jobs:
        try:
            queue.put(job, block=False)
        except Full:
            rejected.append(job.job_id)
        else:
            accepted.append(job.job_id)

    return IntakeSummary(accepted=accepted, rejected=rejected)


def run_demo() -> IntakeSummary:
    jobs = [
        ReportJob("R-001", 120),
        ReportJob("R-002", 80),
        ReportJob("R-003", 450),
        ReportJob("R-004", 30),
    ]
    return submit_jobs(jobs, capacity=2)


if __name__ == "__main__":
    summary = run_demo()
    print(f"Accepted: {summary.accepted}")
    print(f"Rejected: {summary.rejected}")
```

## ⚠️ Common Mistakes

- Treating `maxsize` as a performance tuning knob instead of an overload boundary.
- Calling `put()` with no timeout from a user-facing thread.
- Using `qsize()` as proof that a later `get()` will not block.
- Rejecting work without a reason the caller can understand.
- Making the queue huge because fixing worker speed feels harder.

## 💡 Reminder

A bounded queue forces you to decide what should happen when work arrives faster than it can be completed.

## 🧼 Clean-Code Lens

- Validate capacity values before creating the queue.
- Separate intake decisions from worker logic.
- Return accepted and rejected identifiers explicitly.
- Use `Full` as a normal overload signal, not a crash.
- Document why a queue size is acceptable for the workload.

## 🧪 Practice Tasks

1. Change the capacity to `3` and predict the accepted jobs.
2. Add a `rejection_reason` string to the summary.
3. Reject jobs with more than `300` rows before enqueueing them.
4. Add a test-style assertion for `capacity=1`.
5. Write a note explaining why `qsize()` should not control correctness.

## ✅ Knowledge Check

1. What does backpressure mean in a queue-based program?
2. Why can an unbounded queue become dangerous?
3. What does `Queue(maxsize=2)` limit?
4. Why is `qsize()` not a reliable correctness check?
5. What should code do when a queue raises `Full`?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: overload signal, bounded waiting, approximate size
  WATCH: memory growth, caller feedback, Full exception
END

PRACTICE
BEGIN
  CHANGE: capacity, validation rules, summary fields
  VERIFY: accepted count, rejected count, clear reason
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `Queue.put()` and `queue.Full`](https://docs.python.org/3.14/library/queue.html#queue.Queue.put)
- [Official Python 3.14 documentation: `Queue.qsize()` caveats](https://docs.python.org/3.14/library/queue.html#queue.Queue.qsize)
- [Official Python 3.14 documentation: `time.monotonic()`](https://docs.python.org/3.14/library/time.html#time.monotonic)

## 🧭 Takeaways

- Backpressure turns overload into an explicit design decision.
- `maxsize` protects memory and latency only when producers handle `Full`.
- Queue size observations are approximate; correctness needs `put()`, `get()`, `task_done()`, and `join()` discipline.
