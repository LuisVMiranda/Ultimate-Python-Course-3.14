# 03 - Generator Functions and Lazy Pipelines

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain generator functions in everyday language.
- Build a small lazy pipeline with `yield`.
- Separate reading, filtering, transformation, and reporting.
- Identify when laziness saves memory and when it can surprise you.

## 🧠 Layman Explanation

A normal list is like printing every page before you start reading. A generator is like reading one page at a time from a stack. You only hold the current page, so you can work with large inputs without keeping everything in memory.

> Mental model: a generator hands you the next value only when you ask for it.

## 🌍 Why This Matters

Streaming pipelines appear in CSV processing, log review, ETL scripts, monitoring tools, and batch jobs. A beginner may write `rows = list(...)` because it feels simple. That is fine for small data, but professional scripts often need to process files that are bigger than expected.

Generators help you keep memory bounded while still writing readable code.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| `yield` | Produce one value and pause | Build a reusable stream |
| Iterator | Object that provides next values | Loop without storing everything |
| Lazy pipeline | Steps run as values flow through | Filter and transform row by row |
| Single pass | A generator is consumed as it is read | Recreate it if you need another pass |

## 💻 Code Example

This example builds a lazy pipeline for fictional support-event dictionaries.

```python
from __future__ import annotations

from collections.abc import Iterable, Iterator


def normalize_status(status: str) -> str:
    cleaned = status.strip().lower()
    if cleaned not in {"open", "waiting", "resolved"}:
        raise ValueError(f"unsupported status: {status!r}")
    return cleaned


def iter_valid_events(rows: Iterable[dict[str, str]]) -> Iterator[dict[str, str]]:
    for row in rows:
        event_id = row.get("event_id", "").strip()
        status = normalize_status(row.get("status", ""))
        if not event_id:
            continue
        yield {"event_id": event_id, "status": status}


def iter_open_event_ids(events: Iterable[dict[str, str]]) -> Iterator[str]:
    for event in events:
        if event["status"] == "open":
            yield event["event_id"]


def first_open_ids(rows: Iterable[dict[str, str]], limit: int) -> list[str]:
    if limit <= 0:
        raise ValueError("limit must be positive")

    results: list[str] = []
    for event_id in iter_open_event_ids(iter_valid_events(rows)):
        results.append(event_id)
        if len(results) == limit:
            break
    return results


def main() -> None:
    rows = [
        {"event_id": "EVT-1", "status": "open"},
        {"event_id": "EVT-2", "status": "waiting"},
        {"event_id": "EVT-3", "status": "open"},
    ]
    print(first_open_ids(rows, limit=2))


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Calling `list()` too early | Loads everything into memory | Keep values lazy until output |
| Reusing a consumed generator | Empty second pass | Recreate the generator |
| Hiding validation inside many layers | Hard debugging | Validate near the boundary |
| Letting one bad row crash all reporting | Poor resilience | Decide whether to reject, skip, or collect errors |

## 💡 Reminder

Lazy code still needs clear boundaries. Streaming does not remove the need for validation and tests.

## 🧼 Clean-Code Lens

- Give each generator one responsibility.
- Use `Iterable` for inputs and `Iterator` for generator outputs in type hints.
- Convert to a list only when the final output needs a list.
- Keep limits explicit so demos cannot run forever.
- Document whether bad rows are skipped or rejected.

## 🧪 Practice Tasks

1. Add `"escalated"` as a supported status.
2. Change the pipeline to collect waiting event IDs.
3. Add an error counter instead of failing on unsupported statuses.
4. Explain why `first_open_ids()` returns a list even though the pipeline is lazy.

## ✅ Knowledge Check

1. What does `yield` do in a generator function?
2. Why can a generator reduce memory use?
3. What happens when you iterate over the same generator a second time?
4. Why does the example delay list creation until the end?
5. Why should streaming code still validate input rows?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: allowed statuses, filter condition, error policy, output boundary
  WATCH: avoid loading all rows just to filter a few
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: pause and produce, one value at a time, consumed iterator, final output, boundary safety
END
```

## 🔗 Resources

- [Python 3.14 Tutorial: Generators](https://docs.python.org/3.14/tutorial/classes.html#generators)
- [Python 3.14 Language Reference: The `yield` Statement](https://docs.python.org/3.14/reference/simple_stmts.html#the-yield-statement)
- [Python 3.14 Standard Library: `collections.abc`](https://docs.python.org/3.14/library/collections.abc.html)

## 🧭 Takeaways

- Generators produce values on demand.
- Lazy pipelines can reduce memory pressure.
- A generator is usually a one-pass stream.
- Validation remains important in streaming code.
- Convert to concrete collections at clear output boundaries.

