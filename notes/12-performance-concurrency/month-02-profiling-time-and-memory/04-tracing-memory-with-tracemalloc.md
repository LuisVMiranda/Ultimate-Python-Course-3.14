# 04 - Tracing Memory With tracemalloc

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use `tracemalloc` to trace Python memory allocations.
- Take snapshots before and after a workload.
- Compare allocation differences by line number.
- Explain what `tracemalloc` does and does not measure.

## 🧠 Layman Explanation

Memory profiling asks, "Where did this program create objects?" `tracemalloc` records Python allocation traces so you can see which lines are responsible for memory growth during a workload.

It is not a magic total memory meter for your whole computer. It focuses on memory blocks allocated by Python.

> Mental model: `tracemalloc` shows where Python objects were allocated, not every byte used by the operating system.

## 🌍 Why This Matters

Memory problems are common in data processing, web services, and automation. A script that works for 1,000 rows may crash or slow down when it builds a giant list for 1,000,000 rows.

Tracing allocations helps you spot when code stores too much at once, keeps temporary data too long, or builds duplicate structures.

## 📚 Concept Walkthrough

| Tool | Meaning | Practical Use |
|---|---|---|
| `tracemalloc.start()` | Starts tracing Python allocations | Call before the workload |
| `take_snapshot()` | Captures current allocation state | Compare before and after |
| `compare_to()` | Shows differences between snapshots | Find lines with growth |
| `get_traced_memory()` | Returns current and peak traced memory | Report peak during workload |

## 💻 Code Example

This example traces allocations while building a local status index.

```python
from __future__ import annotations

import tracemalloc
from dataclasses import dataclass


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    status: str
    owner: str


def build_tickets(count: int) -> list[Ticket]:
    if count <= 0:
        raise ValueError("count must be positive")
    statuses = ("new", "triaged", "waiting", "resolved")
    return [
        Ticket(
            ticket_id=f"TICKET-{number:05d}",
            status=statuses[number % len(statuses)],
            owner=f"agent-{number % 5}",
        )
        for number in range(count)
    ]


def build_status_index(tickets: list[Ticket]) -> dict[str, list[str]]:
    index: dict[str, list[str]] = {}
    for ticket in tickets:
        index.setdefault(ticket.status, []).append(ticket.ticket_id)
    return index


def trace_status_index(ticket_count: int) -> str:
    tracemalloc.start()
    before = tracemalloc.take_snapshot()
    tickets = build_tickets(ticket_count)
    index = build_status_index(tickets)
    current, peak = tracemalloc.get_traced_memory()
    after = tracemalloc.take_snapshot()
    tracemalloc.stop()

    differences = after.compare_to(before, "lineno")
    top_lines = [str(stat) for stat in differences[:3]]
    return "\n".join(
        [
            f"tickets={len(tickets)}",
            f"statuses={sorted(index)}",
            f"current_traced_bytes={current}",
            f"peak_traced_bytes={peak}",
            "Top allocation differences:",
            *top_lines,
        ]
    )


def main() -> None:
    print(trace_status_index(2_000))


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Starting tracing after the workload | Misses important allocations | Start before the target |
| Treating traced memory as total RAM | `tracemalloc` has a specific scope | Explain traced Python allocations |
| Keeping snapshots forever | Snapshots themselves need memory | Use small examples and discard results |
| Ignoring peak memory | Current memory may drop later | Report current and peak when useful |

## 💡 Reminder

Memory evidence is strongest when the workload is named and the traced-memory limit is stated.

## 🧼 Clean-Code Lens

- Keep allocation-heavy builders easy to inspect.
- Use bounded fixture sizes in lessons.
- Report bytes with clear labels.
- Stop tracing after the measured workload.
- Do not include private file paths or data values in public reports.

## 🧪 Practice Tasks

1. Change the workload to `4_000` tickets and compare peak traced bytes.
2. Replace the list of ticket IDs with a count per status and compare behavior.
3. Add a line to the report explaining that traced memory is Python allocation data.
4. Write one refactor idea based on the allocation pattern.

## ✅ Knowledge Check

1. What does `tracemalloc` trace?
2. Why should tracing start before the workload?
3. What is a snapshot?
4. Why can peak traced memory be useful?
5. Why should memory reports avoid private data?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: larger bounded count, count instead of list, scope note, refactor idea
  WATCH: traced Python allocations are not identical to total process memory
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: Python allocations, start early, captured state, high-water mark, privacy
END
```

## 🔗 Resources

- [Python 3.14 Standard Library: `tracemalloc`](https://docs.python.org/3.14/library/tracemalloc.html)
- [Python 3.14 Standard Library: `sys.getsizeof`](https://docs.python.org/3.14/library/sys.html#sys.getsizeof)
- [Python 3.14 Standard Library: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- `tracemalloc` traces Python memory allocations.
- Snapshots let you compare before and after a workload.
- Current and peak traced memory answer different questions.
- Memory reports need scope and limits.
- Smaller data structures often beat late cleanup.

