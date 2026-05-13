# 04 - `itertools` and Bounded Streams

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Use `itertools.islice()` to take a safe preview from a stream.
- Use `itertools.batched()` to process rows in small groups.
- Explain why infinite or large iterators need explicit bounds.
- Keep streaming examples deterministic and testable.

## 🧠 Layman Explanation

`itertools` is a set of small conveyor-belt tools. Some tools take a few items, some group items into boxes, and some combine streams. They are powerful because they avoid making large temporary lists.

> Mental model: `itertools` helps shape a stream without dumping the whole stream onto the floor.

## 🌍 Why This Matters

Large logs, CSV exports, message batches, and generated test data often arrive as streams. A professional script should avoid reading everything just to preview ten rows or process a small batch. Bounded stream tools make the program more predictable.

Python 3.14 includes `itertools.batched()`, which groups an iterable into tuples of a chosen size.

## 📚 Concept Walkthrough

| Tool | Meaning | Safe Habit |
|---|---|---|
| `islice(iterable, n)` | Take up to `n` items | Use for previews and limits |
| `batched(iterable, n)` | Group into tuples of size `n` | Validate that `n` is positive |
| `chain()` | Read several iterables as one | Keep source order clear |
| Infinite iterators | Produce values forever | Always combine with a limit |

## 💻 Code Example

This example previews and batches fictional event IDs without creating a large temporary list.

```python
from __future__ import annotations

from collections.abc import Iterable, Iterator
from itertools import batched, islice


def iter_event_ids(prefix: str, count: int) -> Iterator[str]:
    if count < 0:
        raise ValueError("count must not be negative")
    cleaned_prefix = prefix.strip().upper()
    if not cleaned_prefix:
        raise ValueError("prefix must not be blank")
    for number in range(1, count + 1):
        yield f"{cleaned_prefix}-{number:04d}"


def preview_items(items: Iterable[str], limit: int) -> list[str]:
    if limit <= 0:
        raise ValueError("limit must be positive")
    return list(islice(items, limit))


def build_batch_labels(items: Iterable[str], batch_size: int) -> list[str]:
    if batch_size <= 0:
        raise ValueError("batch_size must be positive")
    labels: list[str] = []
    for batch_number, batch in enumerate(batched(items, batch_size), start=1):
        labels.append(f"batch {batch_number}: {len(batch)} items")
    return labels


def main() -> None:
    print(preview_items(iter_event_ids("evt", 1000), limit=3))
    print(build_batch_labels(iter_event_ids("job", 7), batch_size=3))


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Previewing with `list(stream)` | Loads the full stream | Use `islice()` |
| Passing zero as a batch size | Runtime error or unclear behavior | Validate positive sizes |
| Forgetting that `islice()` consumes items | Missing rows later | Use a fresh iterator for separate passes |
| Creating infinite streams without limits | Program never finishes | Pair infinite streams with bounds |

## 💡 Reminder

Streaming tools are safest when the code makes limits visible.

## 🧼 Clean-Code Lens

- Validate limits before using stream helpers.
- Keep previews small and purposeful.
- Name batch sizes after real constraints, such as upload size or report page size.
- Avoid sharing one iterator across unrelated consumers.
- Keep tests deterministic by using small finite streams.

## 🧪 Practice Tasks

1. Change the preview limit to five and predict the output.
2. Use a batch size of four for seven items and explain the final batch.
3. Add a function that returns only the first batch.
4. Explain why the example recreates `iter_event_ids()` for each operation.

## ✅ Knowledge Check

1. Why is `islice()` safer than `list()` for previews?
2. What does `batched()` return for the final partial batch?
3. Why should batch size be validated?
4. What does it mean that an iterator is consumed?
5. Why should infinite streams always have explicit limits?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: preview count, partial tuple, first batch, fresh iterator
  WATCH: do not accidentally consume data needed by a later step
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: bounded preview, smaller final group, positive size, one-pass stream, termination
END
```

## 🔗 Resources

- [Python 3.14 Standard Library: `itertools`](https://docs.python.org/3.14/library/itertools.html)
- [Python 3.14 Standard Library: `itertools.batched`](https://docs.python.org/3.14/library/itertools.html#itertools.batched)
- [Python 3.14 Tutorial: Looping Techniques](https://docs.python.org/3.14/tutorial/datastructures.html#looping-techniques)

## 🧭 Takeaways

- `itertools` helps shape streams lazily.
- `islice()` is a safer preview tool than loading everything.
- `batched()` groups work into bounded chunks.
- Iterators are consumed as they are read.
- Visible limits protect local machines and tests.

