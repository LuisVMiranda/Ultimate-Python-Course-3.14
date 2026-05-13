# 01 - Concurrency Mental Models and Safety

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain concurrency and parallelism in everyday language.
- Identify I/O-bound and CPU-bound work.
- Choose a reasonable Python concurrency tool for a small job.
- Explain why timeouts, limits, and shared-state rules matter.
- Recognize race conditions before they become production bugs.

## 🧠 Layman Explanation

Imagine cooking dinner. If you boil pasta, wait, chop vegetables, wait, and then heat sauce, you are working sequentially. If the pasta boils while you chop vegetables, you are working concurrently because you make progress on more than one task during the same stretch of time.

Parallelism is stricter. It means multiple workers are truly doing work at the same instant, like two cooks chopping different ingredients at the same time.

> Mental model: concurrency is about managing waiting; parallelism is about doing work at the same time.

Python gives you several ways to organize this work. The professional skill is not "use the fanciest tool." The skill is matching the tool to the problem and keeping failure paths controlled.

## 🌍 Why This Matters

Real programs often wait:

- A website status checker waits for servers to respond.
- A backup tool waits for disk reads and writes.
- A web app waits for databases, APIs, and queues.
- A data tool waits for many files to load.

Concurrency can make these programs faster and more responsive, but it can also create new failure modes: race conditions, deadlocks, hidden retries, noisy logs, blocked event loops, and accidental traffic spikes against systems you do not own.

## 📚 Core Vocabulary

| Idea | Plain Meaning | Professional Use |
|---|---|---|
| Sequential work | One thing after another | Simplest default for small programs |
| Concurrency | Tasks overlap in time | Useful when work spends time waiting |
| Parallelism | Work runs at the same instant | Useful for CPU-heavy calculations |
| I/O-bound work | Mostly waiting on outside systems | Files, network, databases, APIs |
| CPU-bound work | Mostly using the processor | Compression, parsing, image work, numerical loops |
| Shared state | Data more than one worker can touch | Needs locking, queues, immutability, or redesign |
| Race condition | Result depends on unlucky timing | Causes intermittent bugs |
| Deadlock | Workers wait forever on each other | Often caused by bad lock or future usage |
| Timeout | A maximum wait time | Keeps a program from hanging forever |
| Backpressure | A way to slow producers down | Prevents memory or traffic explosions |

## 🧭 Choosing a Tool

| Tool | Best Fit | Watch Out For |
|---|---|---|
| Plain loop | Small or simple work | Slow if every step waits on I/O |
| `asyncio` | Many cooperative I/O tasks | Blocking calls freeze the event loop |
| Threads | Blocking I/O with existing synchronous libraries | Shared memory needs careful rules |
| Processes | CPU-heavy work with separate memory | Data must be picklable and startup costs matter |
| `InterpreterPoolExecutor` | CPU-heavy work with isolated interpreters in Python 3.14 | Isolation and serialization require discipline |
| Free-threaded Python build | Threaded CPU work in a special CPython build | Third-party extension readiness varies |

Do not start with maximum concurrency. Start with clear sequential behavior, then add bounded concurrency where waiting time is the proven bottleneck.

## 💻 Sequential Baseline Example

Before making code concurrent, write the simple version. This example simulates checks without touching the network:

```python
from dataclasses import dataclass
import time


@dataclass(frozen=True, slots=True)
class Probe:
    name: str
    delay_seconds: float


@dataclass(frozen=True, slots=True)
class ProbeResult:
    name: str
    elapsed_seconds: float


def run_probe(probe: Probe) -> ProbeResult:
    started_at = time.perf_counter()
    time.sleep(probe.delay_seconds)
    elapsed = time.perf_counter() - started_at
    return ProbeResult(name=probe.name, elapsed_seconds=elapsed)


def run_sequentially(probes: list[Probe]) -> list[ProbeResult]:
    results: list[ProbeResult] = []
    for probe in probes:
        results.append(run_probe(probe))
    return results
```

The code is intentionally boring. That is useful. A boring baseline gives you something to test before adding threads, tasks, or processes.

## 💻 Bounded Thread Pool Example

When the work is mostly waiting, a small thread pool can overlap those waits:

