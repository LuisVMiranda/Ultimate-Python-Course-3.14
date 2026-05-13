# Cancellation, Stop Signals, and Shutdown

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain cooperative cancellation.
- Use `threading.Event` as a shared stop request.
- Compare sentinels, events, and `Queue.shutdown()`.
- Avoid worker loops that block forever.
- Design shutdown behavior that preserves unfinished work.

## 🧠 Layman Explanation

Cancellation is not yanking the power cord. It is telling workers, "Finish what is safe, stop taking new work, and report what happened." A well-designed worker checks for that message at known points.

> Key mental model: cancellation is a conversation between the coordinator and workers, not a surprise attack.

In Python thread code, `threading.Event` is a simple shared signal. One thread calls `set()`, and other threads check `is_set()` or wait with a timeout. Python 3.13 also added `Queue.shutdown()`, which Python 3.14 documents for winding down or immediately terminating a queue.

## 🌍 Why This Matters

Real systems need to stop for deployments, user cancellation, time budgets, failures, or maintenance. A queue worker that cannot stop cleanly can lose work, corrupt output, delay shutdown, or force a user to kill the whole program.

| Shutdown Tool | Best For | Caution |
|---|---|---|
| Sentinel item | Known number of workers | Needs one sentinel per worker |
| `threading.Event` | Shared stop request | Workers must check it regularly |
| `Queue.get(timeout=...)` | Avoiding endless blocking | Requires handling `Empty` |
| `Queue.shutdown(False)` | Stop new work and drain existing tasks | Requires Python 3.13+ awareness |
| `Queue.shutdown(True)` | Emergency termination | Can unblock `join()` before work is done |

Use the simplest tool that matches the reliability requirement. For beginner code, sentinels plus events are often easiest to reason about.

## 📚 Concept Walkthrough

| Concept | Meaning | Safe Habit |
|---|---|---|
| Cooperative stop | Worker checks a signal and exits itself | Check between tasks |
| Hard stop | Program abandons work immediately | Reserve for emergencies |
| Timeout polling | `get(timeout=...)` wakes periodically | Lets worker notice stop events |
| Drain | Finish already accepted tasks | Preserve user trust |
| Reject new work | Stop accepting more tasks | Prevent shutdown from moving target |

The official `threading.Event` docs describe an internal flag that can wake waiting threads. The official `queue` docs describe `Queue.shutdown()` and warn that immediate shutdown can violate the normal `join()` invariant.

## 💻 Code Example

This example uses a stop event and timeout polling so a worker can stop even when the queue is temporarily empty.

```python
from __future__ import annotations

from dataclasses import dataclass
from queue import Empty, Queue
from threading import Event, Thread
from time import sleep


@dataclass(frozen=True)
class AuditTask:
    task_id: str
    text: str


@dataclass(frozen=True)
class AuditResult:
    task_id: str
    status: str


def review_task(task: AuditTask) -> AuditResult:
    sleep(0.01)
    status = "needs-review" if "secret" in task.text.lower() else "ok"
    return AuditResult(task.task_id, status)


def worker(work_queue: Queue[AuditTask], stop_event: Event, results: list[AuditResult]) -> None:
    while not stop_event.is_set():
        try:
            task = work_queue.get(timeout=0.05)
        except Empty:
            continue
        try:
            results.append(review_task(task))
        finally:
            work_queue.task_done()


def run_with_time_budget(tasks: list[AuditTask], max_to_submit: int) -> list[AuditResult]:
    work_queue: Queue[AuditTask] = Queue()
    stop_event = Event()
    results: list[AuditResult] = []
    thread = Thread(target=worker, args=(work_queue, stop_event, results), name="audit-worker")
    thread.start()

    for task in tasks[:max_to_submit]:
        work_queue.put(task)
    work_queue.join()

    stop_event.set()
    thread.join(timeout=1)
    return sorted(results, key=lambda result: result.task_id)


if __name__ == "__main__":
    demo_tasks = [
        AuditTask("A-001", "Normal update"),
        AuditTask("A-002", "Mentions a placeholder secret"),
        AuditTask("A-003", "Routine note"),
    ]
    for result in run_with_time_budget(demo_tasks, max_to_submit=2):
        print(f"{result.task_id}: {result.status}")
```

## ⚠️ Common Mistakes

- Using a blocking `get()` with no timeout while expecting an event to stop the worker.
- Cancelling by abandoning output files halfway through a write.
- Treating immediate queue shutdown as the normal path.
- Accepting new work while shutdown is already in progress.
- Hiding cancelled or skipped work from the final report.

## 💡 Reminder

Design shutdown before you need it. A worker should know how to finish, skip, or report work when stop is requested.

## 🧼 Clean-Code Lens

- Use events for shared stop requests.
- Use sentinels when each worker needs a specific stop item.
- Use short `get()` timeouts when workers must notice events.
- Keep shutdown paths observable through result summaries.
- Avoid emergency shutdown unless preserving process control matters more than finishing tasks.

## 🧪 Practice Tasks

1. Add a result status named `skipped` for tasks not submitted.
2. Change the polling timeout and explain the responsiveness tradeoff.
3. Add a second worker and protect the result list with a lock.
4. Add a boolean flag that rejects new submissions after stop is requested.
5. Write a paragraph explaining when `Queue.shutdown(immediate=True)` would be risky.

## ✅ Knowledge Check

1. What does cooperative cancellation mean?
2. Why does the worker use `get(timeout=0.05)` instead of plain `get()`?
3. What does `threading.Event.set()` communicate?
4. Why can immediate queue shutdown be dangerous for `join()` assumptions?
5. What should a final report say about skipped or cancelled work?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: stop signal, timeout polling, event flag
  WATCH: immediate shutdown, unfinished work, visible report
END

PRACTICE
BEGIN
  ADD: skipped status, shared result protection, intake closed flag
  EXPLAIN: polling latency, shutdown risk, report honesty
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `threading.Event`](https://docs.python.org/3.14/library/threading.html#event-objects)
- [Official Python 3.14 documentation: terminating queues](https://docs.python.org/3.14/library/queue.html#terminating-queues)
- [Official Python 3.14 documentation: `Queue.get()`](https://docs.python.org/3.14/library/queue.html#queue.Queue.get)

## 🧭 Takeaways

- Cancellation should be cooperative, visible, and testable.
- Events and timeouts help worker threads notice stop requests.
- Immediate shutdown is an emergency tool, not the default beginner pattern.
