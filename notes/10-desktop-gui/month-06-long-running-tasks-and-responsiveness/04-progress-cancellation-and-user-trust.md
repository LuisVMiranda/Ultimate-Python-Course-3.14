# 04 - Progress, Cancellation, and User Trust

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why progress feedback changes how users experience slow work.
- Design status messages that are honest and privacy-aware.
- Use a cooperative cancellation flag.
- Preserve a useful partial result report.
- Avoid claiming cancellation can stop every operation instantly.

## 🧠 Layman Explanation

When an app says nothing during a long task, users have to guess. They may click again, close the app, or assume their data is lost. Progress feedback is the app saying, "I am still working, here is where I am, and here is what you can do."

Cancellation is similar. A good Cancel button does not yank the floor out from under the code. It asks the task to stop at the next safe checkpoint.

> Mental model: progress earns patience; honest cancellation earns trust.

## 🌍 Why This Matters

Batch tools often touch important local files. If cancellation leaves users unsure about what was completed, they cannot safely rerun the tool. Professional apps record enough information to explain partial work without exposing sensitive content.

This lesson keeps examples fictional and local. Real workplace tools should also consider audit logs, data classification, retention, and recovery policies.

## 📚 Concept Walkthrough

| Feature | User Question It Answers | Engineering Boundary |
|---|---|---|
| Progress count | "How far along is it?" | Completed vs total |
| Current item label | "What is it doing now?" | Use safe display names |
| Cancel request | "Can I stop this?" | Cooperative flag |
| Partial report | "What finished before stop?" | Structured summary |
| Error status | "What failed?" | User-safe detail |

## 💻 Code Example: Cooperative Cancellation

This example models the cancellation policy without a GUI.

```python
from dataclasses import dataclass, field
from threading import Event


@dataclass(frozen=True)
class BatchItem:
    label: str
    units: int


@dataclass
class BatchProgress:
    completed_labels: list[str] = field(default_factory=list)
    failed_labels: list[str] = field(default_factory=list)
    cancelled: bool = False

    def summary(self, total: int) -> str:
        status = "cancelled" if self.cancelled else "finished"
        return f"{status}: {len(self.completed_labels)} completed, {len(self.failed_labels)} failed, {total} total"


def process_item(item: BatchItem) -> str:
    if not item.label.strip():
        raise ValueError("Item label cannot be blank.")
    if item.units < 1:
        raise ValueError("Item units must be positive.")
    return item.label.strip()


def run_batch(items: list[BatchItem], cancel_event: Event, cancel_after: int | None = None) -> BatchProgress:
    progress = BatchProgress()
    for index, item in enumerate(items):
        if cancel_event.is_set():
            progress.cancelled = True
            break
        try:
            progress.completed_labels.append(process_item(item))
        except ValueError:
            progress.failed_labels.append(item.label or "<blank>")
        if cancel_after is not None and index + 1 >= cancel_after:
            cancel_event.set()
    return progress


def demo() -> None:
    items = [
        BatchItem("fictional-invoices.csv", 3),
        BatchItem("fictional-inventory.csv", 2),
        BatchItem("fictional-support.csv", 1),
    ]
    cancel_event = Event()
    progress = run_batch(items, cancel_event, cancel_after=2)
    print(progress.summary(total=len(items)))
    print(progress.completed_labels)


if __name__ == "__main__":
    demo()
```

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Reporting "almost done" without counts | Users cannot trust the status | Show completed and total |
| Cancelling in the middle of unsafe writes | Partial files can be corrupted | Stop only at safe checkpoints |
| Hiding partial results | Rerun decisions become guesswork | Summarize completed and failed work |
| Showing full private paths in status | Privacy leak on screen or screenshots | Show safe labels |
| Treating Cancel as instant | False promise | Say "cancel requested" until stopped |

## 💡 Reminder

Cancellation should be cooperative, visible, and honest about what already happened.

## 🧼 Clean-Code Lens

- Keep progress state structured.
- Use `threading.Event` for a simple cooperative stop signal.
- Check cancellation before starting the next safe unit.
- Report partial results without exposing sensitive data.
- Keep errors separate from cancellation.

## 🧪 Practice Tasks

1. Add a `skipped_labels` field for items intentionally ignored.
2. Modify `summary()` to include skipped counts.
3. Add a `safe_display_label()` helper that removes folder paths.
4. Write a policy note explaining when cancellation is unsafe during file writes.
5. Add tests for cancellation before the first item and after all items.

## ✅ Knowledge Check

1. Why should progress include completed and total counts?
2. What does `threading.Event` represent in this lesson?
3. Why is cancellation usually cooperative rather than instant?
4. What should a partial report help the user decide?
5. Why should status text avoid full private paths?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: dataclass list, skip rule, summary count
END

TASK 2
BEGIN
  CONSIDER: formatted string, completed/failed/skipped
END

TASK 3
BEGIN
  CONSIDER: pathlib.Path(name), blank fallback, privacy
END

TASK 4
BEGIN
  CONSIDER: atomic writes, replace step, safe checkpoints
END

TASK 5
BEGIN
  CONSIDER: Event set before loop, cancel_after beyond length
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: trust, stop signal, safe checkpoint, rerun plan, privacy
END
```

## 🔗 Resources

- [Python 3.14 `threading` documentation](https://docs.python.org/3.14/library/threading.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [TkDocs: Event loop](https://tkdocs.com/tutorial/eventloop.html)

## 🧭 Takeaways

- Progress feedback is part of user trust.
- Cancellation should be checked at safe points.
- Partial results should be understandable.
- Status messages should be useful without leaking private details.
- A good batch tool makes reruns safe to reason about.
