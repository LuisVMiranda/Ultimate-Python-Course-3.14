# Producer-Consumer Workers and `task_done()`

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small producer-consumer pipeline.
- Explain the unfinished-task counter behind `task_done()` and `join()`.
- Use multiple worker threads without depending on result order.
- Collect worker errors as data.
- Avoid common queue deadlocks.

## 🧠 Layman Explanation

Putting an item in a queue is like writing a chore on a shared board. Taking the item from the queue is not the same as finishing the chore. Someone still needs to mark it done.

> Key mental model: `get()` says "I picked up the task"; `task_done()` says "I finished handling it."

`Queue.join()` waits until every item that was put into the queue has received a matching `task_done()` call. If one worker forgets `task_done()`, `join()` can wait forever.

## 🌍 Why This Matters

Professional worker systems need a reliable way to know when a batch is complete. Without task tracking, a script may exit early, write incomplete reports, or hang without explanation.

| Step | Queue Method | What It Means |
|---|---|---|
| Add work | `put(item)` | Unfinished-task count increases |
| Take work | `get()` | A worker has claimed one item |
| Finish work | `task_done()` | Unfinished-task count decreases |
| Wait for batch | `join()` | Coordinator waits until count reaches zero |

Multiple workers improve throughput for waiting-heavy tasks, but they also make completion order less predictable. Tests should usually sort results or compare sets instead of assuming the same worker finishes first every time.

## 📚 Concept Walkthrough

| Part | Responsibility | Failure Mode |
|---|---|---|
| Producer | Adds validated jobs | Adds bad data or too much work |
| Worker | Gets jobs and handles each one | Forgets `task_done()` on errors |
| Result sink | Stores completed summaries | Assumes worker order is stable |
| Coordinator | Starts workers, sends stops, joins | Stops workers too early |
| Test | Verifies counts and statuses | Depends on fragile timing |

The official documentation states that `task_done()` should be called for each item retrieved with `get()`. Calling it too many times raises `ValueError`; calling it too few times leaves `join()` waiting.

## 💻 Code Example

This example processes fictional notification jobs. It catches expected per-job errors and records them as results.

```python
from __future__ import annotations

from dataclasses import dataclass
from queue import Queue
from threading import Lock, Thread


@dataclass(frozen=True)
class NotificationJob:
    job_id: str
    recipient: str
    message: str


@dataclass(frozen=True)
class NotificationResult:
    job_id: str
    status: str
    detail: str


STOP = object()


class ResultLog:
    def __init__(self) -> None:
        self._lock = Lock()
        self._rows: list[NotificationResult] = []

    def add(self, result: NotificationResult) -> None:
        with self._lock:
            self._rows.append(result)

    def rows(self) -> list[NotificationResult]:
        with self._lock:
            return list(self._rows)


def handle_notification(job: NotificationJob) -> NotificationResult:
    if "@" not in job.recipient:
        return NotificationResult(job.job_id, "error", "recipient is not email-like")
    if not job.message.strip():
        return NotificationResult(job.job_id, "error", "message is empty")
    return NotificationResult(job.job_id, "ok", "queued for fake local delivery")


def worker(work_queue: Queue[NotificationJob | object], results: ResultLog) -> None:
    while True:
        item = work_queue.get()
        try:
            if item is STOP:
                return
            results.add(handle_notification(item))
        finally:
            work_queue.task_done()


def run_pipeline(jobs: list[NotificationJob], workers: int = 2) -> list[NotificationResult]:
    if workers < 1:
        raise ValueError("workers must be at least 1")

    work_queue: Queue[NotificationJob | object] = Queue()
    results = ResultLog()
    threads = [
        Thread(target=worker, args=(work_queue, results), name=f"notify-worker-{index}")
        for index in range(workers)
    ]
    for thread in threads:
        thread.start()
    for job in jobs:
        work_queue.put(job)
    for _ in threads:
        work_queue.put(STOP)

    work_queue.join()
    for thread in threads:
        thread.join(timeout=1)

    return sorted(results.rows(), key=lambda result: result.job_id)


if __name__ == "__main__":
    demo_jobs = [
        NotificationJob("N-001", "team@example.invalid", "Daily report is ready."),
        NotificationJob("N-002", "missing-address", "Please review the queue."),
        NotificationJob("N-003", "ops@example.invalid", ""),
    ]
    for row in run_pipeline(demo_jobs):
        print(f"{row.job_id}: {row.status} - {row.detail}")
```

## ⚠️ Common Mistakes

- Calling `join()` before all intended work has been put into the queue.
- Forgetting to send one stop signal per worker.
- Calling `task_done()` only in the success path.
- Mutating shared result lists without a lock.
- Writing tests that require workers to finish in the same order every run.

## 💡 Reminder

Every successful `put()` needs one matching `task_done()`, including stop signals if they were also placed in the queue.

## 🧼 Clean-Code Lens

- Keep worker loops small and boring.
- Store shared results behind a tiny thread-safe class.
- Validate worker count before starting threads.
- Sort results before display or tests when ordering is not part of the contract.
- Treat per-item failures as data that belongs in the result log.

## 🧪 Practice Tasks

1. Add a job with a whitespace-only recipient and return a clear error.
2. Change the number of workers to `3` and verify all jobs still finish.
3. Add an `attempts` field to `NotificationResult`.
4. Add an assertion that exactly one result has status `ok`.
5. Explain why the stop signals also receive `task_done()`.

## ✅ Knowledge Check

1. What does `Queue.join()` wait for?
2. Why is `get()` not enough to prove a task is complete?
3. Why does the example protect `ResultLog` with a lock?
4. Why should tests avoid depending on worker completion order?
5. What happens if there are fewer stop signals than workers?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: unfinished-task counter, get versus done, shared result lock
  WATCH: result ordering, one sentinel per worker, join deadlock
END

PRACTICE
BEGIN
  ADD: validation, worker count, attempts field
  VERIFY: result counts, sorted rows, matching task_done calls
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: waiting for queue task completion](https://docs.python.org/3.14/library/queue.html#queue.Queue.join)
- [Official Python 3.14 documentation: `Queue.task_done()`](https://docs.python.org/3.14/library/queue.html#queue.Queue.task_done)
- [Official Python 3.14 documentation: `threading.Lock`](https://docs.python.org/3.14/library/threading.html#lock-objects)

## 🧭 Takeaways

- `join()` is only trustworthy when every worker calls `task_done()` correctly.
- Multiple workers make order less predictable, so tests should focus on the contract.
- Error results are usually better than hidden worker crashes in beginner queue systems.
