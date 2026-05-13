# Month 11: Performance Testing

## 🎯 Month Goal

This month teaches you how to test performance changes without confusing one fast run with proof. You will learn how benchmarks differ from correctness tests and profilers, how warmups and repetitions reduce noise, how to compare against a baseline, how to use `timeit` responsibly, and how to write a benchmark report that states evidence, limits, and next actions.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Benchmark mental models | Explain tests, profilers, benchmarks, and monitoring. |
| 2 | Harness design | Build repeatable local measurements with warmups and repetitions. |
| 3 | Baselines and variance | Compare results without overreacting to noisy runs. |
| 4 | Benchmark report capstone | Build and test a local benchmark report for a fictional workload. |

## Lessons

1. `01-why-performance-tests-exist.md`
2. `02-building-a-small-benchmark-harness.md`
3. `03-baselines-variance-and-regression-thresholds.md`
4. `04-timeit-and-small-snippet-measurements.md`
5. `05-reporting-performance-results-safely.md`
6. `06-benchmark-report-capstone.md`

## Capstone

Build a local benchmark report for a fictional support-ticket summarizer. The capstone compares two implementations, records repeated samples, applies a regression threshold, writes a privacy-safe JSON report under `generated/month11-benchmark-report/`, and includes deterministic `unittest` checks for the report logic.

## Quality Gates

- Learner can distinguish correctness tests, profilers, benchmarks, load tests, and production monitoring.
- Learner can explain warmups, repetitions, medians, minimums, variance, and baseline comparisons.
- Learner can use `time.perf_counter_ns()` and `timeit` without pretending a local number is universal.
- Learner can define a regression threshold before looking at results.
- Learner can write performance reports that avoid private data, secrets, live systems, and unsupported speed claims.
- Learner can test benchmark harness logic separately from machine-dependent timing values.
