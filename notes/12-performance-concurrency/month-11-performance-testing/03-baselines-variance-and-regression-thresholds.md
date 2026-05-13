# Baselines, Variance, and Regression Thresholds

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why benchmarks need a baseline.
- Describe variance in plain English.
- Define a regression threshold before judging results.
- Classify benchmark changes as faster, stable, slower, or inconclusive.

## 🧠 Layman Explanation

A baseline is yesterday's measured route time. Variance is the normal wiggle in today's traffic. A regression threshold is the amount of slowdown you agree is large enough to investigate.

> Key mental model: compare performance against a baseline with a tolerance, not against a wish.

## 🌍 Why This Matters

Without baselines, teams argue from memory. Without thresholds, they overreact to tiny changes or ignore serious slowdowns. Professional performance testing turns vague concern into a reviewable rule: "If median time is more than 10% slower than baseline for this workload, investigate."

| Concept | Plain Meaning | Example |
|---|---|---|
| Baseline | Previous trusted measurement | Median was 50,000 ns per operation. |
| Current sample | New measurement | Median is 54,000 ns per operation. |
| Threshold | Agreed tolerance | Investigate above 10% slower. |
| Variance | Natural spread in samples | Background activity changed one sample. |
| Decision | Engineering interpretation | Stable because slowdown is below threshold. |

## 📚 Concept Walkthrough

Thresholds should be chosen before looking at the result. A tight threshold may be appropriate for a critical hot path; a wider threshold may be better for a noisy local teaching benchmark. The report should show the baseline, current median, percentage change, threshold, and decision.

Do not hide variance. If samples swing wildly, the honest conclusion may be "inconclusive; improve the benchmark environment" instead of "faster" or "slower."

## 💻 Code Example: Classify a Benchmark Change

```python
from __future__ import annotations

from dataclasses import dataclass
from statistics import median


@dataclass(frozen=True)
class BenchmarkDecision:
    baseline_ns: float
    current_median_ns: float
    percent_change: float
    threshold_percent: float
    status: str


def sample_spread_percent(samples_ns: list[int]) -> float:
    if not samples_ns:
        raise ValueError("samples are required")
    best = min(samples_ns)
    worst = max(samples_ns)
    if best <= 0:
        raise ValueError("samples must be positive")
    return ((worst - best) / best) * 100


def classify_change(
    baseline_ns: float,
    current_samples_ns: list[int],
    *,
    threshold_percent: float = 10.0,
    max_spread_percent: float = 25.0,
) -> BenchmarkDecision:
    if baseline_ns <= 0 or threshold_percent <= 0:
        raise ValueError("baseline and threshold must be positive")
    spread = sample_spread_percent(current_samples_ns)
    current_median = median(current_samples_ns)
    percent_change = ((current_median - baseline_ns) / baseline_ns) * 100

    if spread > max_spread_percent:
        status = "inconclusive"
    elif percent_change > threshold_percent:
        status = "slower"
    elif percent_change < -threshold_percent:
        status = "faster"
    else:
        status = "stable"

    return BenchmarkDecision(
        baseline_ns=baseline_ns,
        current_median_ns=current_median,
        percent_change=percent_change,
        threshold_percent=threshold_percent,
        status=status,
    )


def main() -> None:
    decision = classify_change(50_000, [52_000, 53_000, 54_000, 52_500, 53_500])
    print(decision)
    print("Decision is based on the threshold and visible sample spread.")


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Choosing the threshold after seeing the result.
- Treating a 2% local change as a crisis in a noisy benchmark.
- Ignoring a large sample spread.
- Comparing different input sizes against the same baseline.
- Using a baseline from another machine without clearly labeling it.

## 💡 Reminder

A benchmark decision should be boring to audit: baseline, current samples, threshold, status, and limits.

## 🧼 Clean-Code Lens

- Validate that samples and baselines are positive.
- Return a structured decision instead of scattered print statements.
- Keep "inconclusive" as a valid outcome.
- Use explicit names such as `threshold_percent`.
- Keep baseline data tied to a named workload and input size.

## 🧪 Practice Tasks

1. Change the samples so the status becomes `slower`.
2. Change the samples so the status becomes `faster`.
3. Create a noisy sample list that becomes `inconclusive`.
4. Add a `workload_name` field to `BenchmarkDecision`.
5. Write one sentence explaining why thresholds should be chosen before seeing results.

## ✅ Knowledge Check

1. What is a baseline?
2. What does variance mean in a benchmark?
3. Why can `inconclusive` be the correct answer?
4. Why should the input size match the baseline?
5. What does a regression threshold protect the team from?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: previous measurement, sample spread, honest uncertainty, same workload, overreaction and ignored slowdowns
  WATCH: threshold first, decision second
END

PRACTICE
BEGIN
  TRY: slower, faster, noisy, workload field
  EXPLAIN: avoid moving the goalposts
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `statistics.median()`](https://docs.python.org/3.14/library/statistics.html#statistics.median)
- [Official Python 3.14 documentation: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: Floating-point arithmetic notes](https://docs.python.org/3.14/tutorial/floatingpoint.html)

## 🧭 Takeaways

- Baselines make performance comparisons concrete.
- Variance is normal and must be visible.
- Regression thresholds should be chosen before judging results.
- `inconclusive` is better than a fake conclusion.
