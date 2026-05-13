# 01 - Performance Mindset and Measurement

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain performance in plain language before discussing tools.
- Define a small, measurable performance goal.
- Separate correctness tests from benchmark measurements.
- Use `time.perf_counter()` for simple timing experiments.
- Avoid common optimization mistakes that make code harder to trust.

## 🧠 Layman Explanation

Performance is not about making every line of code look clever. It is about making the program meet a real need: finish the report before the meeting, process the file without freezing, respond before a user gives up, or run the nightly job before business opens.

Think of performance like improving a delivery route. You do not repaint the truck first. You check where the driver is losing time, whether the route repeats streets, whether packages are loaded in the wrong order, and whether the destination list is even correct.

> Mental model: optimize the measured bottleneck, not the part of the code that merely looks slow.

## 🌍 Why This Matters

Junior developers often inherit scripts that "work" on small files but fail on real data. A job-market-ready developer can ask better questions:

- What input size matters?
- What time limit matters?
- What memory limit matters?
- What behavior must never change?
- How will we prove the change helped?

This matters in automation, backend services, data pipelines, test suites, CLI tools, and production support work. A slow program is not automatically bad, but an unexplained slow program is difficult to operate.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Baseline | The current behavior before changes | Measure before editing so you can compare fairly. |
| Bottleneck | The part that limits the whole program | Focus effort where improvement can matter. |
| Benchmark | A repeatable timing check | Compare implementations under similar conditions. |
| Correctness test | A check that proves the answer is right | Prevent "faster but wrong" changes. |
| Performance budget | The limit the program should stay under | Example: process 50,000 rows in under 2 seconds. |

## 💻 Code Example: A Tiny Measurement Harness

The first measurement tool can be simple. This example times a callable several times and reports the median. Median is useful because one unusually slow run should not dominate the result.

```python
from collections.abc import Callable
from statistics import median
from time import perf_counter


def measure_seconds(action: Callable[[], object], repeats: int = 7) -> float:
    if repeats < 1:
        raise ValueError("repeats must be at least 1")

    timings: list[float] = []
    for _ in range(repeats):
        start = perf_counter()
        action()
        timings.append(perf_counter() - start)
    return median(timings)


def count_large_values(values: list[int], minimum: int) -> int:
    count = 0
    for value in values:
        if value >= minimum:
            count += 1
    return count


def demo() -> None:
    values = list(range(200_000))
    seconds = measure_seconds(lambda: count_large_values(values, 150_000))
    print(f"Median runtime: {seconds:.6f} seconds")


if __name__ == "__main__":
    demo()
```

This does not replace `timeit` or a profiler. It teaches the habit: measure a real action repeatedly, then make a decision.

## 🧪 Correctness Before Speed

Before changing the implementation, write a small behavior check. A program that becomes faster by dropping records, rounding money incorrectly, or skipping validation is not improved.

```python
def test_count_large_values() -> None:
    values = [3, 10, 10, 12, 20]

    result = count_large_values(values, 10)

    assert result == 4
```

In real projects, keep these checks in a test file. The benchmark can live separately because timing checks are often noisy and should not fail a normal test run unless the team intentionally creates a performance gate.

## 🔐 Safety and Reliability Notes

Performance work often touches production data. Treat that as a privacy and reliability concern:

- Do not benchmark with sensitive customer records when fake data will work.
- Do not print full records in timing logs.
- Do not remove validation just to make a benchmark look better.
- Do not compare results from different machines as if they are exact proof.
- Do not make a program concurrent until the sequential version is correct and measured.

## ⚠️ Common Mistakes

- Optimizing code that is not the bottleneck.
- Timing a function once and trusting the result.
- Measuring with tiny fake input that hides the real problem.
- Changing multiple things at once, then not knowing which change helped.
- Treating faster output as acceptable without checking correctness.
- Adding complex caching or concurrency before choosing the right data structure.

## 💡 Reminder

The fastest professional optimization is often a better question: "What exactly is slow, for which input, and what result must stay unchanged?"

## 🧼 Clean-Code Lens

- Keep measurement helpers separate from business logic.
- Name benchmarks after the scenario they measure.
- Keep input data generation deterministic.
- Document hardware, Python version, input size, and command used.
- Use correctness tests as a guardrail before and after optimization.
- Prefer readable improvements before clever tricks.

## 🧪 Practice Tasks

1. Write a function that calculates the total length of strings in a list.
2. Write a correctness check for an empty list and a list with three strings.
3. Use `measure_seconds()` to time the function with 100,000 generated strings.
4. Record the Python version, input size, and median timing in a short note.
5. Change only one implementation detail and measure again.

## ✅ Knowledge Check

1. Why should correctness tests come before performance changes?
2. What is a bottleneck?
3. Why is a single timing run weak evidence?
4. What should you write down when reporting a benchmark result?
5. Why can benchmarking with real customer data be a security problem?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: loop, accumulator, meaningful name, output value
END

TASK 2
BEGIN
  CONSIDER: empty input, normal input, expected total
END

TASK 3
BEGIN
  CONSIDER: generated data, repeat timing, median result
END

TASK 4
BEGIN
  CONSIDER: Python version, machine context, input size, command
END

TASK 5
BEGIN
  CONSIDER: one change only, compare to baseline, keep tests passing
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: correctness, bottleneck, noise, repeatability, privacy, benchmark notes
END
```

## 🔗 Resources

- [Python 3.14 `time` documentation](https://docs.python.org/3.14/library/time.html)
- [Python 3.14 `statistics` documentation](https://docs.python.org/3.14/library/statistics.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `platform` documentation](https://docs.python.org/3.14/library/platform.html)

## 🧭 Takeaways

- Performance starts with a real requirement and a baseline.
- Correctness tests protect the meaning of the program while you optimize.
- Repeated measurements are stronger than one timing result.
- Benchmark notes should be clear enough for another developer to repeat.
- Security and privacy still matter during performance work.
