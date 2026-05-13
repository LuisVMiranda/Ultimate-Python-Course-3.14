# 01 - Why Desktop Apps Freeze

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why a desktop window freezes during slow callbacks.
- Describe the role of the Tkinter event loop in plain language.
- Identify work that should be chunked, scheduled, or moved outside a callback.
- Measure small units of work with a monotonic clock.
- Design batch work so it can be paused between UI updates.

## 🧠 Layman Explanation

A desktop app is like a front desk with one clerk. The clerk answers button clicks, redraws the window, handles typing, and updates labels. If someone asks the clerk to sort a huge stack of papers before helping anyone else, the whole front desk appears frozen.

In Tkinter, that clerk is the event loop. A callback should be short because the app can only respond to the next event after the current callback returns.

> Mental model: a responsive app gives the event loop frequent chances to breathe.

## 🌍 Why This Matters

Small internal tools often process files, clean rows, resize images, generate reports, or validate records. Those actions may be useful, but if they run directly inside a button command, the user cannot cancel, resize, type, or see progress until the work ends.

Professional desktop code treats responsiveness as part of correctness. A tool that silently freezes teaches users not to trust it, even if the final output is technically correct.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Desktop Habit |
|---|---|---|
| Event loop | The app's turn-taking system | Keep callbacks short |
| Callback | Function called by a click, timer, or key press | Do one clear action |
| Blocking work | Work that keeps Python busy for too long | Split or move it |
| Chunk | A small group of items processed together | Process a few records, then yield |
| Monotonic clock | Timer safe for elapsed-time measurement | Use `time.monotonic()` for budgets |

## 💻 Code Example: Planning Bounded Work

This example does not open a window. It shows the core idea behind responsive batch work: process a bounded slice, report progress, and leave the remaining work for the next turn.

```python
from collections import deque
from dataclasses import dataclass
from time import monotonic


@dataclass(frozen=True)
class WorkItem:
    name: str
    size: int


@dataclass(frozen=True)
class ChunkReport:
    processed: tuple[str, ...]
    remaining: int
    elapsed_seconds: float


def process_one(item: WorkItem) -> str:
    if item.size < 0:
        raise ValueError("Work item size cannot be negative.")
    score = item.size * 2
    return f"{item.name}: score={score}"


def process_chunk(items: deque[WorkItem], max_items: int) -> ChunkReport:
    if max_items < 1:
        raise ValueError("max_items must be at least 1.")

    started = monotonic()
    processed: list[str] = []

    while items and len(processed) < max_items:
        processed.append(process_one(items.popleft()))

    return ChunkReport(
        processed=tuple(processed),
        remaining=len(items),
        elapsed_seconds=monotonic() - started,
    )


def demo() -> None:
    queue = deque(
        [
            WorkItem("fictional-report-a.csv", 12),
            WorkItem("fictional-report-b.csv", 8),
            WorkItem("fictional-report-c.csv", 5),
        ]
    )
    first_turn = process_chunk(queue, max_items=2)
    print(first_turn)
    second_turn = process_chunk(queue, max_items=2)
    print(second_turn)


if __name__ == "__main__":
    demo()
```

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Doing all work in a button command | The window cannot repaint or respond | Process small chunks or use a worker |
| Using wall-clock time for elapsed budgets | System clock changes can confuse timing | Use `time.monotonic()` |
| Updating widgets from deep business logic | Hard to test and easy to freeze | Return progress data |
| Hiding failures until the end | Users cannot tell what happened | Report progress and errors as work proceeds |
| Processing real private files in examples | Privacy risk | Use fictional local data |

## 💡 Reminder

If a callback might take long enough for a user to wonder whether the app crashed, redesign it.

## 🧼 Clean-Code Lens

- Keep processing functions independent from widgets.
- Return progress data instead of printing from every helper.
- Validate input before starting a batch.
- Use small records and explicit result objects.
- Plan how the user can stop or recover before adding polish.

## 🧪 Practice Tasks

1. Add an `estimated_seconds` field to `WorkItem`.
2. Modify `process_chunk()` to stop after either `max_items` or a time budget.
3. Add a report field for failed item names.
4. Write a short note explaining when chunking is enough and when a worker thread is better.
5. Create a fictional list of file-cleanup tasks without using real personal paths.

## ✅ Knowledge Check

1. Why can a long button callback make a Tkinter app appear frozen?
2. What does `time.monotonic()` help measure?
3. Why should batch logic return data instead of directly updating widgets?
4. What is one sign that chunking may not be enough?
5. Why should examples avoid real private filenames?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: dataclass field, non-negative validation, display only
END

TASK 2
BEGIN
  CONSIDER: monotonic start, elapsed budget, max_items guard
END

TASK 3
BEGIN
  CONSIDER: try/except around process_one, failed tuple
END

TASK 4
BEGIN
  CONSIDER: short CPU-light chunks vs slow I/O or expensive work
END

TASK 5
BEGIN
  CONSIDER: fictional names, no customer data, no home directory paths
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: event loop, elapsed time, testable boundary, slow I/O, privacy
END
```

## 🔗 Resources

- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [Python 3.14 `time` documentation](https://docs.python.org/3.14/library/time.html)
- [Python 3.14 `collections` documentation](https://docs.python.org/3.14/library/collections.html)
- [TkDocs: Event loop](https://tkdocs.com/tutorial/eventloop.html)

## 🧭 Takeaways

- Tkinter apps stay responsive when callbacks return quickly.
- Long work should be split, scheduled, or moved outside the callback.
- `time.monotonic()` is the right tool for elapsed-time budgets.
- Progress data should be testable without a GUI.
- Responsiveness is a professional quality requirement, not decoration.
