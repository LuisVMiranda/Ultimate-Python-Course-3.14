# Shared-State Audit and Lock Discipline

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Find shared mutable state that deserves review under free-threaded Python.
- Explain why internal container locks are not a design contract.
- Protect multi-step updates with explicit locks.
- Prefer ownership and message passing when they keep code simpler.

## 🧠 Layman Explanation

Shared mutable state is like a shared whiteboard. If two people erase and rewrite the same area at the same time, the final board may not show what either person intended. The old GIL often made those collisions less visible because only one thread ran Python bytecode at a time. Free-threaded Python makes it more important to decide who owns the whiteboard and when others may write.

> Key mental model: a lock is a small meeting rule around one shared thing.

## 🌍 Why This Matters

Many real projects contain counters, caches, registries, queues, warning filters, global settings, reusable iterators, and in-memory reports. Some are safe because they are read-only. Some are safe because one thread owns them. Some need explicit synchronization. Some should be redesigned.

| Shared Object | Risk Under Threaded Parallelism | Safer Pattern |
|---|---|---|
| Counter dictionary | Lost or interleaved multi-step updates. | Lock around read-modify-write or aggregate in parent. |
| Shared list | Order surprises and unclear ownership. | Queue messages or return per-worker results. |
| Shared iterator | Duplicate or missing items. | Partition input before starting workers. |
| Global settings | Runtime changes affect unrelated threads. | Immutable config object passed to workers. |
| Warning filters | Global mutation may affect other work. | Context-aware warnings when available and narrow scope. |

## 📚 Concept Walkthrough

Built-in containers in current free-threaded CPython use internal protections for some concurrent operations. That does not mean your program has a clear thread-safety design. A business rule usually takes more than one operation:

1. Read a value.
2. Decide what should happen.
3. Update one or more values.
4. Report or store the result.

That full sequence is the critical section. The lock should protect the full sequence, not only one tiny container operation.

## 💻 Code Example

This example shows a small inventory-style status counter. Workers return local counts, then the parent merges them under one clear ownership rule.

```python
from __future__ import annotations

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from threading import Lock


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    status: str


class SafeStatusSummary:
    def __init__(self) -> None:
        self._counts: Counter[str] = Counter()
        self._lock = Lock()

    def add_counts(self, counts: Counter[str]) -> None:
        with self._lock:
            self._counts.update(counts)

    def snapshot(self) -> dict[str, int]:
        with self._lock:
            return dict(self._counts)


def summarize_chunk(tickets: list[Ticket]) -> Counter[str]:
    local_counts: Counter[str] = Counter()
    for ticket in tickets:
        if not ticket.status.strip():
            raise ValueError(f"ticket {ticket.ticket_id} has a blank status")
        local_counts[ticket.status.lower()] += 1
    return local_counts


def chunk_items(items: list[Ticket], size: int) -> list[list[Ticket]]:
    if size <= 0:
        raise ValueError("size must be positive")
    return [items[index : index + size] for index in range(0, len(items), size)]


def summarize_tickets(tickets: list[Ticket], workers: int = 2) -> dict[str, int]:
    if workers < 1:
        raise ValueError("workers must be at least 1")

    summary = SafeStatusSummary()
    chunks = chunk_items(tickets, size=2)
    with ThreadPoolExecutor(max_workers=workers) as executor:
        for counts in executor.map(summarize_chunk, chunks):
            summary.add_counts(counts)
    return summary.snapshot()


def main() -> None:
    tickets = [
        Ticket("T-100", "open"),
        Ticket("T-101", "closed"),
        Ticket("T-102", "open"),
        Ticket("T-103", "blocked"),
    ]
    print(summarize_tickets(tickets))


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Locking only the final assignment while leaving the decision step unprotected.
- Sharing one iterator between worker threads.
- Mutating global settings during worker execution.
- Assuming a data race is harmless because the result looked correct once.
- Using one giant lock around unrelated state and then blaming Python for poor scaling.

## 💡 Reminder

Design the ownership rule before choosing the lock.

## 🧼 Clean-Code Lens

- Name lock-protected classes clearly.
- Keep lock scope as small as correctness allows.
- Return local worker results when that removes shared mutation.
- Snapshot shared state before formatting or writing reports.
- Add tests for invalid inputs, not just successful threaded runs.

## 🧪 Practice Tasks

1. Add a new `priority` field to `Ticket` and count priority levels separately.
2. Replace `SafeStatusSummary` with a parent-only merge and compare the design.
3. Add a validation rule that only accepts `open`, `closed`, or `blocked`.
4. Write a test plan that would catch a blank status.
5. Explain why sharing one iterator across threads is risky.

## ✅ Knowledge Check

1. What is a critical section?
2. Why are internal container locks not a substitute for program design?
3. Why does the example count locally before merging?
4. What problem does `snapshot()` avoid?
5. When might a queue be better than a shared list?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: multi-step update, implementation detail, local aggregation, consistent read, ownership boundary
  WATCH: do not rely on accidental serialization
END

PRACTICE
BEGIN
  EXTEND: priority field, allowed statuses, validation
  COMPARE: lock merge versus parent-only merge
  TEST: blank status and deterministic expected counts
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: thread safety in free-threaded Python](https://docs.python.org/3.14/howto/free-threading-python.html#thread-safety)
- [Official Python 3.14 documentation: `threading.Lock`](https://docs.python.org/3.14/library/threading.html#lock-objects)
- [Official Python 3.14 documentation: `queue`](https://docs.python.org/3.14/library/queue.html)
- [Official Python 3.14 documentation: `collections.Counter`](https://docs.python.org/3.14/library/collections.html#collections.Counter)

## 🧭 Takeaways

- Free-threaded readiness starts with shared-state review.
- A lock should protect a business rule, not just a single low-level operation.
- Local worker results are often simpler than shared mutation.
- Iterator sharing and global mutation deserve special caution.
