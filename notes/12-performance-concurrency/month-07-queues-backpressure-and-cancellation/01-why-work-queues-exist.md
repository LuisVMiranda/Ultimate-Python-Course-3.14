# Why Work Queues Exist

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain work queues in everyday language.
- Describe the producer-consumer pattern.
- Use a small `queue.Queue` example with one worker.
- Identify why queues are safer than shared lists for threaded handoffs.
- Keep worker results structured and testable.

## 🧠 Layman Explanation

A work queue is like a service counter. One person places tickets in order, and another person takes the next ticket when they are ready. The person adding tickets does not need to know exactly when the worker will finish. The worker does not need to search the whole office for tasks.

> Key mental model: a queue is a controlled handoff point between "work arrives" and "work gets done."

In Python, `queue.Queue` gives threaded programs a safe place to exchange work. It handles the locking needed for multiple producers and multiple consumers, so you do not build a fragile shared-list system by hand.

## 🌍 Why This Matters

Queues appear in background jobs, web request processing, logging systems, file pipelines, build tools, monitoring scripts, and desktop apps that keep the interface responsive. A professional developer uses queues to make work ownership clear.

| Situation | Without a Queue | With a Queue |
|---|---|---|
| Several tasks arrive quickly | Shared list needs manual locking | Producers call `put()` |
| Worker is temporarily busy | Caller may block in the wrong place | Work waits in order |
| More than one worker exists | Race conditions are easy | Workers call `get()` safely |
| Results need review | Printed text disappears | Structured results are collected |

Queues do not make bad work safe by themselves. They are coordination tools. You still need validation, timeouts, cancellation, error handling, and tests.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Producer | Code that creates work items | Read support tickets from a local file |
| Consumer | Code that processes work items | Classify each support ticket |
| Queue | Thread-safe handoff between producers and consumers | Store `Ticket` objects |
| Result | Structured output from completed work | Keep status, category, and detail |
| Sentinel | Special item that tells a worker to stop | End the worker loop cleanly |

The official Python documentation describes `queue.Queue` as useful for exchanging information safely between threads. That safety is the reason this month starts with queues before adding retries, shutdown, and capstone behavior.

## 💻 Code Example

This example uses a queue to process three fictional support tickets. It keeps the work local, uses a sentinel to stop the worker, and stores structured results instead of printing from inside the worker.

```python
from __future__ import annotations

from dataclasses import dataclass
from queue import Queue
from threading import Thread


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    message: str


@dataclass(frozen=True)
class TicketResult:
    ticket_id: str
    category: str


STOP = object()


def classify(ticket: Ticket) -> TicketResult:
    text = ticket.message.lower()
    if "password" in text:
        category = "account"
    elif "slow" in text:
        category = "performance"
    else:
        category = "general"
    return TicketResult(ticket.ticket_id, category)


def worker(work_queue: Queue[Ticket | object], results: list[TicketResult]) -> None:
    while True:
        item = work_queue.get()
        try:
            if item is STOP:
                return
            results.append(classify(item))
        finally:
            work_queue.task_done()


def run_demo() -> list[TicketResult]:
    work_queue: Queue[Ticket | object] = Queue()
    results: list[TicketResult] = []
    thread = Thread(target=worker, args=(work_queue, results), name="ticket-worker")
    thread.start()

    tickets = [
        Ticket("T-001", "Password reset link expired."),
        Ticket("T-002", "Dashboard feels slow today."),
        Ticket("T-003", "Please update the billing contact."),
    ]
    for ticket in tickets:
        work_queue.put(ticket)
    work_queue.put(STOP)

    work_queue.join()
    thread.join(timeout=1)
    return sorted(results, key=lambda result: result.ticket_id)


if __name__ == "__main__":
    for result in run_demo():
        print(f"{result.ticket_id}: {result.category}")
```

## ⚠️ Common Mistakes

- Sharing a plain list of pending work between threads without a lock.
- Letting workers print output instead of returning structured results.
- Forgetting the stop signal and leaving a worker blocked forever.
- Calling `task_done()` only on successful items.
- Assuming a queue automatically validates task data.

## 💡 Reminder

Use queues to clarify ownership: producers submit work, workers process work, and the coordinator decides when the system is finished.

## 🧼 Clean-Code Lens

- Put task data in small dataclasses.
- Keep classification logic separate from queue mechanics.
- Use one clear sentinel value for shutdown.
- Call `task_done()` in a `finally` block after each `get()`.
- Keep results structured so tests can inspect them.

## 🧪 Practice Tasks

1. Add a fourth ticket that should become category `security`.
2. Change the result dataclass to include a short `detail` field.
3. Add a second worker and explain why result order may change.
4. Write a test-like assertion that verifies three tickets were processed.
5. Replace one ticket message with an empty string and decide how to classify it.

## ✅ Knowledge Check

1. What problem does a queue solve in a threaded program?
2. What is the difference between a producer and a consumer?
3. Why does the worker call `task_done()` inside `finally`?
4. Why is a structured `TicketResult` better than printing inside the worker?
5. What can go wrong if no sentinel is added?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: handoff boundary, producer role, consumer role
  WATCH: task_done in finally, structured results, worker shutdown
END

PRACTICE
BEGIN
  EXTEND: category rules, result fields, more workers
  VERIFY: count results, sort before checking, handle empty messages
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `queue`](https://docs.python.org/3.14/library/queue.html)
- [Official Python 3.14 documentation: `threading`](https://docs.python.org/3.14/library/threading.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- A queue is a safe handoff point, not magic performance dust.
- Producers and consumers should have separate responsibilities.
- A beginner-friendly worker loop still needs shutdown, task tracking, and structured results.
