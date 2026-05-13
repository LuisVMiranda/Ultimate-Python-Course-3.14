# Month 01: Algorithmic Thinking and Big O

## 🎯 Month Goal

By the end of this month, you will be able to explain why some Python programs slow down as data grows, estimate basic Big O complexity, choose better collection patterns, and build a small complexity comparison report without guessing from one timing result.

This month starts the Performance and Concurrency realm with the safest habit: understand the shape of the work before trying advanced tools.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Input size and work growth | Explain why a script that works for 10 rows can struggle at 100,000 rows. |
| 2 | Big O vocabulary | Recognize constant, linear, logarithmic, and quadratic work in beginner code. |
| 3 | Collections and search choices | Compare list scans, set membership, sorting, and bisection tradeoffs. |
| 4 | Measurement and capstone | Build a notebook-style complexity comparison report with careful timing language. |

## Lessons

1. `01-why-speed-changes-with-input-size.md`
2. `02-counting-work-and-big-o-vocabulary.md`
3. `03-linear-search-and-membership-tradeoffs.md`
4. `04-sorting-searching-and-logarithmic-thinking.md`
5. `05-measuring-growth-safely-with-timeit.md`
6. `06-complexity-comparison-capstone.md`

## Capstone

Build a local complexity comparison reporter for a fictional support-ticket backlog. The capstone compares simple approaches, validates that the data is safe and local, and prints a notebook-style report that separates observed timing from algorithmic reasoning.

## Quality Gates

- Learner can explain Big O as growth shape, not stopwatch time.
- Learner can identify common `O(1)`, `O(n)`, `O(log n)`, and `O(n²)` patterns.
- Learner can choose `set`, `dict`, sorted `list`, or `bisect` based on the job.
- Learner can run small timing checks without overclaiming.
- Learner can write performance notes that include assumptions, limits, and evidence.

