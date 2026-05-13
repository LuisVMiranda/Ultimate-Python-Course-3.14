# 06 - Optimized Data Transformation Tool Capstone

## 🎯 Learning Outcomes

By the end of this capstone, you will be able to:

- Plan a small performance-focused command-line project.
- Build a tested CSV transformation pipeline without loading unnecessary data.
- Compare a clear baseline implementation with an improved implementation.
- Use timing and profiling evidence in a short engineering report.
- Explain optimization tradeoffs professionally.

## 🧠 Layman Explanation

This capstone is like improving a warehouse sorting process. First, you make sure the labels are read correctly. Then you watch the process to see where time is lost. Only after that do you change the workflow. Finally, you prove the new workflow still ships the same correct packages.

The project is named `datatune`. It reads sales rows, validates them, summarizes revenue by region and product, measures performance, and produces a short report.

> Mental model: a professional optimization is a measured change with preserved behavior and a written explanation.

## 🌍 Why This Matters

Job-market Python work often includes "make this script handle real data" tasks. Employers want more than a clever loop. They want a developer who can:

- Keep input validation intact.
- Choose data structures intentionally.
- Avoid memory spikes.
- Write tests before refactoring.
- Measure runtime in a repeatable way.
- Communicate tradeoffs to teammates.

This capstone creates portfolio evidence for automation, data operations, backend support, QA tooling, and junior Python developer roles.

## 📚 Project Contract

| Requirement | Professional Purpose |
|---|---|
| Read CSV rows with `product`, `region`, `quantity`, and `unit_price` | Practice realistic tabular input |
| Validate fields and report line-numbered errors | Protect data integrity |
| Summarize revenue by region and product | Practice aggregation keys |
| Keep a baseline and optimized implementation | Compare behavior and performance fairly |
| Use `timeit` or a repeatable timing harness | Produce timing evidence |
| Use `cProfile` or `tracemalloc` where useful | Identify bottlenecks or allocations |
| Keep tests separate from benchmarks | Avoid noisy normal test runs |
| Write a performance report | Practice professional communication |

## 🗂️ Suggested Project Layout

```text
datatune/
  pyproject.toml
  README.md
  src/
    datatune/
      __init__.py
      cli.py
      models.py
      parsing.py
      transform_baseline.py
      transform_optimized.py
      reporting.py
  tests/
    test_parsing.py
    test_transform_contract.py
  benchmarks/
    benchmark_transform.py
    profile_transform.py
  docs/
    performance-report.md
```

This layout separates product code, tests, benchmarks, and written evidence. That makes the project easier to review.

## 💻 Starter Code: CLI Boundary

The CLI should validate arguments, call small functions, and avoid hiding errors. Keep detailed transformation logic in separate modules.

```python
from argparse import ArgumentParser
from pathlib import Path


def build_parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="datatune",
        description="Summarize sales CSV data with measured transformations.",
    )
    parser.add_argument("input_csv", type=Path)
    parser.add_argument("output_csv", type=Path)
    parser.add_argument(
        "--mode",
        choices=("baseline", "optimized"),
        default="optimized",
    )
    return parser


def validate_paths(input_csv: Path, output_csv: Path) -> None:
    if not input_csv.is_file():
        raise ValueError(f"Input file does not exist: {input_csv}")
    if input_csv.resolve() == output_csv.resolve():
        raise ValueError("Input and output paths must be different")


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        validate_paths(args.input_csv, args.output_csv)
        print(f"Run {args.mode} transformation here.")
    except ValueError as exc:
        parser.error(str(exc))
    return 0
```

This is not the whole solution. It is the command boundary that the learner can extend. The transformation modules should contain the parsing, validation, summary, and output functions.

## 🧪 Contract Test Example

The baseline and optimized implementations should return the same result for the same valid input. That is the most important capstone test.

