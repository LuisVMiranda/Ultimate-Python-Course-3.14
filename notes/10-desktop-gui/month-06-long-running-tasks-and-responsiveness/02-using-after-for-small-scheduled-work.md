# 02 - Using `after()` for Small Scheduled Work

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what Tkinter `after()` does in everyday language.
- Use scheduled callbacks to process small pieces of work.
- Keep a window responsive during lightweight batch tasks.
- Separate task state from Tkinter widget code.
- Decide when `after()` is not enough.

## 🧠 Layman Explanation

`after()` is like putting a sticky note on the app's desk that says, "Run this function after a short delay." The app can finish the current event, redraw the window, respond to other events, and then come back to the scheduled function.

This is useful when the work can be split into small pieces. It is not a magic performance tool. If each piece is still slow, the app will still feel stuck.

> Mental model: `after()` schedules the next small turn; it does not make slow code fast.

## 🌍 Why This Matters

Many beginner GUI examples run a loop inside a button command. In real desktop tools, that pattern causes frozen progress labels and unresponsive buttons. `after()` gives learners a safe first step before introducing threads: process a few records, update status, then schedule the next slice.

This approach is best for lightweight local work such as formatting records, validating small lists, or updating a preview.

## 📚 Concept Walkthrough

| Tool | What It Does | Best Use |
|---|---|---|
| `root.after(milliseconds, callback)` | Schedules a callback later | Continue small work soon |
| Task state object | Remembers pending and processed items | Keeps callbacks short |
| Progress label | Shows visible feedback | Builds user trust |
| Stop flag | Lets the user cancel between chunks | Avoids forced shutdowns |
| Worker thread | Runs work outside the UI thread | Needed for truly slow work |

## 💻 Code Example: Scheduled Batch Model

The default path runs without a GUI. Use `--show` only when you want to inspect the window manually.

```python
import argparse
import tkinter as tk
from collections import deque
from dataclasses import dataclass, field
from tkinter import ttk


@dataclass
class ScheduledBatch:
    pending: deque[str]
    processed: list[str] = field(default_factory=list)
    cancelled: bool = False

    def step(self, limit: int) -> str:
        if limit < 1:
            raise ValueError("limit must be at least 1.")
        if self.cancelled:
            return "cancelled"
        for _ in range(limit):
            if not self.pending:
                return "done"
            item = self.pending.popleft()
            self.processed.append(item.strip().upper())
        return "running"

    def progress_text(self) -> str:
        total = len(self.pending) + len(self.processed)
        return f"{len(self.processed)} of {total} processed"


class ScheduledBatchApp:
    def __init__(self, root: tk.Tk, task: ScheduledBatch) -> None:
        self.root = root
        self.task = task
        self.status = tk.StringVar(value=task.progress_text())

        root.title("Scheduled Batch Demo")
        frame = ttk.Frame(root, padding=12)
        frame.grid(sticky="nsew")

        ttk.Label(frame, textvariable=self.status).grid(row=0, column=0, columnspan=3, sticky="w")
        ttk.Button(frame, text="Start", command=self.run_next_step).grid(row=1, column=0, padx=4)
        ttk.Button(frame, text="Cancel", command=self.cancel).grid(row=1, column=1, padx=4)
        ttk.Button(frame, text="Quit", command=root.destroy).grid(row=1, column=2, padx=4)

    def run_next_step(self) -> None:
        state = self.task.step(limit=2)
        self.status.set(f"{self.task.progress_text()} ({state})")
        if state == "running":
            self.root.after(100, self.run_next_step)

    def cancel(self) -> None:
        self.task.cancelled = True
        self.status.set(f"{self.task.progress_text()} (cancel requested)")


def build_sample_task() -> ScheduledBatch:
    return ScheduledBatch(deque(["alpha.csv", "beta.csv", "gamma.csv", "delta.csv", "epsilon.csv"]))


def run_demo() -> None:
    task = build_sample_task()
    while task.step(limit=2) == "running":
        print(task.progress_text())
    print(task.progress_text())
    print(task.processed)


def main() -> None:
    parser = argparse.ArgumentParser(description="Scheduled batch demo")
    parser.add_argument("--show", action="store_true", help="open the Tkinter demo")
    args = parser.parse_args()

    if not args.show:
        run_demo()
        return

    root = tk.Tk()
    ScheduledBatchApp(root, build_sample_task())
    root.mainloop()


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Calling the scheduled function immediately | Recursion or blocking still happens | Pass the function object to `after()` |
| Processing too much per step | UI still stutters | Keep each step small |
| Using `after()` for slow network or huge file work | The UI thread still does the work | Use a worker thread for slow blocking tasks |
| Hiding task state in widget text | Logic becomes hard to test | Use a state object |
| Cancelling only after all work ends | Cancel feels fake | Check the flag between chunks |

## 💡 Reminder

Use `after()` when the work can honestly be divided into quick turns.

## 🧼 Clean-Code Lens

- Keep `ScheduledBatch.step()` free of Tkinter imports.
- Let the app class translate task state into labels.
- Use small chunk sizes first, then tune with measurement.
- Make cancellation cooperative and visible.
- Keep demo data fictional and local.

## 🧪 Practice Tasks

1. Add a `failed` list to `ScheduledBatch`.
2. Make blank item names count as failures instead of processed records.
3. Add a progress percentage to `progress_text()`.
4. Change the GUI to disable Start after the task finishes.
5. Write a paragraph explaining why `after()` is not suitable for a slow database export.

## ✅ Knowledge Check

1. What does `after()` schedule?
2. Why should a scheduled callback still be short?
3. Where does the example store task state?
4. How does cancellation become responsive?
5. When should you consider a worker thread instead?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: dataclass field, validation branch, report text
END

TASK 2
BEGIN
  CONSIDER: strip, empty string, failed append
END

TASK 3
BEGIN
  CONSIDER: processed count, total count, zero-total guard
END

TASK 4
BEGIN
  CONSIDER: store start button reference, state disabled
END

TASK 5
BEGIN
  CONSIDER: blocking I/O, event loop, worker boundary
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: delayed callback, short turn, state object, chunk boundary, slow blocking work
END
```

## 🔗 Resources

- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [TkDocs: Event loop](https://tkdocs.com/tutorial/eventloop.html)

## 🧭 Takeaways

- `after()` lets Tkinter schedule future callbacks.
- It works well for small, quick slices of local work.
- Task state should be testable outside the window.
- Cancellation should be checked between chunks.
- Slow blocking work needs a stronger boundary than `after()`.
