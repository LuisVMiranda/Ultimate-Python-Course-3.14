# 02 - cProfile and pstats Basics

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use `cProfile` to collect function-level timing data.
- Use `pstats` to sort and print profile results.
- Explain why profiler output has overhead.
- Keep profiling examples bounded and local.

## 🧠 Layman Explanation

`cProfile` is like a time sheet for your Python functions. It watches which functions run, how often they run, and how much measured time they use.

`pstats` is the report reader. It lets you sort the time sheet so the most useful rows appear first.

> Mental model: `cProfile` records the calls; `pstats` helps you read the calls.

## 🌍 Why This Matters

Large scripts usually do many small things. A developer may think file loading is slow, but the profiler may show that repeated formatting or validation is the real cost.

`cProfile` is useful because it works with the standard library. You can start learning profiling without installing extra tools.

## 📚 Concept Walkthrough

| Tool | Role | Beginner Use |
|---|---|---|
| `cProfile.Profile()` | Collects profiling data | Wrap a function call |
| `enable()` / `disable()` | Starts and stops collection | Profile only the target workload |
| `pstats.Stats` | Reads and formats data | Sort by cumulative time |
| `SortKey.CUMULATIVE` | Sorts by function plus callees | Find broad expensive operations |

## 💻 Code Example

This example profiles a local report builder and prints the top profiler rows.

```python
from __future__ import annotations

import cProfile
import io
import pstats
from dataclasses import dataclass
from pstats import SortKey


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    status: str


def build_tickets(count: int) -> list[Ticket]:
    if count <= 0:
        raise ValueError("count must be positive")
    statuses = ("new", "triaged", "waiting", "resolved")
    return [
        Ticket(ticket_id=f"TICKET-{number:05d}", status=statuses[number % 4])
        for number in range(count)
    ]


def normalize_status(status: str) -> str:
    return status.strip().lower().replace(" ", "-")


def build_report(tickets: list[Ticket]) -> str:
    counts: dict[str, int] = {}
    for ticket in tickets:
        status = normalize_status(ticket.status)
        counts[status] = counts.get(status, 0) + 1
    return "\n".join(f"{status}: {count}" for status, count in sorted(counts.items()))


def profile_report(ticket_count: int) -> str:
    tickets = build_tickets(ticket_count)
    profiler = cProfile.Profile()
    profiler.enable()
    report = build_report(tickets)
    profiler.disable()

    stream = io.StringIO()
    stats = pstats.Stats(profiler, stream=stream)
    stats.strip_dirs().sort_stats(SortKey.CUMULATIVE).print_stats(8)
    return report + "\n\nPROFILE\n" + stream.getvalue()


def main() -> None:
    print(profile_report(3_000))


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Profiling the setup accidentally | Setup can hide the real target | Start profiling around the target call |
| Reading only the first row | One row may be a wrapper | Look at several rows |
| Treating profiler time as benchmark truth | Profilers add overhead | Use it to find direction |
| Profiling unbounded data | Learner machines may struggle | Keep examples small and safe |

## 💡 Reminder

Use `cProfile` to find where to look next, not to prove a final performance claim by itself.

## 🧼 Clean-Code Lens

- Wrap profiling in a helper function.
- Profile a named workload, not the entire script startup by default.
- Keep report generation separate from data generation.
- Keep sorting explicit with `pstats.SortKey`.
- Explain profiler overhead in comments or report text.

## 🧪 Practice Tasks

1. Change the sort key from cumulative time to internal time.
2. Reduce `print_stats(8)` to `print_stats(5)` and compare readability.
3. Add one intentionally repeated helper call and inspect whether it appears.
4. Write a note explaining why profiler output is not the same as a benchmark.

## ✅ Knowledge Check

1. What does `cProfile` collect?
2. What does `pstats.Stats` help you do?
3. Why should profiling be narrowed to the target workload?
4. What does cumulative time include?
5. Why does profiler overhead matter?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: SortKey.TIME, row count, repeated helper, overhead note
  WATCH: profiler rows show measured calls under this workload only
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: calls and time, sorting report, setup separation, callees, added overhead
END
```

## 🔗 Resources

- [Python 3.14 Standard Library: The Python Profilers](https://docs.python.org/3.14/library/profile.html)
- [Python 3.14 Standard Library: `pstats`](https://docs.python.org/3.14/library/profile.html#the-stats-class)
- [Python 3.14 Standard Library: `io`](https://docs.python.org/3.14/library/io.html)

## 🧭 Takeaways

- `cProfile` records function-level timing data.
- `pstats` makes profiler data readable.
- Cumulative time is useful for finding broad expensive paths.
- Profiling has overhead, so it guides investigation.
- Local bounded workloads keep examples safe and repeatable.

