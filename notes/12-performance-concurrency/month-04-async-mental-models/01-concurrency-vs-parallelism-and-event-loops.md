# 01 - Concurrency vs Parallelism and Event Loops

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain concurrency and parallelism in everyday language.
- Describe what an event loop does for waiting I/O work.
- Use `asyncio.run()` to run a top-level coroutine.
- Avoid claiming async code is faster before measuring the workload.

## 🧠 Layman Explanation

Imagine one receptionist handling several customers. If one customer needs to wait for a document, the receptionist can help another customer instead of staring at the printer. That is concurrency: one worker makes progress on multiple waiting tasks by switching at useful moments.

Parallelism is different. Parallelism is several receptionists working at the same time. Async Python usually gives you the first pattern, not the second.

> Mental model: async helps one Python thread stay busy while work is waiting; it does not automatically turn one CPU into many CPUs.

## 🌍 Why This Matters

Async code appears in backend services, API clients, bots, monitoring tools, web sockets, data collectors, and orchestration systems. It is useful when the program waits on I/O: network responses, timers, queues, subprocess pipes, or streams.

It is a poor first tool for CPU-heavy loops. If the code is busy calculating and never reaches an `await`, the event loop cannot switch to another task. That is why performance work still starts with measurement, not style preferences.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Professional Use |
|---|---|---|
| Concurrency | Handle multiple in-progress jobs | Many URL checks waiting on responses |
| Parallelism | Execute multiple jobs at the same instant | CPU work split across processes or interpreters |
| Coroutine | A function that can pause at `await` | A status check that waits without blocking every other check |
| Event loop | The coordinator that resumes ready coroutines | Keeps I/O tasks moving in one thread |
| I/O-bound work | Work mostly waiting outside Python | Network, disk, timers, queues |

## 💻 Code Example

This example simulates three service checks. It uses `asyncio.sleep()` as a safe stand-in for waiting on I/O. No live network requests are made.

```python
from __future__ import annotations

import asyncio
from time import perf_counter


async def check_service(name: str, delay: float) -> str:
    await asyncio.sleep(delay)
    return f"{name}: ready after {delay:.1f}s"


async def run_sequentially() -> list[str]:
    results: list[str] = []
    for name, delay in [("billing", 0.1), ("search", 0.2), ("support", 0.1)]:
        results.append(await check_service(name, delay))
    return results


async def run_concurrently() -> list[str]:
    return await asyncio.gather(
        check_service("billing", 0.1),
        check_service("search", 0.2),
        check_service("support", 0.1),
    )


async def main() -> None:
    started = perf_counter()
    sequential = await run_sequentially()
    sequential_seconds = perf_counter() - started

    started = perf_counter()
    concurrent = await run_concurrently()
    concurrent_seconds = perf_counter() - started

    print("Sequential:")
    print("\n".join(sequential))
    print(f"Seconds: {sequential_seconds:.2f}")

    print("\nConcurrent:")
    print("\n".join(concurrent))
    print(f"Seconds: {concurrent_seconds:.2f}")


if __name__ == "__main__":
    asyncio.run(main())
```

The concurrent version should finish closer to the slowest single wait than to the sum of all waits. That happens because the tasks spend most of their time waiting.

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Saying async means parallel | Creates wrong performance expectations | Say async is cooperative concurrency |
| Using async for CPU-heavy loops | Event loop cannot switch while CPU code runs | Profile and choose multiprocessing or interpreters later |
| Calling a coroutine without awaiting it | The work is not actually run | Use `await`, `asyncio.run()`, or a managed task |
| Measuring only tiny demos | Results can be misleading | Use realistic workload sizes and repeatable tests |

## 💡 Reminder

Async code is valuable when your program waits often and can do other useful waiting work in the meantime.

## 🧼 Clean-Code Lens

- Keep the top-level async entry point small.
- Name coroutines after the work they perform.
- Put blocking CPU work outside the event loop path until you have a deliberate design.
- Use fake waits in lessons and tests instead of probing real services.
- Treat timing output as evidence for this run, not a universal truth.

## 🧪 Practice Tasks

1. Add a fourth simulated service with a `0.3` second delay.
2. Change the example to print the difference between sequential and concurrent timing.
3. Explain why a CPU-heavy loop with no `await` would not behave like this example.
4. Write one sentence describing when async is the wrong first choice.

## ✅ Knowledge Check

1. What is the everyday difference between concurrency and parallelism?
2. What does the event loop coordinate?
3. Why does `asyncio.sleep()` help demonstrate I/O-style waiting?
4. Why should timing output from this lesson not be treated as a universal benchmark?
5. What usually happens if a coroutine is created but never awaited or scheduled?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: extra simulated service, elapsed time comparison, no-await CPU loop, wrong-tool explanation
  WATCH: do not claim async creates CPU parallelism
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: overlapping waits, simultaneous execution, event-loop coordinator, fake I/O wait, local measurement, unscheduled coroutine
END
```

## 🔗 Resources

- [Python 3.14 Standard Library: `asyncio`](https://docs.python.org/3.14/library/asyncio.html)
- [Python 3.14 Standard Library: Coroutines and Tasks](https://docs.python.org/3.14/library/asyncio-task.html)
- [Python 3.14 Standard Library: `time.perf_counter()`](https://docs.python.org/3.14/library/time.html#time.perf_counter)

## 🧭 Takeaways

- Concurrency overlaps waiting work; parallelism executes work at the same instant.
- The event loop resumes coroutines when awaited operations are ready.
- Async is strongest for I/O-bound workflows.
- Performance claims need measurement and workload context.

