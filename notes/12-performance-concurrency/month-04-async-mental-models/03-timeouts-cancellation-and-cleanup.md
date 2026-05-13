# 03 - Timeouts, Cancellation, and Cleanup

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why every async boundary needs a timeout policy.
- Use `asyncio.timeout()` around a waiting operation.
- Describe cancellation as a normal control signal.
- Use `finally` for cleanup when async work is cancelled.

## 🧠 Layman Explanation

Async code lets many tasks wait at the same time. That also means one stuck wait can quietly stay around unless you set a limit. A timeout is the rule that says, "If this takes too long, stop waiting and move on with a clear result."

Cancellation is how the event loop asks a task to stop. It is not always a bug. It can happen because the user closed the app, a timeout expired, a sibling task failed, or a shutdown started.

> Mental model: timeouts keep waiting work bounded; cancellation is the stop signal; cleanup is how the task leaves the room tidy.

## 🌍 Why This Matters

Production async systems must assume that services hang, files stall, queues stop moving, and clients disconnect. Without timeout and cleanup habits, a program can leak resources, report stale status, or wait forever.

This lesson avoids live networking and uses fake probes. The safety habits are the same ones needed before using real clients.

## 📚 Concept Walkthrough

| Tool | Purpose | Professional Habit |
|---|---|---|
| `asyncio.timeout()` | Limit a block of awaited work | Put a maximum wait around I/O |
| `TimeoutError` | Report that the wait exceeded its budget | Convert to a clear domain result |
| `asyncio.CancelledError` | Signal that a task was cancelled | Clean up and normally re-raise |
| `finally` | Run cleanup whether work succeeds or stops | Release resources and record state |
| Timeout budget | Chosen maximum wait | Make limits explicit and testable |

## 💻 Code Example

```python
from __future__ import annotations

import asyncio
from dataclasses import dataclass


@dataclass(frozen=True)
class ProbeResult:
    name: str
    status: str
    cleanup_recorded: bool


class ProbeRecorder:
    def __init__(self) -> None:
        self.cleaned_names: list[str] = []

    def mark_cleaned(self, name: str) -> None:
        self.cleaned_names.append(name)


async def slow_probe(name: str, delay_seconds: float, recorder: ProbeRecorder) -> str:
    try:
        await asyncio.sleep(delay_seconds)
        return "ok"
    finally:
        recorder.mark_cleaned(name)


async def probe_with_timeout(name: str, delay_seconds: float, timeout_seconds: float) -> ProbeResult:
    recorder = ProbeRecorder()
    try:
        async with asyncio.timeout(timeout_seconds):
            status = await slow_probe(name, delay_seconds, recorder)
    except TimeoutError:
        status = "timeout"
    return ProbeResult(
        name=name,
        status=status,
        cleanup_recorded=name in recorder.cleaned_names,
    )


async def main() -> None:
    fast = await probe_with_timeout("billing", delay_seconds=0.05, timeout_seconds=0.2)
    slow = await probe_with_timeout("search", delay_seconds=0.3, timeout_seconds=0.1)

    for result in [fast, slow]:
        print(f"{result.name}: {result.status}, cleanup={result.cleanup_recorded}")


if __name__ == "__main__":
    asyncio.run(main())
```

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| No timeout | A task can wait forever | Set an explicit budget |
| Catching every exception broadly | Cancellation can be hidden | Handle expected failures narrowly |
| Swallowing `CancelledError` | Structured concurrency may misbehave | Clean up, then usually re-raise |
| Timeout without a user-facing result | Operators cannot tell what happened | Convert timeout to clear status |

## 💡 Reminder

A timeout is not just a performance setting. It is a reliability contract.

## 🧼 Clean-Code Lens

- Put timeout numbers in named parameters or configuration.
- Return a domain result like `"timeout"` instead of leaking low-level details everywhere.
- Use `finally` for cleanup that must happen after success, failure, or cancellation.
- Avoid broad `except BaseException` blocks in beginner async code.
- Test the timeout path with fake waits.

## 🧪 Practice Tasks

1. Add a `timeout_seconds` field to a dataclass request object.
2. Add a result status for `"invalid-budget"` when the timeout is zero or negative.
3. Write a short explanation of why cleanup still runs for the timed-out probe.
4. Add a third probe that finishes exactly under the timeout budget.

## ✅ Knowledge Check

1. Why should async I/O boundaries have timeout policies?
2. What does `asyncio.timeout()` turn an overdue wait into?
3. Why is `finally` useful around awaited work?
4. Why should cancellation usually not be swallowed?
5. What makes fake waits useful for testing timeout behavior?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: request dataclass, positive timeout validation, finally behavior, boundary timing case
  WATCH: keep timeout result explicit and deterministic
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: bounded wait, TimeoutError, cleanup, structured cancellation, deterministic fake delay
END
```

## 🔗 Resources

- [Python 3.14 Standard Library: `asyncio.timeout()`](https://docs.python.org/3.14/library/asyncio-task.html#timeouts)
- [Python 3.14 Standard Library: Task Cancellation](https://docs.python.org/3.14/library/asyncio-task.html#task-cancellation)
- [Python 3.14 Standard Library: Exceptions](https://docs.python.org/3.14/library/exceptions.html)

## 🧭 Takeaways

- Timeouts prevent async waits from becoming unbounded.
- Cancellation is part of normal async control flow.
- Cleanup belongs in `finally` when resources or state must be released.
- Timeout behavior should be tested with deterministic fake work.

