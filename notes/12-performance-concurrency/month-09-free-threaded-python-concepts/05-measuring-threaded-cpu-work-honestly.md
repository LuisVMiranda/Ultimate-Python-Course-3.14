# Measuring Threaded CPU Work Honestly

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why correctness tests and performance benchmarks are different.
- Write a small benchmark harness without claiming universal results.
- Compare sequential and threaded versions with the same inputs.
- Document measurement limits for regular and free-threaded builds.

## 🧠 Layman Explanation

A stopwatch is useful only when you measure the same race under fair conditions. If the sequential version solves a smaller problem, or the threaded version does extra setup, the comparison is not telling you what you think it is telling you.

Free-threaded Python can make CPU-heavy threaded work more interesting, but honest measurement still matters. Hardware, build type, dependency behavior, task size, memory pressure, and worker count can all change the result.

> Key mental model: correctness says "the answer is right"; benchmarking asks "what did this workload cost here?"

## 🌍 Why This Matters

Professional teams make scaling decisions from repeatable evidence. A single `print(time.time())` experiment is not enough to change architecture. Benchmarks should name the workload, input size, Python build, worker count, and limitations.

| Measurement Concern | Bad Habit | Better Habit |
|---|---|---|
| Input fairness | Different data per version. | Reuse the same immutable input. |
| Correctness | Time code before checking output. | Assert matching results first. |
| Warmup and noise | Trust one run blindly. | Repeat and report a small range. |
| Build mode | Hide runtime facts. | Include GIL/build status in notes. |
| Claims | "Threads are faster." | "This workload on this machine measured..." |

## 📚 Concept Walkthrough

For beginner code, keep benchmark harnesses modest and clear. Use `time.perf_counter()` for elapsed time. Keep CPU work deterministic. Compare output before comparing duration. Avoid writing a benchmark that takes minutes to run during a lesson.

This example uses hashing rounds to simulate CPU work on fictional record identifiers. It is not a real security benchmark and should not be used to choose cryptographic settings.

## 💻 Code Example

```python
from __future__ import annotations

import hashlib
import statistics
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass


@dataclass(frozen=True)
class Measurement:
    label: str
    seconds: float
    items: int


def digest_record(record: str, rounds: int) -> str:
    if rounds < 1:
        raise ValueError("rounds must be positive")
    digest = record.encode("utf-8")
    for _ in range(rounds):
        digest = hashlib.sha256(digest).digest()
    return digest.hex()[:16]


def run_sequential(records: list[str], rounds: int) -> list[str]:
    return [digest_record(record, rounds) for record in records]


def run_threaded(records: list[str], rounds: int, workers: int) -> list[str]:
    if workers < 1:
        raise ValueError("workers must be at least 1")
    with ThreadPoolExecutor(max_workers=workers) as executor:
        return list(executor.map(lambda record: digest_record(record, rounds), records))


def measure(label: str, function, repeats: int = 3) -> list[Measurement]:
    if repeats < 1:
        raise ValueError("repeats must be positive")
    measurements: list[Measurement] = []
    for _ in range(repeats):
        start = time.perf_counter()
        result = function()
        elapsed = time.perf_counter() - start
        measurements.append(Measurement(label, elapsed, len(result)))
    return measurements


def summarize(measurements: list[Measurement]) -> str:
    durations = [measurement.seconds for measurement in measurements]
    return (
        f"{measurements[0].label}: "
        f"best={min(durations):.4f}s "
        f"median={statistics.median(durations):.4f}s "
        f"runs={len(durations)}"
    )


def main() -> None:
    records = [f"fictional-record-{index}" for index in range(80)]
    rounds = 2_000
    sequential = run_sequential(records, rounds)
    threaded = run_threaded(records, rounds, workers=4)
    if sequential != threaded:
        raise RuntimeError("threaded result did not match sequential result")

    sequential_measurements = measure("sequential", lambda: run_sequential(records, rounds))
    threaded_measurements = measure("threaded-4", lambda: run_threaded(records, rounds, workers=4))
    print(summarize(sequential_measurements))
    print(summarize(threaded_measurements))
    print("Interpret these numbers only for this machine, build, workload, and worker count.")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Timing code that has not been checked for equivalent output.
- Using a tiny workload and treating startup overhead as the whole story.
- Reporting only the fastest result without context.
- Comparing regular CPython, free-threaded CPython, PyPy, and extension-heavy workloads as if they were the same.
- Letting benchmark code write private data or machine-specific paths into shared reports.

## 💡 Reminder

Benchmarks are evidence, not slogans.

## 🧼 Clean-Code Lens

- Keep benchmark data fictional and deterministic.
- Separate workload functions from timing functions.
- Validate worker counts and repeat counts.
- Print limitations next to results.
- Store raw measurements only when they are safe and useful.

## 🧪 Practice Tasks

1. Add a command-line option for `rounds` with a safe minimum and maximum.
2. Add a `workers` loop that tests 1, 2, and 4 workers.
3. Add runtime facts from the previous lesson to the printed notes.
4. Write a paragraph explaining why this is not a cryptography benchmark.
5. Add a test that proves sequential and threaded outputs match for a small input.

## ✅ Knowledge Check

1. Why should output equality be checked before timing comparisons?
2. What does `time.perf_counter()` measure?
3. Why are one-run benchmarks weak evidence?
4. Why can a regular GIL-enabled build and a free-threaded build produce different threaded results?
5. Why should benchmark reports include limitations?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: correctness first, elapsed clock, repeated runs, runtime mode, workload-specific limits
  WATCH: no universal speed claim from one machine
END

PRACTICE
BEGIN
  ADD: CLI validation, worker loop, runtime facts
  VERIFY: sequential equals threaded
  DOCUMENT: not cryptographic guidance
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `time.perf_counter()`](https://docs.python.org/3.14/library/time.html#time.perf_counter)
- [Official Python 3.14 documentation: `ThreadPoolExecutor`](https://docs.python.org/3.14/library/concurrent.futures.html#threadpoolexecutor)
- [Official Python 3.14 documentation: free-threaded Python single-threaded performance notes](https://docs.python.org/3.14/howto/free-threading-python.html#single-threaded-performance)
- [Official Python 3.14 documentation: `hashlib`](https://docs.python.org/3.14/library/hashlib.html)

## 🧭 Takeaways

- Correctness tests and benchmarks answer different questions.
- Threaded CPU benchmarks depend heavily on runtime mode and workload shape.
- Honest benchmark reports include limitations.
- Free-threaded Python should be evaluated with repeatable measurements, not guesses.
