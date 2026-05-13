# Building a Small Benchmark Harness

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain warmups, repetitions, samples, and per-operation timing.
- Build a small benchmark harness with `time.perf_counter_ns()`.
- Use median and minimum values without hiding the full sample list.
- Keep benchmark setup separate from the measured operation.

## 🧠 Layman Explanation

A benchmark harness is a stopwatch routine with rules. It says what to run before timing, how many times to repeat the work, and how to summarize the results.

> Key mental model: the harness should measure the operation, not random setup work or one lucky run.

## 🌍 Why This Matters

Real performance work needs repeatability. If every developer times code differently, the team cannot compare results. A small harness gives beginners a practical foundation before they use heavier tools.

| Harness Part | Purpose | Professional Habit |
|---|---|---|
| Workload builder | Creates fixed input data | Avoids changing data between runs. |
| Warmup | Runs before samples | Reduces first-run effects. |
| Inner loop | Repeats tiny operations | Makes short work measurable. |
| Samples | Stores repeated timings | Shows noise instead of hiding it. |
| Summary | Reports median, min, max | Communicates evidence carefully. |

## 📚 Concept Walkthrough

Short operations can be too fast to measure reliably once. A harness often repeats the operation many times inside one timed sample, then divides by the repeat count. That produces a per-operation estimate while keeping the clock reading large enough to be useful.

Warmups matter because the first run may pay setup costs: imports, cache population, branch predictor behavior, filesystem metadata, or other local effects. Warmups are not magic; they simply make the measured samples more comparable.

## 💻 Code Example: A Reusable Local Harness

```python
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from statistics import median
from time import perf_counter_ns


@dataclass(frozen=True)
class BenchmarkSummary:
    name: str
    samples_ns: tuple[int, ...]
    median_ns: float
    best_ns: int
    worst_ns: int


def benchmark(
    name: str,
    operation: Callable[[], object],
    *,
    warmups: int = 2,
    samples: int = 5,
    inner_loops: int = 100,
) -> BenchmarkSummary:
    if warmups < 0 or samples <= 0 or inner_loops <= 0:
        raise ValueError("warmups must be >= 0; samples and inner_loops must be positive")

    for _ in range(warmups):
        operation()

    timings: list[int] = []
    for _ in range(samples):
        started_ns = perf_counter_ns()
        for _ in range(inner_loops):
            operation()
        elapsed_ns = perf_counter_ns() - started_ns
        timings.append(elapsed_ns // inner_loops)

    return BenchmarkSummary(
        name=name,
        samples_ns=tuple(timings),
        median_ns=median(timings),
        best_ns=min(timings),
        worst_ns=max(timings),
    )


def normalize_ticket_ids() -> tuple[str, ...]:
    raw_ids = (" ticket-001 ", "Ticket-002", "TICKET-003")
    return tuple(ticket_id.strip().upper() for ticket_id in raw_ids)


def main() -> None:
    result = benchmark("normalize-ticket-ids", normalize_ticket_ids)
    print(result)
    print("Report the sample list so reviewers can see noise.")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Measuring input creation when you meant to measure processing.
- Using a huge workload that makes local practice painfully slow.
- Reporting only the fastest result without saying it was the fastest.
- Reporting only the average and hiding unstable samples.
- Writing benchmark code that cannot fail when the operation returns the wrong answer.

## 💡 Reminder

A harness is part of the experiment. If the harness is sloppy, the numbers are sloppy.

## 🧼 Clean-Code Lens

- Pass the operation as a callable so timing code is reusable.
- Validate benchmark parameters.
- Store raw samples, not only a final number.
- Keep result objects structured with a dataclass.
- Keep benchmark examples short enough for local learner machines.

## 🧪 Practice Tasks

1. Add a `total_ns` field to `BenchmarkSummary`.
2. Add a correctness check that expects three normalized ticket IDs.
3. Change `inner_loops` and explain how it affects noisy short operations.
4. Add a second operation that uses a list instead of a tuple and compare samples.

## ✅ Knowledge Check

1. Why does the harness run warmups?
2. Why does the code divide elapsed time by `inner_loops`?
3. Why should the raw sample list be included in reports?
4. What does the median help with?
5. Why should setup work be separated from the measured operation?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: first-run effects, per-operation estimate, visible noise, middle sample, isolate measured work
  WATCH: median does not remove the need to inspect samples
END

PRACTICE
BEGIN
  ADD: total_ns, correctness check, inner-loop note, second operation
  COMPARE: samples before conclusions
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `time.perf_counter_ns()`](https://docs.python.org/3.14/library/time.html#time.perf_counter_ns)
- [Official Python 3.14 documentation: `statistics`](https://docs.python.org/3.14/library/statistics.html)
- [Official Python 3.14 documentation: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- A benchmark harness defines the rules of measurement.
- Warmups and repetitions reduce some noise but do not eliminate it.
- Raw samples help reviewers judge stability.
- Setup and measurement should stay separate.
