# Job Queues and Worker Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a queue does for background work.
- Use `queue.Queue` to coordinate one local worker thread safely.
- Keep worker code separate from web handler code.
- Avoid common race-condition and shutdown mistakes.
- Describe when a local queue is not enough for production.

## 🧠 Layman Explanation

A queue is a line of work tickets. The web handler adds a ticket to the end of the line. The worker takes the next ticket, does the work, and marks the ticket complete. The line prevents every request from trying to do slow work at the same time.

> Key mental model: the queue is a handoff point between fast web code and slower worker code.

The queue should carry small job identifiers or commands, not giant private payloads.

## 🌍 Why This Matters

Queues appear in backend roles constantly. They power email delivery, webhooks, analytics imports, billing syncs, AI batch jobs, report generation, and data cleanup. Even when a team uses Celery, RQ, Dramatiq, cloud queues, or managed brokers, the core design is the same: enqueue intentionally, process safely, record results.

Python's standard library `queue.Queue` is useful for learning thread-safe coordination in one process. It is not a durable production broker because queued work disappears if the process exits.

## 📚 Concept Walkthrough

| Boundary | Responsibility |
|---|---|
| Handler | Validate request and enqueue a job ID. |
| Queue | Hold pending job IDs in a safe order. |
| Worker | Pull one job ID, execute work, and record status. |
| Job store | Keep durable job state and inputs. |
| Shutdown signal | Tell the worker to stop cleanly. |

| Production Concern | Local Learning Version |
|---|---|
| Durable broker | `queue.Queue` plus clear warning. |
| Multiple processes | One worker thread. |
| Retry scheduler | Attempt count and manual requeue. |
| Observability | Structured log messages without secrets. |

## 💻 Code Example

This example uses a sentinel object to stop the worker without guessing whether the queue is empty.

```python
from dataclasses import dataclass, field
from enum import StrEnum
import queue
import threading


class JobStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


STOP = object()


@dataclass
class JobRecord:
    job_id: int
    report_name: str
    status: JobStatus = JobStatus.PENDING
    attempts: int = 0
    result: str = ""


@dataclass
class JobStore:
    jobs: dict[int, JobRecord] = field(default_factory=dict)

    def mark_running(self, job_id: int) -> JobRecord:
        job = self.jobs[job_id]
        job.status = JobStatus.RUNNING
        job.attempts += 1
        return job

    def mark_succeeded(self, job_id: int, result: str) -> None:
        job = self.jobs[job_id]
        job.status = JobStatus.SUCCEEDED
        job.result = result

    def mark_failed(self, job_id: int, reason: str) -> None:
        job = self.jobs[job_id]
        job.status = JobStatus.FAILED
        job.result = reason


def generate_report(report_name: str) -> str:
    cleaned = report_name.strip()
    if not cleaned:
        raise ValueError("Report name is required.")
    return f"Generated report: {cleaned}"


def worker_loop(work_queue: queue.Queue[object], store: JobStore) -> None:
    while True:
        item = work_queue.get()
        try:
            if item is STOP:
                return

            job_id = int(item)
            job = store.mark_running(job_id)
            result = generate_report(job.report_name)
            store.mark_succeeded(job_id, result)
        except (KeyError, ValueError) as error:
            if item is not STOP:
                store.mark_failed(int(item), type(error).__name__)
        finally:
            work_queue.task_done()


def start_worker(work_queue: queue.Queue[object], store: JobStore) -> threading.Thread:
    thread = threading.Thread(
        target=worker_loop,
        args=(work_queue, store),
        name="report-worker",
        daemon=False,
    )
    thread.start()
    return thread
```

The worker uses `task_done()` in `finally` so `queue.join()` can finish even when one job fails.

## ⚠️ Common Mistakes

- Passing huge private report data through the queue instead of a job ID.
- Reading and writing shared dictionaries from many threads without a clear boundary.
- Forgetting `task_done()`, which can make shutdown wait forever.
- Using daemon threads to hide shutdown problems.
- Assuming an in-memory queue survives a process crash.

## 💡 Reminder

One process and one local queue are good for learning boundaries, not for durable production work.

## 🧼 Clean-Code Lens

- Use small queue messages such as job IDs.
- Keep the worker loop boring: get, mark running, execute, mark result, acknowledge.
- Put business work in testable functions outside the thread loop.
- Use named threads so logs are easier to read.
- Add locks or move to durable storage before sharing mutable state across multiple worker threads.

## 🧪 Practice Tasks

1. Add a `threading.Lock` inside `JobStore` and protect status changes.
2. Add a maximum attempts rule that avoids endless retries.
3. Change the queue item from a bare integer to a dataclass with `job_id` and `job_type`.
4. Add a small `main()` function that starts the worker, enqueues two jobs, waits with `join()`, and sends `STOP`.
5. Explain why the report generator should be testable without starting a thread.

## ✅ Knowledge Check

1. What does the queue separate?
2. Why should the queue carry a job ID instead of a full private report?
3. What does `task_done()` help with?
4. Why is a local in-memory queue not durable?
5. What worker logic should be moved into normal testable functions?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: lock, max attempts, command dataclass, join, STOP sentinel
  WATCH: unbounded retries, private payloads, daemon-only shutdown
END

KNOWLEDGE CHECK
BEGIN
  USE: handler-worker boundary, job ID, task_done, process crash, pure business function
END
```

## 🔗 Resources

- [Official Python `queue` documentation](https://docs.python.org/3.14/library/queue.html)
- [Official Python `threading` documentation](https://docs.python.org/3.14/library/threading.html)
- [Official Python `logging` documentation](https://docs.python.org/3.14/library/logging.html)

## 🧭 Takeaways

- Queues make background handoffs explicit.
- Workers should process small job identifiers and update stored job state.
- Threaded examples need careful shutdown and shared-state boundaries.
- Production queues must survive process restarts and expose failures.
