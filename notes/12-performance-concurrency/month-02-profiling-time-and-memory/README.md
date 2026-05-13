# Month 02: Profiling Time and Memory

## 🎯 Month Goal

By the end of this month, you will be able to profile Python scripts with `cProfile`, read `pstats` output, trace Python memory allocations with `tracemalloc`, and write a small profiling report that separates evidence from guesses.

This month builds on Month 01. Big O helps you reason about growth; profiling helps you find where a real script spends time and memory.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Profiling questions and baselines | Decide what you are measuring before changing code. |
| 2 | Time profiling with `cProfile` and `pstats` | Produce and read a function-level time report. |
| 3 | Memory tracing with `tracemalloc` | Compare allocation snapshots safely. |
| 4 | Professional reports and capstone | Build a local profiled-script report with tests. |

## Lessons

1. `01-profiling-before-optimizing.md`
2. `02-cprofile-and-pstats-basics.md`
3. `03-reading-profiler-output.md`
4. `04-tracing-memory-with-tracemalloc.md`
5. `05-safe-performance-reports.md`
6. `06-profiled-script-report-capstone.md`

## Capstone

Build a local profiler report for a fictional support-ticket summarizer. The capstone measures time with `cProfile`, records Python allocation peaks with `tracemalloc`, avoids private data, and includes deterministic tests through an explicit `--test` mode.

## Quality Gates

- Learner can explain the difference between guessing, timing, and profiling.
- Learner can identify hot functions from `cProfile` output.
- Learner can explain `tottime`, `cumtime`, and call counts in plain English.
- Learner can use `tracemalloc` snapshots without treating them as total system memory.
- Learner can write a privacy-safe performance report with limits and next steps.

