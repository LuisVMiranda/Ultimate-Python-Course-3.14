# 05 - Measuring Growth Safely With timeit

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use `timeit` to compare small Python functions carefully.
- Explain why timing results are observations, not universal truth.
- Measure several input sizes instead of one tiny case.
- Write performance notes that include limits and assumptions.

## 🧠 Layman Explanation

Timing code is like timing a commute. One trip tells you something, but it does not prove every future trip will take the same time. Traffic, weather, route, and starting point matter.

`timeit` helps you measure small code snippets while avoiding several common timing traps, but you still need judgment.

> Mental model: timing is evidence; Big O is reasoning about the shape behind the evidence.

## 🌍 Why This Matters

Performance work can become dangerous when developers trust one stopwatch result too much. A team might rewrite readable code for a tiny improvement, miss the real bottleneck, or publish a benchmark that does not match production.

Good performance notes are modest, repeatable, and honest about limits.

## 📚 Concept Walkthrough

| Habit | Why It Helps | Example |
|---|---|---|
| Measure multiple sizes | Reveals growth shape | 100, 1,000, 10,000 items |
| Repeat measurements | Reduces one-run noise | Use `timeit.repeat()` |
| Keep setup separate | Avoids timing data construction by accident | Build data before timed callable |
| Avoid overclaiming | Hardware and environment vary | Say "observed on this run" |

## 💻 Code Example

This example compares repeated membership checks against a list and a set. The exact numbers are less important than the growth pattern.

```python
from __future__ import annotations

import timeit
from dataclasses import dataclass


@dataclass(frozen=True)
class TimingRow:
    size: int
    list_seconds: float
    set_seconds: float


def build_ids(size: int) -> list[str]:
    if size <= 0:
        raise ValueError("size must be positive")
    return [f"ID-{number:06d}" for number in range(size)]


def list_membership(ids: list[str], target: str) -> bool:
    return target in ids


def set_membership(id_lookup: set[str], target: str) -> bool:
    return target in id_lookup


def best_time(callable_under_test) -> float:
    repeats = timeit.repeat(callable_under_test, number=1_000, repeat=5)
    return min(repeats)


def compare_membership(sizes: list[int]) -> list[TimingRow]:
    rows: list[TimingRow] = []
    for size in sizes:
        ids = build_ids(size)
        lookup = set(ids)
        missing = "ID-MISSING"
        rows.append(
            TimingRow(
                size=size,
                list_seconds=best_time(lambda: list_membership(ids, missing)),
                set_seconds=best_time(lambda: set_membership(lookup, missing)),
            )
        )
    return rows


def main() -> None:
    for row in compare_membership([100, 1_000, 5_000]):
        print(
            f"size={row.size:>5} "
            f"list={row.list_seconds:.6f}s "
            f"set={row.set_seconds:.6f}s"
        )
    print("Note: these are local observations, not universal guarantees.")


if __name__ == "__main__":
    main()
```

This lesson uses bounded sizes so the example remains safe in a learning environment.

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Measuring only one size | Hides growth | Use a small sequence of sizes |
| Timing setup by accident | Compares the wrong thing | Build data outside the timed callable |
| Reporting averages only | Outliers can distort | Inspect repeats and use modest language |
| Treating timing as proof | Machines differ | Combine timing with complexity reasoning |

## 💡 Reminder

Use timing to check your reasoning, not to replace it.

## 🧼 Clean-Code Lens

- Keep benchmark helpers small and named.
- Keep data generation separate from the timed operation.
- Use bounded input sizes in lessons and CI.
- Print notes that explain limits.
- Never benchmark with private production data in learner material.

## 🧪 Practice Tasks

1. Add size `10_000` and observe whether the trend changes.
2. Change the target to the first ID and explain why list timing may improve.
3. Add a comment explaining why `set(ids)` is outside the timed lambda.
4. Write a two-sentence benchmark note that avoids overclaiming.

## ✅ Knowledge Check

1. What does `timeit` help measure?
2. Why should setup be separated from the timed operation?
3. Why should you test several input sizes?
4. Why is the minimum repeat sometimes reported in small benchmarks?
5. What should a responsible timing note avoid claiming?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: larger bounded size, first item, setup outside timing, modest wording
  WATCH: timing observations vary by machine and current load
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: small snippets, setup separation, growth trend, repeat noise, no universal guarantee
END
```

## 🔗 Resources

- [Python 3.14 Standard Library: `timeit`](https://docs.python.org/3.14/library/timeit.html)
- [Python 3.14 Standard Library: `time`](https://docs.python.org/3.14/library/time.html)
- [Python 3.14 Standard Library: Built-in Types](https://docs.python.org/3.14/library/stdtypes.html)

## 🧭 Takeaways

- `timeit` gives useful local evidence for small snippets.
- Timing must be interpreted with care.
- Multiple input sizes reveal more than one tiny case.
- Setup and timed work should be separated.
- Responsible performance notes include limits and assumptions.

