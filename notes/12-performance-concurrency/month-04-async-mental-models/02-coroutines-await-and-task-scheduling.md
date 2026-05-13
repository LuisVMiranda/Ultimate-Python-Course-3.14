# 02 - Coroutines, Await, and Task Scheduling

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Define a coroutine with `async def`.
- Explain why `await` is a cooperative pause point.
- Schedule multiple coroutines as tasks.
- Keep task results tied to meaningful names.

## 🧠 Layman Explanation

A coroutine is like a work order that can say, "I am waiting; let someone else use the counter." The `await` keyword is the moment where the coroutine gives control back to the event loop. A task is a scheduled work order that the event loop knows it should keep moving.

Calling an async function creates a coroutine object. It does not run the body immediately. The work starts when you await it or schedule it as a task.

> Mental model: `async def` creates pauseable work, `await` gives the event loop a switch point, and a task tells the event loop to manage that work.

## 🌍 Why This Matters

Professional async code often checks many independent things: service status, queue depth, file-transfer progress, or remote job states. The hard part is not only making them run together. The hard part is keeping each result connected to its request so failures are explainable.

This lesson uses fictional services and fake delays. The goal is scheduling literacy before real network libraries enter the picture.

## 📚 Concept Walkthrough

| Concept | What It Means | Common Use |
|---|---|---|
| `async def` | Defines a coroutine function | `check_status()` |
| Coroutine object | The not-yet-run async work | Created by calling `check_status(...)` |
| `await` | Pause until an awaitable is ready | Wait for a delay, response, queue item, or task |
| Task | A coroutine scheduled on the event loop | Multiple checks in progress |
| Task name | A debugging label for a task | Connect task to service name |

## 💻 Code Example

```python
from __future__ import annotations

import asyncio
from dataclasses import dataclass


@dataclass(frozen=True)
class ServiceCheck:
    name: str
    delay_seconds: float
    expected_status: str


@dataclass(frozen=True)
class CheckResult:
    name: str
    status: str
    healthy: bool


async def fetch_status(check: ServiceCheck) -> CheckResult:
    await asyncio.sleep(check.delay_seconds)
    status = check.expected_status.strip().lower()
    return CheckResult(name=check.name, status=status, healthy=status == "ok")


async def run_checks(checks: list[ServiceCheck]) -> list[CheckResult]:
    tasks: list[asyncio.Task[CheckResult]] = []
    for check in checks:
        task = asyncio.create_task(fetch_status(check), name=f"check:{check.name}")
        tasks.append(task)

    results: list[CheckResult] = []
    for task in tasks:
        result = await task
        results.append(result)
    return results


def format_summary(results: list[CheckResult]) -> str:
    lines = ["Async service summary"]
    for result in sorted(results, key=lambda item: item.name):
        marker = "PASS" if result.healthy else "REVIEW"
        lines.append(f"- {result.name}: {marker} ({result.status})")
    return "\n".join(lines)


async def main() -> None:
    checks = [
        ServiceCheck("billing", 0.1, "ok"),
        ServiceCheck("search", 0.2, "slow"),
        ServiceCheck("support", 0.1, "ok"),
    ]
    results = await run_checks(checks)
    print(format_summary(results))


if __name__ == "__main__":
    asyncio.run(main())
```

## ⚠️ Common Mistakes

| Mistake | Symptom | Better Habit |
|---|---|---|
| Forgetting `await` | Work never runs or warning appears | Await coroutines or schedule tasks deliberately |
| Creating anonymous task lists | Hard to debug failures | Keep request metadata beside each task |
| Mutating shared state from many tasks | Order-dependent bugs | Return values and aggregate after awaits |
| Assuming completion order equals input order | Reports become confusing | Sort or preserve explicit labels |

## 💡 Reminder

Tasks are useful when the event loop should keep several coroutines in progress before you await their results.

## 🧼 Clean-Code Lens

- Use dataclasses to make async inputs and outputs explicit.
- Return values instead of appending to shared global lists.
- Keep formatting separate from async work.
- Add task names when they help debugging.
- Keep fake transports and fake delays deterministic in examples.

## 🧪 Practice Tasks

1. Add a `region` field to `ServiceCheck` and include it in the summary.
2. Change `run_checks()` to preserve the original input order in the final report.
3. Add a fourth service that returns `"down"` and confirm it is marked for review.
4. Explain why `fetch_status(check)` alone does not immediately run the check body.

## ✅ Knowledge Check

1. What does calling an `async def` function return?
2. What does `await` allow the event loop to do?
3. Why can task names help during debugging?
4. Why is returning `CheckResult` cleaner than mutating a global list?
5. What information should stay attached to a task result in real monitoring code?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: region metadata, stable ordering, unhealthy status, coroutine object explanation
  WATCH: avoid shared mutable result collection inside worker coroutine
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: coroutine object, cooperative pause, task label, explicit return value, request metadata
END
```

## 🔗 Resources

- [Python 3.14 Standard Library: Coroutines](https://docs.python.org/3.14/library/asyncio-task.html#coroutines)
- [Python 3.14 Standard Library: Creating Tasks](https://docs.python.org/3.14/library/asyncio-task.html#creating-tasks)
- [Python 3.14 Standard Library: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- `async def` defines work that can pause; it does not run just because it was called.
- `await` is where cooperative scheduling becomes possible.
- Tasks let the event loop manage multiple coroutine jobs.
- Meaningful result objects make async reports easier to trust.

