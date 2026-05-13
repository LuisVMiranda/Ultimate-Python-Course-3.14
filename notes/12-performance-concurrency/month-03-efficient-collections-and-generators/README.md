# Month 03: Efficient Collections and Generators

## 🎯 Month Goal

By the end of this month, you will be able to choose efficient built-in collections, build lazy generator pipelines, process files one row at a time, and explain the tradeoffs between speed, memory, clarity, and safety.

This month builds on Month 01 and Month 02. Big O helps you predict growth, profiling helps you measure real work, and this month shows how collection choices and streaming designs reduce wasted memory before the program becomes hard to maintain.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Choosing collections by workload | Pick `list`, `dict`, `set`, `Counter`, or `deque` based on the operation. |
| 2 | Counting, grouping, and queues | Use specialized collections without hiding business rules. |
| 3 | Generators and lazy pipelines | Process values as a stream instead of loading everything at once. |
| 4 | Safe streaming capstone | Build a local file processor with tests and bounded memory habits. |

## Lessons

1. `01-choosing-collections-by-workload.md`
2. `02-counting-grouping-and-deques.md`
3. `03-generator-functions-and-lazy-pipelines.md`
4. `04-itertools-and-bounded-streams.md`
5. `05-streaming-files-with-pathlib-and-csv.md`
6. `06-streaming-file-processor-capstone.md`

## Capstone

Build a local streaming processor for fictional support-event CSV rows. The capstone reads input rows lazily, validates each row, summarizes counts, writes a privacy-safe report, and includes deterministic tests through an explicit `--test` mode.

## Quality Gates

- Learner can choose a collection based on the common operation.
- Learner can explain when a generator saves memory and when it does not.
- Learner can use `itertools` for bounded streaming patterns.
- Learner can process CSV files without loading the whole file into memory.
- Learner can keep local file examples inside an explicit workspace boundary.