```python
from decimal import Decimal


def test_baseline_and_optimized_match() -> None:
    rows = [
        {"product": "Notebook", "region": "North", "quantity": "2", "unit_price": "4.50"},
        {"product": "Notebook", "region": " north ", "quantity": "3", "unit_price": "4.50"},
        {"product": "Pen", "region": "South", "quantity": "10", "unit_price": "1.25"},
    ]

    baseline = summarize_with_baseline(rows)
    optimized = summarize_with_index(rows)

    assert baseline == optimized
    assert optimized[("north", "Notebook")] == Decimal("22.50")
    assert optimized[("south", "Pen")] == Decimal("12.50")
```

The exact function names can change, but the idea should stay: the optimized path must match the baseline before performance claims matter.

## 📈 Benchmark Report Template

```text
# datatune Performance Report

Python version:
Machine context:
Input shape:
Command used:
Baseline result:
Optimized result:
Correctness checks:
Main bottleneck found:
Change made:
Tradeoff accepted:
Next improvement not taken:
```

Keep the report short and honest. It is better to say "this improved generated CSV input on my laptop" than to pretend the result proves universal speed.

## 🔐 Safety and Reliability Notes

The capstone handles files and business-like data, so security and stability matter.

- Treat input CSV files as untrusted.
- Avoid overwriting the input file.
- Do not print full rows in validation errors.
- Use `Decimal` for money-like values.
- Keep benchmark fixtures fake and reproducible.
- Write output atomically if you later make the tool production-like.
- Do not use shell commands to process paths supplied by users.

## ⚠️ Common Mistakes

- Optimizing before baseline tests exist.
- Comparing baseline and optimized implementations on different input data.
- Loading the full CSV into memory when the summary can stream.
- Treating one benchmark run as proof.
- Ignoring invalid rows because validation slows the program.
- Writing a report that says "faster" without numbers, input size, or command.

## 💡 Reminder

The capstone is not finished when the code works once. It is finished when the result is correct, measured, documented, and understandable.

## 🧼 Clean-Code Lens

- Keep CLI parsing thin.
- Put CSV parsing and row validation in their own module.
- Use stable tuple or dataclass keys for summaries.
- Keep baseline code simple enough to trust.
- Keep optimized code readable enough to review.
- Document why each optimization was chosen.

## 🧪 Practice Tasks

1. Create the `datatune` project layout with `src/`, `tests/`, `benchmarks/`, and `docs/`.
2. Implement CSV parsing with line-numbered validation errors.
3. Implement a simple baseline summarizer.
4. Implement an optimized summarizer using an intentional data-structure choice.
5. Write a contract test proving both summarizers match.
6. Write a benchmark script and a short performance report.

## ✅ Knowledge Check

1. Why should the baseline implementation be simple?
2. What should the contract test prove?
3. Why should benchmark fixtures be fake and reproducible?
4. What information belongs in a performance report?
5. Why is skipping validation a bad optimization?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: src layout, tests folder, benchmarks folder, docs report
END

TASK 2
BEGIN
  CONSIDER: csv.DictReader, required fields, Decimal, line numbers
END

TASK 3
BEGIN
  CONSIDER: readable loops, correct grouping, no cleverness
END

TASK 4
BEGIN
  CONSIDER: dictionary aggregation, streaming rows, stable keys
END

TASK 5
BEGIN
  CONSIDER: same input, same output, edge cases, invalid rows
END

TASK 6
BEGIN
  CONSIDER: repeatable command, input size, baseline, optimized, caveats
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: trust, behavior equivalence, privacy, repeatability, validation integrity
END
```

## 🔗 Resources

- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 `timeit` documentation](https://docs.python.org/3.14/library/timeit.html)
- [Python 3.14 `profile` and `cProfile` documentation](https://docs.python.org/3.14/library/profile.html)
- [Python 3.14 `tracemalloc` documentation](https://docs.python.org/3.14/library/tracemalloc.html)

## 🧭 Takeaways

- A capstone optimization needs correctness, measurement, and explanation.
- Baseline code is useful because it gives the optimized code something trustworthy to match.
- Streaming and dictionary aggregation can make data transformations scale better.
- Benchmarks belong beside clear notes about input, environment, and commands.
- Professional performance work keeps security, privacy, and validation intact.

