# 02 - Asyncio Coroutines, Tasks, and Timeouts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what an `async def` coroutine is.
- Run multiple cooperative tasks with `asyncio`.
- Use timeouts to prevent endless waiting.
- Avoid blocking the event loop with synchronous work.
- Apply cancellation and debugging habits safely.

## 🧠 Layman Explanation

`asyncio` is like a single organized worker with a checklist. The worker starts one task, reaches a waiting point, puts that task aside, and works on another task while the first one waits.

The worker is not doing two Python instructions at the same instant. Instead, tasks cooperate by saying, "I am waiting now; someone else can use the time."

> Mental model: `await` is a polite pause that gives the event loop a chance to run other tasks.

## 🌍 Why This Matters

Async programming is common in web servers, chat systems, API clients, background workers, database libraries, and real-time tools. Even when a beginner does not write a full async web app yet, understanding `asyncio` prevents common mistakes later:

- Calling a coroutine without awaiting it.
- Blocking the event loop with `time.sleep()` or synchronous file/network calls.
- Forgetting timeouts.
- Swallowing cancellation.
- Creating tasks and never collecting their results.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Coroutine function | A function written with `async def` | Defines async work |
| Coroutine object | What you get when calling a coroutine function | Must be awaited or scheduled |
| Event loop | The scheduler for async tasks | Runs tasks when they can make progress |
| `await` | Pause until an awaitable completes | Lets other tasks run |
| Task | A scheduled coroutine | Lets work run concurrently |
| Timeout | Maximum allowed wait | Prevents hanging |
| Cancellation | Asking a task to stop | Used by timeouts and shutdowns |

## 💻 First Coroutine

```python
import asyncio


async def say_after(delay_seconds: float, message: str) -> str:
    await asyncio.sleep(delay_seconds)
    return message


async def main() -> None:
    first = await say_after(0.2, "Inventory checked")
    second = await say_after(0.2, "Report prepared")
    print(first)
    print(second)


if __name__ == "__main__":
    asyncio.run(main())
```

This program still waits for the first task before starting the second. It uses async syntax, but it is not yet running the two waits concurrently.

## 💻 Running Tasks Together

Use `asyncio.TaskGroup` when tasks belong to the same operation:

```python
from dataclasses import dataclass
import asyncio


@dataclass(frozen=True, slots=True)
class ServiceProbe:
    name: str
    delay_seconds: float
    timeout_seconds: float


@dataclass(frozen=True, slots=True)
class ServiceResult:
    name: str
    ok: bool
    detail: str


async def probe_service(probe: ServiceProbe) -> ServiceResult:
    try:
        async with asyncio.timeout(probe.timeout_seconds):
            await asyncio.sleep(probe.delay_seconds)
    except TimeoutError:
        return ServiceResult(probe.name, False, "timed out")

    return ServiceResult(probe.name, True, "responded")


async def run_probes(probes: list[ServiceProbe]) -> list[ServiceResult]:
    tasks: list[asyncio.Task[ServiceResult]] = []

    async with asyncio.TaskGroup() as group:
        for probe in probes:
            task = group.create_task(
                probe_service(probe),
                name=f"probe:{probe.name}",
            )
            tasks.append(task)

    return sorted((task.result() for task in tasks), key=lambda result: result.name)
```

The worker function catches timeout and returns a normal result. That makes the batch easier to report because one slow service does not erase every other result.

## 🧯 Blocking the Event Loop

This is a common bug:

```python
import asyncio
import time


async def bad_wait() -> None:
    time.sleep(2)
    print("This blocked every other task.")


async def good_wait() -> None:
    await asyncio.sleep(2)
    print("Other tasks could run while this waited.")
```

`time.sleep()` blocks the whole thread. In an async program, that means the event loop cannot run other tasks. Use async libraries for async work. If you must call a blocking function, isolate it deliberately.

## 💻 Moving Blocking I/O to a Thread

`asyncio.to_thread()` is useful when an async function must call a blocking function without freezing the event loop:

