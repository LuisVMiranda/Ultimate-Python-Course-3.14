# 01 - Choosing Collections by Workload

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Match common data tasks to Python collections.
- Explain why the "best" collection depends on the operation.
- Build a small summary using `list`, `set`, and `dict` together.
- Avoid performance fixes that damage readability or correctness.

## 🧠 Layman Explanation

A collection is a container. You would not use a backpack, filing cabinet, checkout scanner, and waiting line for the same job. Python collections work the same way: a `list` keeps order, a `set` checks membership, a `dict` connects keys to values, and specialized collections solve more specific problems.

> Mental model: choose the container that makes the common action simple.

## 🌍 Why This Matters

Real programs move records around: tickets, files, users, jobs, products, events, and test results. If you use a list for every task, your code may work but perform unnecessary scans. If you use a set everywhere, you may lose order or duplicate information that humans need.

Professional performance begins with the shape of the data and the operation you repeat most often.

## 📚 Concept Walkthrough

| Workload | Good Candidate | Reason |
|---|---|---|
| Preserve arrival order | `list` | Keeps sequence and duplicates |
| Remove duplicates or check membership | `set` | Designed for membership checks |
| Look up details by ID | `dict` | Maps stable keys to values |
| Count repeated labels | `collections.Counter` | Communicates counting intent |
| Process a queue from both ends | `collections.deque` | Efficient appends and pops at both ends |

## 💻 Code Example

This example summarizes fictional support events. It preserves the original rows for display, uses a set to track known owners, and uses a dictionary for status counts.

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SupportEvent:
    event_id: str
    owner: str
    status: str


def normalize_label(value: str) -> str:
    cleaned = value.strip().lower().replace(" ", "-")
    if not cleaned:
        raise ValueError("labels must not be blank")
    return cleaned


def summarize_events(events: list[SupportEvent], known_owners: set[str]) -> dict[str, object]:
    if not events:
        raise ValueError("at least one event is required")

    normalized_owners = {normalize_label(owner) for owner in known_owners}
    status_counts: dict[str, int] = {}
    unknown_owner_ids: list[str] = []

    for event in events:
        owner = normalize_label(event.owner)
        status = normalize_label(event.status)
        status_counts[status] = status_counts.get(status, 0) + 1
        if owner not in normalized_owners:
            unknown_owner_ids.append(event.event_id)

    return {
        "event_count": len(events),
        "status_counts": status_counts,
        "unknown_owner_ids": unknown_owner_ids,
    }


def main() -> None:
    events = [
        SupportEvent("EVT-001", "Ari", "Open"),
        SupportEvent("EVT-002", "Bea", "Waiting"),
        SupportEvent("EVT-003", "Unknown User", "Open"),
    ]
    summary = summarize_events(events, {"ari", "bea"})
    print(summary)


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Using a list for repeated membership checks | Avoidable scans | Build a set once |
| Replacing ordered output with a set | Lost ordering and duplicates | Keep a list when order matters |
| Hiding all data in globals | Hard tests and surprising state | Pass collections into functions |
| Optimizing before understanding the workload | Wrong tradeoff | Name the common operation first |

## 💡 Reminder

Performance is not only about speed. Correct collection choice can make the code clearer, safer, and easier to test.

## 🧼 Clean-Code Lens

- Normalize data at the boundary before comparing it.
- Keep collection-building outside the tight loop when possible.
- Use result names that explain the business meaning, not only the type.
- Keep raw private data out of examples and reports.
- Prefer obvious collection choices before clever custom structures.

## 🧪 Practice Tasks

1. Add an `"escalated"` event and confirm the status count changes.
2. Change `known_owners` to include `"Unknown User"` and explain the result.
3. Add validation that rejects duplicate event IDs.
4. Write a short note explaining why the output still uses a list for unknown owner IDs.

## ✅ Knowledge Check

1. Which collection is best for preserving event order?
2. Why does a set help with repeated owner checks?
3. What operation makes a dictionary useful in this example?
4. Why is normalization part of correctness?
5. What information could be lost by converting every collection to a set?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: status count, normalized owner, duplicate IDs, order-sensitive output
  WATCH: keep validation separate from display formatting
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: list order, set membership, key lookup, comparable labels, duplicates
END
```

## 🔗 Resources

- [Python 3.14 Standard Library: Built-in Types](https://docs.python.org/3.14/library/stdtypes.html)
- [Python 3.14 Tutorial: Data Structures](https://docs.python.org/3.14/tutorial/datastructures.html)
- [Python 3.14 Standard Library: `collections`](https://docs.python.org/3.14/library/collections.html)

## 🧭 Takeaways

- Choose collections by workload, not habit.
- Lists preserve order and duplicates.
- Sets make repeated membership checks clearer.
- Dictionaries connect stable keys to related values.
- Good performance choices should also improve readability.

