# 03 - Threads, Queues, and Shared State

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain when threads are useful in Python.
- Use `queue.Queue` to distribute work safely.
- Protect shared state with `threading.Lock`.
- Recognize common thread deadlocks and race conditions.
- Design threaded examples with bounded workers and clean shutdown.

## 🧠 Layman Explanation

A thread is like adding another worker inside the same workshop. All workers can reach the same shelves, notebooks, and tools. That is convenient because sharing data is easy. It is also risky because two workers can grab or change the same thing at the wrong time.

> Mental model: threads share the same room, so coordination matters.

The usual beginner mistake is thinking "shared memory" means "easy." Shared memory is powerful only when the rules are clear.

## 🌍 Why This Matters

Threads are common when Python code uses blocking operations:

- Checking many URLs with `urllib.request`.
- Reading many files.
- Waiting on subprocesses.
- Calling synchronous APIs.
- Keeping a simple app responsive while one task waits.

In standard CPython builds, threads are usually not the first choice for CPU-heavy pure Python loops because of the Global Interpreter Lock, often called the GIL. They are still useful for I/O-bound work.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Thread | A worker inside the same process | Overlap blocking I/O |
| `Thread` | Object that runs a target function | Manual thread control |
| `ThreadPoolExecutor` | Managed pool of worker threads | Easier task submission |
| `queue.Queue` | Thread-safe work line | Producer/consumer workflows |
| Lock | One-at-a-time access rule | Protect shared mutable state |
| Sentinel | Special value meaning "stop" | Graceful worker shutdown |
| Daemon thread | Background thread that may be killed at exit | Avoid for important work |

## 💻 Queue-Based Worker Example

This example simulates a small support-ticket checker. It uses a queue for work distribution and a lock only for the shared results list.

```python
from dataclasses import dataclass
from queue import Queue
from threading import Lock, Thread
import time


@dataclass(frozen=True, slots=True)
class TicketCheck:
    ticket_id: str
    delay_seconds: float


@dataclass(frozen=True, slots=True)
class TicketResult:
    ticket_id: str
    status: str


def check_ticket(ticket: TicketCheck) -> TicketResult:
    time.sleep(ticket.delay_seconds)
    return TicketResult(ticket_id=ticket.ticket_id, status="checked")


def worker(
    work_queue: Queue[TicketCheck | None],
    results: list[TicketResult],
    results_lock: Lock,
) -> None:
    while True:
        item = work_queue.get()
        try:
            if item is None:
                return

            result = check_ticket(item)
            with results_lock:
                results.append(result)
        finally:
            work_queue.task_done()


def run_ticket_checks(
    tickets: list[TicketCheck],
    worker_count: int,
) -> list[TicketResult]:
    if worker_count < 1:
        raise ValueError("worker_count must be at least 1")

    work_queue: Queue[TicketCheck | None] = Queue()
    results: list[TicketResult] = []
    results_lock = Lock()

    threads = [
        Thread(
            target=worker,
            args=(work_queue, results, results_lock),
            name=f"ticket-worker-{number}",
        )
        for number in range(worker_count)
    ]

    for thread in threads:
        thread.start()

    for ticket in tickets:
        work_queue.put(ticket)

    for _ in threads:
        work_queue.put(None)

    work_queue.join()

    for thread in threads:
        thread.join()

    return sorted(results, key=lambda result: result.ticket_id)
```

The queue handles safe work distribution. The lock protects the shared list. Sorting keeps output stable.

## 🔒 Why the Lock Exists

Some operations may look harmless because they are short. Professional code should avoid depending on implementation accidents. If multiple workers mutate the same object, either protect the mutation or redesign so each worker returns a result to a coordinator.

| Shared Pattern | Safer Choice |
|---|---|
| Many threads append to one list | Lock around mutation or collect futures in main thread |
| Many threads update one dict | Lock or use queue messages |
| Many threads increment one counter | Lock or aggregate per-worker counts |
| Workers print directly | Return structured results and print once |
| Workers write the same file | Single writer thread or separate files |

## 💻 ThreadPoolExecutor Alternative

For many cases, `ThreadPoolExecutor` is simpler than manual threads:

```python
from concurrent.futures import ThreadPoolExecutor


def run_ticket_checks_with_pool(
    tickets: list[TicketCheck],
    max_workers: int,
) -> list[TicketResult]:
    if max_workers < 1:
        raise ValueError("max_workers must be at least 1")

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        results = list(executor.map(check_ticket, tickets))

    return sorted(results, key=lambda result: result.ticket_id)
```

Use manual `Thread` and `Queue` when you need a producer/consumer pipeline. Use `ThreadPoolExecutor` when you have a batch of independent function calls.

## ⚠️ Common Mistakes

- Starting threads but never joining them.
- Using unlimited thread counts.
- Sharing mutable data without a lock or ownership rule.
- Holding a lock while doing slow I/O.
- Calling `queue.task_done()` only on success and causing `join()` to wait forever.
- Depending on `Queue.empty()` or `qsize()` for correctness.
- Hiding exceptions inside worker threads without reporting them.

## 💡 Reminder

Threads are often good for waiting on I/O. They are not permission to mutate shared data casually.

## 🧼 Clean-Code Lens

- Name worker threads for debugging.
- Keep worker functions small.
- Use queues for work ownership.
- Use locks for short critical sections only.
- Keep I/O outside locked sections.
- Return or store structured results.
- Stop workers explicitly with sentinels or a documented shutdown method.

## 🧪 Practice Tasks

1. Create a queue-based worker program that checks simulated support tickets.
2. Add a lock-protected shared `results` list.
3. Move `time.sleep()` outside the locked section if it is inside one.
4. Add validation for `worker_count`.
5. Rewrite the same behavior with `ThreadPoolExecutor` and compare readability.

## ✅ Knowledge Check

1. Why are threads often useful for I/O-bound work?
2. What problem does `queue.Queue` solve?
3. Why should a lock protect only a short section of code?
4. What does a sentinel value do in a worker loop?
5. Why is `Queue.empty()` not a reliable correctness check?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: Queue, Thread, worker loop, simulated delay
END

TASK 2
BEGIN
  CONSIDER: Lock, with results_lock, append result
END

TASK 3
BEGIN
  CONSIDER: sleep before lock, fast critical section, reduced blocking
END

TASK 4
BEGIN
  CONSIDER: worker_count >= 1, upper limit if needed, ValueError
END

TASK 5
BEGIN
  CONSIDER: ThreadPoolExecutor, executor.map, independent work
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: blocking waits, safe handoff, critical section, stop signal, approximate state
END
```

## 🔗 Resources

- [Python 3.14 `threading` documentation](https://docs.python.org/3.14/library/threading.html)
- [Python 3.14 `queue` documentation](https://docs.python.org/3.14/library/queue.html)
- [Python 3.14 `concurrent.futures.ThreadPoolExecutor`](https://docs.python.org/3.14/library/concurrent.futures.html#threadpoolexecutor)
- [Python support for free threading](https://docs.python.org/3/howto/free-threading-python.html)
- [Python 3.14 `time` documentation](https://docs.python.org/3.14/library/time.html)

## 🧭 Takeaways

- Threads share memory inside one process.
- Queues are a clean way to hand work to threads.
- Locks protect shared mutable state, but locked sections should stay small.
- Thread pools are simpler for independent I/O-bound tasks.
- Correct shutdown and exception handling matter as much as speed.

