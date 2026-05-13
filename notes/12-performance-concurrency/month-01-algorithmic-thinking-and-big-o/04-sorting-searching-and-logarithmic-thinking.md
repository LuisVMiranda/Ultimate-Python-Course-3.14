# 04 - Sorting, Searching, and Logarithmic Thinking

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why sorted data can support faster search patterns.
- Use `bisect` to find insertion points in a sorted list.
- Describe the difference between search cost and insertion cost.
- Recognize when sorting first is worth the setup work.

## 🧠 Layman Explanation

A dictionary book is useful because the words are sorted. If the words were random, you would need to scan page after page. Because they are ordered, you can jump near the middle, decide which half matters, and keep narrowing the search.

Sorted data gives your program similar power.

> Mental model: sorted order lets a search discard large parts of the input at each step.

## 🌍 Why This Matters

Sorted searching appears in scheduling, price bands, grade thresholds, event timelines, rate limits, alert priorities, and report cutoffs. A professional developer must also understand the tradeoff: sorting or inserting into sorted data has a cost.

This lesson introduces logarithmic thinking without hiding the practical limits.

## 📚 Concept Walkthrough

| Operation | Growth Shape | Practical Note |
|---|---|---|
| Scan unsorted list | `O(n)` | Simple but checks many items |
| Binary-style search | `O(log n)` | Requires sorted data |
| Sort a list | Often `O(n log n)` | Setup cost can be worth it for many searches |
| Insert into middle of list | `O(n)` | Moving elements can dominate the search |

The Python `bisect` module finds insertion points in sorted lists. It is useful, but it does not magically make every sorted-list operation cheap.

## 💻 Code Example

This example assigns a support-ticket age to a response band using sorted thresholds.

```python
from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass


@dataclass(frozen=True)
class ResponseBand:
    label: str
    max_hours: int


BANDS = (
    ResponseBand("same-day", 8),
    ResponseBand("next-day", 24),
    ResponseBand("standard", 72),
    ResponseBand("stale", 168),
)


def validate_bands(bands: tuple[ResponseBand, ...]) -> None:
    limits = [band.max_hours for band in bands]
    if limits != sorted(limits):
        raise ValueError("response bands must be sorted by max_hours")
    if len(set(limits)) != len(limits):
        raise ValueError("response band limits must be unique")


def classify_ticket_age(age_hours: int, bands: tuple[ResponseBand, ...] = BANDS) -> str:
    if age_hours < 0:
        raise ValueError("age_hours must not be negative")
    validate_bands(bands)
    limits = [band.max_hours for band in bands]
    index = bisect_right(limits, age_hours)
    if index >= len(bands):
        return "expired"
    return bands[index].label


def main() -> None:
    for age in [1, 8, 9, 25, 100, 200]:
        print(f"{age:>3} hours -> {classify_ticket_age(age)}")


if __name__ == "__main__":
    main()
```

This example validates sorted order before using `bisect`. That validation is a correctness guard: `bisect` assumes sorted input.

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Using `bisect` on unsorted data | Produces misleading results | Validate or control sorted input |
| Saying sorted insertion is only `O(log n)` | Inserting into a list moves elements | Separate search cost from movement cost |
| Sorting repeatedly inside a loop | Repeats setup work | Sort once when possible |
| Mutating shared sorted data from multiple threads | Can break ordering assumptions | Keep ownership clear and synchronized |

## 💡 Reminder

Fast search usually depends on a promise about the data. For `bisect`, the promise is sorted order.

## 🧼 Clean-Code Lens

- Validate assumptions before relying on sorted search.
- Keep threshold data small, named, and testable.
- Separate classification logic from printing.
- Avoid shared mutable sorted lists in beginner concurrency examples.
- Write tests for boundary values exactly on thresholds.

## 🧪 Practice Tasks

1. Add a `"critical-review"` band at 48 hours and update the examples.
2. Write down what should happen at exactly 24 hours and why.
3. Create an unsorted `bands` tuple and confirm validation rejects it.
4. Explain why sorting once before many searches can be a good tradeoff.

## ✅ Knowledge Check

1. What must be true before `bisect` can be trusted?
2. Why does sorted search grow more slowly than a full scan?
3. Why can sorted insertion into a list still be linear?
4. What boundary case should be tested in the example?
5. Why is shared mutation risky for sorted data?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: sorted threshold, exact boundary, validation failure, many searches
  WATCH: search cost and insertion cost are separate ideas
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: sorted input, discard halves, element movement, threshold edge, ordering invariant
END
```

## 🔗 Resources

- [Python 3.14 Standard Library: `bisect`](https://docs.python.org/3.14/library/bisect.html)
- [Python 3.14 Tutorial: More on Lists](https://docs.python.org/3.14/tutorial/datastructures.html#more-on-lists)
- [Python 3.14 Standard Library: Sequence Types](https://docs.python.org/3.14/library/stdtypes.html#sequence-types-list-tuple-range)

## 🧭 Takeaways

- Sorted data enables faster search patterns.
- `bisect` finds insertion points, not full business meaning.
- Sorting has a setup cost that can pay off for repeated searches.
- Inserting into the middle of a list can still be linear.
- Correctness assumptions should be validated or controlled.

