# Race Conditions, Locks, and Critical Sections

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a race condition in plain English.
- Identify a critical section in threaded code.
- Use `threading.Lock` as a context manager.
- Keep locked sections short and readable.
- Avoid teaching unsafe shared mutation as a normal pattern.

## 🧠 Layman Explanation

A race condition happens when the final result depends on unlucky timing. Imagine two people editing the same checklist. One reads "9 completed tasks," another reads the same number, both add one, and both write back "10." Two tasks were completed, but the checklist only moved by one.

> Key mental model: if two workers can read and change the same value at the same time, the program needs a rule for who goes first.

That rule is often a lock. A lock creates a small "one at a time" area around the shared update. This area is called a critical section.

## 🌍 Why This Matters

Race conditions are expensive because they often disappear when you add print statements or run the program slowly. They show up under pressure: more files, more users, more retries, more workers, or a slightly different machine.

Professional threaded code does not rely on luck. It reduces sharing, uses immutable inputs when possible, and protects the few shared updates that remain.

## 📚 Concept Walkthrough

| Idea | Plain meaning | Practical use |
|---|---|---|
| Race condition | Timing changes the answer | Lost updates, duplicate writes, corrupt reports |
| Critical section | Code that must run one worker at a time | Updating a shared counter or manifest |
| Lock | A one-at-a-time gate | Protects critical sections |
| Lock context manager | `with lock:` style ownership | Releases the lock even when errors occur |
| Too much locking | Holding a lock around unrelated work | Slower code and deadlock risk |

## 💻 Code Example

This example counts fictional processed files. The expensive work happens outside the lock. Only the shared counter update is protected.

```python
from __future__ import annotations

from dataclasses import dataclass, field
from threading import Lock, Thread
from time import sleep


@dataclass
class ProgressCounter:
    processed: int = 0
    failed: int = 0
    _lock: Lock = field(default_factory=Lock)

    def record_processed(self) -> None:
        with self._lock:
            self.processed += 1

    def record_failed(self) -> None:
        with self._lock:
            self.failed += 1


def process_file(file_name: str, counter: ProgressCounter) -> None:
    """Pretend to process one local file."""
    sleep(0.01)
    if file_name.endswith(".csv"):
        counter.record_processed()
    else:
        counter.record_failed()


def run_workers(file_names: list[str]) -> ProgressCounter:
    counter = ProgressCounter()
    threads = [Thread(target=process_file, args=(name, counter)) for name in file_names]

    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    return counter


def main() -> None:
    files = ["orders.csv", "customers.csv", "notes.txt", "refunds.csv"]
    counter = run_workers(files)
    print(f"processed={counter.processed}")
    print(f"failed={counter.failed}")


if __name__ == "__main__":
    main()
```

The lock is inside the counter methods. That means callers do not need to remember the locking rule every time they record progress.

## ⚠️ Common Mistakes

- Assuming a tiny update is automatically safe because it is one line of Python.
- Holding a lock while sleeping, downloading, parsing, or doing slow work.
- Using one giant lock around the whole program.
- Creating several locks without a clear ownership rule.
- Catching errors inside a lock and hiding partial updates.

## 💡 Reminder

Protect the shared update, not the whole world around it.

## 🧼 Clean-Code Lens

- Put the lock near the data it protects.
- Keep critical sections short.
- Use `with lock:` instead of manual acquire and release calls.
- Prefer worker return values over shared mutation when practical.
- Document which shared object a lock protects.

## 🧪 Practice Tasks

1. Add an `skipped` counter for files ending with `.tmp`.
2. Move the sleep inside the lock and explain why that is a poor habit.
3. Rename `ProgressCounter` to match a different domain, such as `DownloadSummary`.
4. Write a short comment above `_lock` explaining what it protects.

## ✅ Knowledge Check

1. What is a race condition?
2. What is a critical section?
3. Why does the example sleep outside the lock?
4. Why is `with self._lock:` safer than a manual acquire and release pair?
5. What shared data does the lock protect in the example?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: timing, shared mutation, wrong final state
END

CHECK 2
BEGIN
  CONSIDER: one-at-a-time update, protected state
END

CHECK 3
BEGIN
  CONSIDER: slow work, lock duration, worker blocking
END

CHECK 4
BEGIN
  CONSIDER: automatic release, error path, readability
END

CHECK 5
BEGIN
  CONSIDER: processed count, failed count, counter ownership
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: lock objects](https://docs.python.org/3.14/library/threading.html#lock-objects)
- [Official Python 3.14 documentation: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: `threading.Thread`](https://docs.python.org/3.14/library/threading.html#thread-objects)

## 🧭 Takeaways

- A race condition is a correctness bug, not a performance detail.
- Locks should protect short, specific critical sections.
- The best threaded designs reduce sharing before adding locks.