```python
import asyncio
from pathlib import Path


def read_text_file(path: Path) -> str:
    return path.read_text(encoding="utf-8")


async def read_many(paths: list[Path]) -> list[str]:
    tasks = [asyncio.to_thread(read_text_file, path) for path in paths]
    return await asyncio.gather(*tasks)
```

This does not make CPU-heavy Python code magically faster in normal CPython. It keeps the event loop responsive while blocking I/O happens elsewhere.

## 🕵️ Debugging Async Tasks

When async code feels confusing, name tasks and inspect them:

```python
import asyncio


async def show_current_task() -> None:
    task = asyncio.current_task()
    if task is None:
        print("No current task")
        return
    print(f"Running inside task: {task.get_name()}")
```

Python 3.14 also includes async call graph introspection tools for deeper debugging. You do not need them for every beginner program, but knowing they exist helps when later projects involve nested async calls.

## ⚠️ Common Mistakes

- Calling an `async def` function and forgetting to `await` it.
- Using `time.sleep()` in async code.
- Creating tasks without storing or awaiting them.
- Forgetting timeouts around slow operations.
- Catching `asyncio.CancelledError` and not re-raising it after cleanup.
- Mixing `asyncio.Future` and `concurrent.futures.Future` as if they are the same type.
- Assuming async code is automatically parallel CPU execution.

## 💡 Reminder

Async code is cooperative. A task must reach an `await` point before another task can use the event loop.

## 🧼 Clean-Code Lens

- Keep coroutine functions short.
- Use names that describe the external wait: `fetch_user`, `read_message`, `probe_service`.
- Put timeout values in named variables or configuration.
- Return structured results instead of printing from deep worker code.
- Keep blocking functions visibly separate.
- Prefer `TaskGroup` for related child tasks.
- Let cancellation propagate after cleanup.

## 🧪 Practice Tasks

1. Write an async `probe_service` function that accepts a service name and delay.
2. Add `asyncio.timeout()` so one slow service returns a timeout result.
3. Run five probes concurrently with `TaskGroup`.
4. Name each task with the service name.
5. Replace one accidental `time.sleep()` call with `asyncio.sleep()`.

## ✅ Knowledge Check

1. What is the difference between a coroutine function and a coroutine object?
2. Why does `await asyncio.sleep()` allow other tasks to run?
3. What problem does `asyncio.timeout()` solve?
4. Why is `time.sleep()` usually wrong inside async code?
5. When might `asyncio.to_thread()` be useful?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: async def, service name, await sleep, structured result
END

TASK 2
BEGIN
  CONSIDER: async with asyncio.timeout, TimeoutError, failure detail
END

TASK 3
BEGIN
  CONSIDER: TaskGroup, create_task, collect task.result after group exits
END

TASK 4
BEGIN
  CONSIDER: name parameter, probe:service-name, debugging clarity
END

TASK 5
BEGIN
  CONSIDER: event loop, non-blocking wait, replace time.sleep
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: definition vs created object, cooperative pause, bounded wait, event loop blocking, blocking I/O bridge
END
```

## 🔗 Resources

- [Python 3.14 `asyncio` documentation](https://docs.python.org/3.14/library/asyncio.html)
- [Python 3.14 Coroutines and Tasks](https://docs.python.org/3.14/library/asyncio-task.html)
- [Python 3.14 Asyncio Queues](https://docs.python.org/3.14/library/asyncio-queue.html)
- [Python 3.14 Asyncio Call Graph Introspection](https://docs.python.org/3.14/library/asyncio-graph.html)
- [Python 3.14 Exceptions: `TimeoutError`](https://docs.python.org/3.14/library/exceptions.html#TimeoutError)

## 🧭 Takeaways

- `async def` creates coroutine functions; calling them creates coroutine objects.
- `await` gives control back to the event loop while work waits.
- `TaskGroup` helps organize related concurrent tasks.
- Timeouts keep async programs from waiting forever.
- Blocking work must be avoided or isolated with tools like `asyncio.to_thread()`.