```python
from concurrent.futures import ThreadPoolExecutor, as_completed


def run_with_threads(
    probes: list[Probe],
    max_workers: int,
) -> list[ProbeResult]:
    if max_workers < 1:
        raise ValueError("max_workers must be at least 1")

    results: list[ProbeResult] = []
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_probe = {
            executor.submit(run_probe, probe): probe
            for probe in probes
        }

        for future in as_completed(future_to_probe):
            results.append(future.result())

    return sorted(results, key=lambda result: result.name)
```

The important part is not just `ThreadPoolExecutor`. The important parts are:

- `max_workers` is bounded.
- Work is submitted as independent items.
- Results are collected after completion.
- The executor is closed with a `with` block.
- Sorting makes output deterministic for users and tests.

## 🔐 Safety Rules for Concurrent Programs

Concurrency needs explicit limits because a computer will do exactly what you ask, even if the request is rude or dangerous.

| Risk | Safer Habit |
|---|---|
| Checking thousands of URLs at once | Use a worker limit and document polite use |
| Waiting forever | Add timeouts |
| Retrying instantly | Use bounded retries with backoff |
| Sharing a mutable list or dict casually | Prefer queues, locks, or returned values |
| Logging full URLs with tokens | Redact credentials and query secrets |
| Testing against live services only | Use fakes and mocks |

## ⚠️ Common Mistakes

- Adding concurrency before the sequential behavior is correct.
- Treating "faster" as the only design goal.
- Using unlimited workers because a small sample worked once.
- Assuming threads make CPU-heavy Python code faster in normal CPython.
- Mutating shared data from many workers without a rule.
- Forgetting that exceptions inside workers must be collected and reported.
- Running network examples against systems you do not own or have permission to test.

## 💡 Reminder

Concurrency is a design choice. The first question is not "How do I make this parallel?" The first question is "What is the program waiting for?"

## 🧼 Clean-Code Lens

- Keep the sequential function small and testable.
- Keep worker functions independent.
- Pass data in; return results out.
- Bound worker counts.
- Name timeout values.
- Do not hide external effects in global variables.
- Keep output ordering stable even when execution order is not.

## 🧪 Practice Tasks

1. Write a sequential function that simulates checking five services with different delay values.
2. Add a `ThreadPoolExecutor` version with a configurable `max_workers`.
3. Sort the results by service name before printing.
4. Add validation that rejects `max_workers` below `1` or above `20`.
5. Write a short note explaining whether the simulated work is I/O-bound or CPU-bound.

## ✅ Knowledge Check

1. What is the difference between concurrency and parallelism?
2. Why should a concurrent program start from a sequential baseline?
3. Why is a worker limit important for a website status checker?
4. What kind of work is usually a good fit for threads?
5. What is shared state, and why can it be risky?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: dataclass, service name, delay, plain for loop
END

TASK 2
BEGIN
  CONSIDER: ThreadPoolExecutor, max_workers, submit, as_completed
END

TASK 3
BEGIN
  CONSIDER: stable output, sorted by name, deterministic tests
END

TASK 4
BEGIN
  CONSIDER: lower bound, upper bound, ValueError, clear message
END

TASK 5
BEGIN
  CONSIDER: waiting time, simulated I/O, not CPU calculation
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: overlapping work, simultaneous work, baseline correctness, resource limits, I/O waiting, mutable shared data
END
```

## 🔗 Resources

- [Python 3.14 `concurrent.futures` documentation](https://docs.python.org/3.14/library/concurrent.futures.html)
- [Python 3.14 `asyncio` documentation](https://docs.python.org/3.14/library/asyncio.html)
- [Python 3.14 `threading` documentation](https://docs.python.org/3.14/library/threading.html)
- [Python 3.14 `multiprocessing` documentation](https://docs.python.org/3.14/library/multiprocessing.html)
- [Python support for free threading](https://docs.python.org/3/howto/free-threading-python.html)

## 🧭 Takeaways

- Concurrency overlaps work; parallelism runs work at the same instant.
- I/O-bound and CPU-bound work often need different tools.
- A sequential baseline makes concurrent behavior easier to test.
- Worker limits and timeouts are reliability features, not decoration.
- Shared mutable state is where many concurrency bugs begin.

