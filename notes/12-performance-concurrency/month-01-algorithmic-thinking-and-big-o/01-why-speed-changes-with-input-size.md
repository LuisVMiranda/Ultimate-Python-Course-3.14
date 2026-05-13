# 01 - Why Speed Changes With Input Size

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why a program can feel fast on small data and slow on larger data.
- Describe input size as a performance driver.
- Count simple units of work in a loop.
- Write a small Python example that reports work growth safely.

## 🧠 Layman Explanation

Imagine checking whether one name appears on a paper list. If the list has 10 names, you can scan it quickly. If the list has 100,000 names, the same method still works, but it may take much longer because there is more paper to inspect.

Programs have the same problem. A piece of code is not just "fast" or "slow." It has a relationship with the amount of input it receives.

> Mental model: performance starts with asking "how much work happens when the input gets bigger?"

## 🌍 Why This Matters

In real jobs, small scripts often grow into tools that handle larger files, more users, bigger reports, or repeated automation. A script that works during development can become expensive when it runs every hour, every customer, or every line in a production file.

This lesson does not ask you to memorize formulas. It teaches you to notice growth before you reach for optimization tricks.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Professional Use |
|---|---|---|
| Input size | How much data the program receives | Number of rows, files, tickets, users, or events |
| Unit of work | One meaningful step you choose to count | One comparison, one loop body, one lookup |
| Growth | How work changes as input size changes | Helps predict behavior beyond a tiny sample |
| Worst case | The hardest normal input for the approach | Searching the whole list before finding nothing |

## 💻 Code Example

This example counts comparisons while searching a fictional support-ticket list. It avoids real customer data and does not read or write files.

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SearchResult:
    found: bool
    comparisons: int


def contains_ticket(ticket_ids: list[str], target: str) -> SearchResult:
    comparisons = 0
    for ticket_id in ticket_ids:
        comparisons += 1
        if ticket_id == target:
            return SearchResult(found=True, comparisons=comparisons)
    return SearchResult(found=False, comparisons=comparisons)


def build_ticket_ids(size: int) -> list[str]:
    if size < 0:
        raise ValueError("size must not be negative")
    return [f"TICKET-{number:05d}" for number in range(size)]


def report_growth(sizes: list[int], missing_ticket: str) -> list[tuple[int, int]]:
    report: list[tuple[int, int]] = []
    for size in sizes:
        result = contains_ticket(build_ticket_ids(size), missing_ticket)
        report.append((size, result.comparisons))
    return report


def main() -> None:
    for size, comparisons in report_growth([10, 100, 1_000], "TICKET-MISSING"):
        print(f"input size={size:>5} comparisons={comparisons:>5}")


if __name__ == "__main__":
    main()
```

The important idea is not the exact output formatting. The important idea is that a missing ticket requires checking every ticket in this list-based approach.

## ⚠️ Common Mistakes

| Mistake | Why It Misleads | Better Habit |
|---|---|---|
| Testing only tiny data | Hides growth problems | Try several input sizes |
| Calling code "fast" after one run | A single run can be noisy | Combine reasoning with measurement |
| Counting every CPU detail | Too much detail for early learning | Count a meaningful operation |
| Blaming Python first | The algorithm may be the issue | Compare approaches before changing tools |

## 💡 Reminder

A program that works correctly on 10 items may still need a better approach for 100,000 items.

## 🧼 Clean-Code Lens

- Keep data generation separate from the search function.
- Validate input where bad values would make the result misleading.
- Return structured results instead of printing from deep inside the function.
- Use fictional, local data when teaching performance examples.
- Name the unit of work you are counting.

## 🧪 Practice Tasks

1. Change the sizes to `[1, 10, 100, 10_000]` and describe the growth pattern.
2. Search for the first ticket instead of a missing ticket and compare the number of comparisons.
3. Add a search for the last ticket and explain why it behaves like the missing-ticket case.
4. Write one sentence explaining why this is not a timing benchmark yet.

## ✅ Knowledge Check

1. What does input size mean in this lesson?
2. Why does a missing ticket make the list search do the most work?
3. Why is counting comparisons useful before using a stopwatch?
4. What is one clean-code reason to return `SearchResult` instead of printing inside `contains_ticket()`?
5. Why should examples use fictional data here?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: size list, missing item, first item, last item
  WATCH: comparisons are evidence of work shape, not wall-clock timing
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: amount of data, full scan, unit of work, separation of concerns, privacy-safe examples
END
```

## 🔗 Resources

- [Python 3.14 Tutorial: Data Structures](https://docs.python.org/3.14/tutorial/datastructures.html)
- [Python 3.14 Standard Library: Built-in Types](https://docs.python.org/3.14/library/stdtypes.html)
- [Python 3.14 Standard Library: `timeit`](https://docs.python.org/3.14/library/timeit.html)

## 🧭 Takeaways

- Performance depends on how work grows with input size.
- Counting a simple unit of work builds intuition before benchmarking.
- Worst-case thinking helps you avoid surprises.
- Safe examples should use local, fictional data.
- Big O begins with noticing growth, not memorizing symbols.

