# When Threads Help and When They Do Not

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain threads in everyday language.
- Distinguish waiting-heavy work from CPU-heavy work.
- Use a small thread pool for fake blocking I/O.
- Describe why threads do not automatically make every Python program faster.
- Keep threaded examples bounded, local, and easy to test.

## 🧠 Layman Explanation

Imagine one employee calling several vendors. If the employee waits silently on one phone call before dialing the next vendor, the whole task takes a long time. If several employees each make one call, the waiting overlaps. Threads are like those employees inside one Python program: each can be waiting on a different slow operation.

> Key mental model: threads help most when the program spends time waiting, not when the program is already busy calculating.

Python threads share the same process memory. That sharing is convenient, but it is also the source of many bugs. If two threads change the same list, dictionary, counter, file, or report at the same time, the result can be wrong unless you coordinate the access.

## 🌍 Why This Matters

Threads appear in real work when Python code waits for files, local services, device responses, slow APIs, database calls, or many small I/O tasks. A backend tool might check many internal service statuses. A desktop app might keep the interface responsive while loading files. An automation script might read many local reports.

Threads are not the first answer for CPU-heavy work such as image processing, encryption, model training, or large numerical loops. Those topics usually need vectorized libraries, processes, interpreters, or native code. The professional habit is to ask what the program is waiting for before adding concurrency.

## 📚 Concept Walkthrough

| Idea | Plain meaning | Practical use |
|---|---|---|
| Thread | A separate path of execution inside one process | Overlap several waiting tasks |
| I/O-bound work | Work mostly waiting for outside input or output | File reads, network waits, device waits |
| CPU-bound work | Work mostly using the processor | Large calculations and transformations |
| Shared memory | Threads can see the same objects | Convenient for reading config, risky for mutation |
| Coordination | Rules that stop threads from stepping on each other | Locks, queues, events, and joining |

## 💻 Code Example

The example below uses fake blocking I/O. It does not contact the internet. Each fake request sleeps for a short time to model waiting.

```python
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from time import perf_counter, sleep


def fetch_status(service_name: str, delay_seconds: float) -> str:
    """Pretend to wait for a slow service status check."""
    sleep(delay_seconds)
    return f"{service_name}: ok after {delay_seconds:.2f}s"


def check_services_sequentially(services: dict[str, float]) -> list[str]:
    results: list[str] = []
    for name, delay in services.items():
        results.append(fetch_status(name, delay))
    return results


def check_services_with_threads(services: dict[str, float]) -> list[str]:
    with ThreadPoolExecutor(max_workers=3, thread_name_prefix="status") as pool:
        return list(pool.map(lambda item: fetch_status(*item), services.items()))


def main() -> None:
    services = {
        "billing": 0.10,
        "inventory": 0.12,
        "support": 0.08,
    }

    start = perf_counter()
    sequential = check_services_sequentially(services)
    sequential_seconds = perf_counter() - start

    start = perf_counter()
    threaded = check_services_with_threads(services)
    threaded_seconds = perf_counter() - start

    print("Sequential results:")
    print("\n".join(sequential))
    print(f"Sequential time: {sequential_seconds:.3f}s")

    print("\nThreaded results:")
    print("\n".join(threaded))
    print(f"Threaded time: {threaded_seconds:.3f}s")


if __name__ == "__main__":
    main()
```

The exact timings will vary by machine. The important point is the shape: while one worker waits, another worker can also be waiting. That overlap is useful for I/O-style work.

## ⚠️ Common Mistakes

- Using threads for CPU-heavy work and expecting large speedups.
- Sharing a list or dictionary between threads without thinking about who may modify it.
- Starting background threads and letting the main program exit before the work is joined.
- Measuring one tiny example and claiming threads are always faster.
- Replacing clear sequential code with threaded code before proving the wait problem exists.

## 💡 Reminder

Start with the bottleneck. Threads are a tool for overlapping waits, not a decoration for code that already runs clearly.

## 🧼 Clean-Code Lens

- Keep the worker function small and easy to test.
- Pass each worker the data it needs instead of reading hidden globals.
- Give thread pools a bounded `max_workers` value.
- Treat timing output as evidence from one run, not universal proof.
- Keep fake I/O in lessons local and deterministic before using real clients in professional projects.

## 🧪 Practice Tasks

1. Add a fourth fake service with a different delay and compare the output.
2. Change `max_workers` from `3` to `1` and explain why it behaves like sequential work.
3. Replace the service names with fictional file names and pretend each delay is a local file read.
4. Write two sentences explaining why this example does not prove threads help CPU-heavy calculations.

## ✅ Knowledge Check

1. In plain English, what is a thread?
2. Why do threads often help waiting-heavy work more than CPU-heavy work?
3. What does `max_workers` limit in the example?
4. Why should you avoid making a universal performance claim from one timing run?
5. What shared-state risk appears when several threads mutate the same object?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: execution path, same process, shared memory
END

CHECK 2
BEGIN
  CONSIDER: waiting overlap, processor-bound work, measurement
END

CHECK 3
BEGIN
  CONSIDER: worker count, bounded concurrency, resource pressure
END

CHECK 4
BEGIN
  CONSIDER: machine differences, workload shape, repeatability
END

CHECK 5
BEGIN
  CONSIDER: mutation, interleaving, coordination
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `threading`](https://docs.python.org/3.14/library/threading.html)
- [Official Python 3.14 documentation: `concurrent.futures`](https://docs.python.org/3.14/library/concurrent.futures.html)
- [Official Python 3.14 documentation: `time`](https://docs.python.org/3.14/library/time.html)

## 🧭 Takeaways

- Threads are useful when tasks spend time waiting.
- Threads share memory, so mutation needs care.
- Threaded code should be measured, bounded, and easier to explain than to impress.

