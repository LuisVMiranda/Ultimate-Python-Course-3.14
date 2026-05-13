# Processes vs Threads for CPU Work

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why separate processes can help CPU-bound Python work.
- Distinguish threads, async tasks, and processes in everyday language.
- Recognize the cost of starting processes and moving data between them.
- Write a small process-pool script for a fictional CPU-heavy workload.

## 🧠 Layman Explanation

Imagine a restaurant kitchen. Threads are several cooks working inside the same kitchen, sharing the same counter, tools, and storage. That can be excellent when one cook is waiting for water to boil, but it gets tricky when everyone needs the same cutting board. Processes are separate kitchens. They can cook at the same time with less shared clutter, but sending ingredients between kitchens takes effort.

> Key mental model: processes can use more CPU lanes, but every lane has setup, communication, and cleanup costs.

In Python, this matters because many pure Python CPU-bound operations are limited by the Global Interpreter Lock, often called the GIL. Threads can still be useful for I/O-bound work, but CPU-heavy calculations often need processes, native extensions, vectorized libraries, or a different design.

## 🌍 Why This Matters

Real teams use process-based parallelism for local batch jobs, report generation, data validation, image processing, static analysis, and CPU-heavy automation. The professional skill is not "use all cores everywhere." The professional skill is choosing processes only when the job is large enough, safe enough, and measurable enough to justify the extra complexity.

| Workload | Better First Tool | Why |
|---|---|---|
| Waiting for many web responses | Async or threads | The program mostly waits on I/O. |
| Parsing many large local records with pure Python logic | Processes | Multiple CPU cores can work independently. |
| Small list of tiny calculations | Simple loop | Process startup may cost more than the work. |
| NumPy or pandas operation | Vectorized library first | Native code may already use efficient loops. |
| Shared live application state | Usually not processes first | Cross-process state is harder to reason about. |

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| CPU-bound | The CPU is the bottleneck. | Hashing, parsing, scoring, compression-like loops. |
| I/O-bound | Waiting on files, network, or databases dominates. | Downloads, API calls, file reads. |
| Process | A separate Python interpreter with its own memory. | Parallel CPU jobs. |
| Serialization | Turning an object into bytes so it can cross a process boundary. | Sending input to workers and receiving results. |
| Overhead | Extra time and memory needed to coordinate work. | Startup cost, pickling, result transfer. |

## 💻 Code Example

This example scores fictional support-ticket batches. The scoring function intentionally does repeated CPU work, but the data is small and local. The point is the process shape, not the specific formula.

```python
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from hashlib import sha256
from os import process_cpu_count


@dataclass(frozen=True)
class TicketBatch:
    batch_id: str
    ticket_ids: tuple[str, ...]


def score_ticket(ticket_id: str) -> int:
    digest = ticket_id.encode("utf-8")
    for _ in range(2_000):
        digest = sha256(digest).digest()
    return sum(digest) % 100


def score_batch(batch: TicketBatch) -> tuple[str, int]:
    total = sum(score_ticket(ticket_id) for ticket_id in batch.ticket_ids)
    return batch.batch_id, total


def build_batches() -> list[TicketBatch]:
    return [
        TicketBatch("north", tuple(f"N-{number:03d}" for number in range(12))),
        TicketBatch("south", tuple(f"S-{number:03d}" for number in range(12))),
        TicketBatch("west", tuple(f"W-{number:03d}" for number in range(12))),
    ]


def main() -> None:
    workers = min(4, process_cpu_count() or 1)
    with ProcessPoolExecutor(max_workers=workers) as executor:
        results = list(executor.map(score_batch, build_batches()))

    for batch_id, total in sorted(results):
        print(f"{batch_id}: {total}")


if __name__ == "__main__":
    main()
```

Notice the shape:

- Worker functions are defined at the top level.
- Data sent to workers is simple and picklable.
- The process pool is inside `main()`.
- The script is protected by `if __name__ == "__main__":`.

## ⚠️ Common Mistakes

- Using processes for tiny work and then wondering why it is slower.
- Sending huge objects to every worker instead of sending compact job descriptions.
- Forgetting the `if __name__ == "__main__":` guard.
- Defining worker functions inside another function.
- Treating process output order as guaranteed when using completion-order APIs.

## 💡 Reminder

Start with the simplest correct program, measure it, and only add processes when the evidence says CPU work is the bottleneck.

## 🧼 Clean-Code Lens

- Give each worker one clear job.
- Pass small immutable inputs where possible.
- Return plain result objects instead of mutating shared state.
- Keep pool creation near application orchestration, not inside low-level helper functions.
- Document what was measured before claiming a process pool is faster.

## 🧪 Practice Tasks

1. Change the fictional ticket prefixes and verify the output still stays deterministic.
2. Add one more `TicketBatch` and explain whether the worker count should automatically increase.
3. Reduce the loop count in `score_ticket()` and predict whether multiprocessing becomes less useful.
4. Rewrite the result printing so it includes the number of tickets per batch.

## ✅ Knowledge Check

1. What makes a workload CPU-bound?
2. Why can processes help pure Python CPU-heavy work more than threads?
3. What cost does a process pool add before any useful work is done?
4. Why should the worker input be compact?
5. Why is "use all cores" not always the best default?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: CPU bottleneck, GIL, process startup, serialization, measurement
  WATCH: tiny jobs may become slower with multiprocessing
END

PRACTICE
BEGIN
  CHANGE: local fictional values only
  OBSERVE: deterministic totals, worker count cap, output fields
  AVOID: claiming speedup without timing evidence
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `multiprocessing`](https://docs.python.org/3.14/library/multiprocessing.html)
- [Official Python 3.14 documentation: `concurrent.futures`](https://docs.python.org/3.14/library/concurrent.futures.html)
- [Official Python 3.14 documentation: Global Interpreter Lock glossary entry](https://docs.python.org/3.14/glossary.html#term-global-interpreter-lock)

## 🧭 Takeaways

- Processes are useful for independent CPU-heavy jobs.
- Processes are not free; startup and serialization matter.
- The safest beginner pattern is top-level worker functions, compact inputs, returned results, and a guarded `main()`.

