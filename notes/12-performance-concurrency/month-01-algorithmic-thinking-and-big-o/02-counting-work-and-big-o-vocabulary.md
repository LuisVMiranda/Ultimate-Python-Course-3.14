# 02 - Counting Work and Big O Vocabulary

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain Big O as a way to describe growth.
- Recognize constant, linear, logarithmic, and quadratic patterns.
- Connect simple Python loops to complexity vocabulary.
- Avoid common beginner mistakes when naming complexity.

## 🧠 Layman Explanation

Big O is like describing the shape of a hill. You are not saying exactly how many seconds a hike takes. You are saying whether the hill stays flat, rises steadily, rises slowly, or gets steep very quickly.

In code, Big O describes how the amount of work changes as the input grows.

> Mental model: Big O describes the growth shape of work, not the exact runtime of one machine.

## 🌍 Why This Matters

Professional developers use Big O to discuss tradeoffs before rewriting code. If a report generator has a nested loop over the same 50,000 rows, the team needs vocabulary to explain why it may become a problem.

This vocabulary is also common in technical interviews, code reviews, backend work, data pipelines, and performance incident reviews.

## 📚 Concept Walkthrough

| Big O | Plain Meaning | Common Python Shape |
|---|---|---|
| `O(1)` | Work stays about the same | Read one known dictionary key |
| `O(log n)` | Work grows very slowly | Repeatedly split a sorted search range |
| `O(n)` | Work grows with the input | One loop over a list |
| `O(n²)` | Work grows by comparing many pairs | Nested loops over the same collection |

Big O usually ignores constant factors. Two linear functions can have different real runtimes, but both still grow in a linear shape.

## 💻 Code Example

This example estimates operation counts for simple shapes without relying on machine timing.

```python
from __future__ import annotations


def constant_work_count(size: int) -> int:
    validate_size(size)
    return 1 if size > 0 else 0


def linear_work_count(size: int) -> int:
    validate_size(size)
    return size


def pairwise_work_count(size: int) -> int:
    validate_size(size)
    return size * size


def halving_work_count(size: int) -> int:
    validate_size(size)
    steps = 0
    remaining = max(size, 1)
    while remaining > 1:
        remaining //= 2
        steps += 1
    return steps


def validate_size(size: int) -> None:
    if size < 0:
        raise ValueError("size must not be negative")


def build_table(sizes: list[int]) -> list[dict[str, int]]:
    return [
        {
            "size": size,
            "constant": constant_work_count(size),
            "logarithmic": halving_work_count(size),
            "linear": linear_work_count(size),
            "quadratic": pairwise_work_count(size),
        }
        for size in sizes
    ]


def main() -> None:
    for row in build_table([1, 10, 100, 1_000]):
        print(row)


if __name__ == "__main__":
    main()
```

The `pairwise_work_count()` function grows dramatically because every increase in size affects both sides of the multiplication.

## ⚠️ Common Mistakes

| Mistake | Why It Is Wrong | Better Habit |
|---|---|---|
| Saying every loop is bad | A single loop is often fine | Identify the growth and context |
| Calling nested loops always `O(n²)` | Some loops use different input sizes | Name each input when needed |
| Treating Big O as seconds | Big O is not a stopwatch | Use Big O for shape, timing for observation |
| Ignoring data structure choice | Collections have different lookup behavior | Choose the structure for the operation |

## 💡 Reminder

Big O helps you compare approaches before performance becomes urgent.

## 🧼 Clean-Code Lens

- Keep complexity examples small and direct.
- Use validation so impossible inputs do not create misleading reports.
- Name functions after the work pattern they demonstrate.
- Prefer readable formulas over clever shortcuts while learning.
- Document assumptions when complexity depends on input shape.

## 🧪 Practice Tasks

1. Add a `triple_nested_work_count(size)` function and predict its growth shape.
2. Change `build_table()` to include sizes `[2, 4, 8, 16, 32]`.
3. Explain why `halving_work_count()` grows much more slowly than `linear_work_count()`.
4. Write one review comment you would leave on a nested-loop implementation over a large file.

## ✅ Knowledge Check

1. What does Big O describe?
2. Why do constant factors usually disappear from Big O notation?
3. Which pattern does one full scan over a list usually represent?
4. Why can pairwise comparisons become expensive quickly?
5. Why should code review discuss assumptions about input size?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: cubic growth, powers of two, repeated halving, review evidence
  WATCH: do not convert Big O into exact seconds
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: growth shape, ignore constants, linear scan, nested pair work, realistic input assumptions
END
```

## 🔗 Resources

- [Python 3.14 Standard Library: Built-in Types](https://docs.python.org/3.14/library/stdtypes.html)
- [Python 3.14 Tutorial: Data Structures](https://docs.python.org/3.14/tutorial/datastructures.html)
- [Python 3.14 Standard Library: `timeit`](https://docs.python.org/3.14/library/timeit.html)

## 🧭 Takeaways

- Big O describes how work grows.
- `O(1)`, `O(log n)`, `O(n)`, and `O(n²)` are beginner-critical patterns.
- Nested pairwise work deserves extra attention on large inputs.
- Complexity vocabulary supports better code reviews.
- Measurement and Big O answer related but different questions.

