# 05 - Testing, Debugging, and Race-Condition Prevention

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain race conditions in beginner-friendly language.
- Write tests that exercise concurrent behavior without depending only on luck.
- Use locks, queues, and ownership rules to prevent shared-state bugs.
- Debug worker exceptions and timeouts.
- Review concurrent code for reliability and security risks.

## 🧠 Layman Explanation

A race condition is like two people editing the same checklist at the same time. If one person reads "9 tasks done" while the other is writing "10 tasks done," the final number may be wrong even though both people meant well.

The bug is not always visible. It may happen only when timing lines up badly.

> Mental model: a race condition is a bug where timing decides the result.

Professional engineers do not rely on "it worked on my machine" for concurrent code. They reduce shared state, protect necessary shared state, and test the behavior from several angles.

## 🌍 Why This Matters

Concurrency bugs are expensive because they are often intermittent. A status checker may pass tests once and fail later. A worker may hide an exception. A report may miss results. A timeout may leave background work running. A log may leak sensitive URLs only during error handling.

Good concurrent code needs:

- Clear ownership of data.
- Bounded waiting.
- Observable errors.
- Deterministic tests where possible.
- Stress checks where useful.
- Security review for inputs, logs, and external effects.

## 📚 Concept Walkthrough

| Risk | Symptom | Prevention |
|---|---|---|
| Race condition | Wrong result sometimes | Lock, queue, immutability, or single owner |
| Deadlock | Program waits forever | Lock ordering, timeouts, smaller critical sections |
| Lost worker exception | Main program reports success incorrectly | Collect futures or error messages |
| Flaky timing test | Passes and fails randomly | Use fakes, events, barriers, and deterministic seams |
| Unbounded wait | Test or program hangs | Timeouts on waits and futures |
| Sensitive logging | URLs or tokens printed | Redaction and minimal error messages |

## 💻 Safe Counter Example

This example is intentionally small. It shows the shape of a shared object with a lock-protected mutation.

```python
from concurrent.futures import ThreadPoolExecutor
from threading import Lock


class SafeCounter:
    def __init__(self) -> None:
        self._value = 0
        self._lock = Lock()

    def add(self, amount: int) -> None:
        if amount < 0:
            raise ValueError("amount must not be negative")

        with self._lock:
            self._value += amount

    @property
    def value(self) -> int:
        with self._lock:
            return self._value


def add_many(counter: SafeCounter, repeats: int) -> None:
    for _ in range(repeats):
        counter.add(1)


def count_with_workers(worker_count: int, repeats: int) -> int:
    counter = SafeCounter()
    with ThreadPoolExecutor(max_workers=worker_count) as executor:
        futures = [
            executor.submit(add_many, counter, repeats)
            for _ in range(worker_count)
        ]
        for future in futures:
            future.result(timeout=3)

    return counter.value
```

The lock is not there to make the code look advanced. It documents and enforces the rule: changing `_value` happens one worker at a time.

## 🧪 Unit Test Example

```python
import unittest


class SafeCounterTests(unittest.TestCase):
    def test_workers_keep_expected_total(self) -> None:
        total = count_with_workers(worker_count=8, repeats=500)

        self.assertEqual(total, 4_000)

    def test_negative_amount_is_rejected(self) -> None:
        counter = SafeCounter()

        with self.assertRaises(ValueError):
            counter.add(-1)
```

This test does not prove every possible thread schedule is safe, but it verifies the expected contract and forces worker exceptions to surface through `future.result()`.

## 🧰 Deterministic Test Seams

Do not make every test depend on real time or real networks. Create seams where you can inject fake behavior.

```python
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CheckResult:
    name: str
    ok: bool


def run_checks(
    names: list[str],
    check_one: Callable[[str], CheckResult],
) -> list[CheckResult]:
    results = [check_one(name) for name in names]
    return sorted(results, key=lambda result: result.name)


def fake_check(name: str) -> CheckResult:
    return CheckResult(name=name, ok=not name.startswith("bad"))
```

The production version can call a real URL checker. The test version can pass `fake_check` and verify formatting, sorting, filtering, and error policy without touching the network.

## 🔎 Debugging Checklist

When a concurrent program behaves strangely, record evidence instead of guessing.

| Question | Evidence to Gather |
|---|---|
| Did every worker start? | Thread names, task names, submitted count |
| Did every worker finish? | Joined threads, completed futures, queue `join()` |
| Did any worker raise? | `future.result()`, captured error result |
| Did a timeout happen? | Timeout value, elapsed time, target name |
| Is shared state protected? | Locks, queues, ownership notes |
| Is output deterministic? | Sorting or stable grouping |
| Could logs leak secrets? | Redacted URLs, no response bodies |

## ⚠️ Common Mistakes

- Testing concurrent code only by watching terminal output.
- Letting worker exceptions disappear.
- Using `sleep()` as the only synchronization strategy in tests.
- Holding a lock while doing network or file I/O.
- Printing full user-provided URLs that may contain tokens.
- Assuming one successful stress run proves no race condition exists.
- Ignoring shutdown behavior because the happy path finished.

## 💡 Reminder

Concurrent tests should make failure visible. A silent worker exception is not a passing program.

## 🧼 Clean-Code Lens

- Prefer no shared mutable state.
- If shared state is necessary, wrap it behind a small class or function.
- Use `future.result(timeout=...)` so worker failures surface.
- Inject fake check functions for tests.
- Keep real network tests separate from unit tests.
- Record elapsed time as data, not as scattered print statements.
- Redact or avoid sensitive input in logs.

## 🧪 Practice Tasks

1. Write a `SafeCounter` class with a lock-protected `add()` method.
2. Test that eight workers adding `500` each produce `4_000`.
3. Modify a concurrent checker so each worker returns `CheckResult` instead of printing.
4. Add a fake checker function for unit tests.
5. Write a review checklist for shared state, timeouts, worker limits, and log privacy.

## ✅ Knowledge Check

1. What makes race conditions hard to detect?
2. Why should tests call `future.result()`?
3. Why is dependency injection useful for a website status checker?
4. Why should locks avoid slow I/O inside the locked block?
5. What is one safe way to keep URL-like secrets out of logs?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: private value, Lock, with lock, read property
END

TASK 2
BEGIN
  CONSIDER: ThreadPoolExecutor, worker_count, repeats, expected total
END

TASK 3
BEGIN
  CONSIDER: dataclass result, no worker print, collect in coordinator
END

TASK 4
BEGIN
  CONSIDER: Callable parameter, fake_check, deterministic unit test
END

TASK 5
BEGIN
  CONSIDER: shared state, timeout, max workers, redaction, exception surfacing
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: timing-dependent bug, surface exceptions, test seam, small critical section, redact credentials or query
END
```

## 🔗 Resources

- [Python 3.14 `threading` documentation](https://docs.python.org/3.14/library/threading.html)
- [Python 3.14 `concurrent.futures` documentation](https://docs.python.org/3.14/library/concurrent.futures.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `unittest.mock` documentation](https://docs.python.org/3.14/library/unittest.mock.html)
- [Python 3.14 `asyncio` Developing with asyncio](https://docs.python.org/3.14/library/asyncio-dev.html)

## 🧭 Takeaways

- Race conditions depend on timing, which makes them hard to reproduce.
- Good worker code returns structured results and surfaces exceptions.
- Locks should protect short critical sections, not slow external operations.
- Fakes and injected functions make concurrent code easier to test.
- Security review matters because concurrent failures often create noisy logs.

