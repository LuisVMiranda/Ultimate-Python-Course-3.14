# 05 - Testing Responsive Task Logic

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test batch-processing logic without opening a desktop window.
- Verify progress, errors, and cancellation behavior.
- Use fake workers and deterministic inputs.
- Avoid tests that depend on timing luck.
- Keep GUI-adjacent behavior modular and inspectable.

## 🧠 Layman Explanation

Testing a responsive app does not mean clicking every button by hand for every small change. Most of the risky behavior lives in normal Python: task planning, progress messages, cancellation decisions, and error handling.

Manual GUI testing still matters, but automated tests should cover the core rules so regressions are caught quickly.

> Mental model: test the engine every time; inspect the dashboard when the workflow changes.

## 🌍 Why This Matters

Desktop bugs are expensive when users run tools on real local files. A broken cancel path, duplicate processing, or misleading progress report can cause confusion even when the window looks fine.

Window-free tests are faster, more reliable in CI, and easier to run in locked-down environments where GUI windows may not be available.

## 📚 Concept Walkthrough

| Test Target | What To Verify | Why It Matters |
|---|---|---|
| Processing function | Good input, bad input, edge cases | Correctness |
| Progress message | Counts and status | User trust |
| Cancellation | Stops at safe checkpoint | Control |
| Queue draining | Messages are consumed safely | Thread boundary |
| Capstone entry point | `--test` does not open a window | Automation safety |

## 💻 Code Example: Tests for Task Logic

This file can be run directly. It does not create a Tkinter window.

```python
import unittest
from dataclasses import dataclass
from queue import Empty, Queue
from threading import Event


@dataclass(frozen=True)
class TaskMessage:
    kind: str
    detail: str
    completed: int
    total: int


def normalize_task_name(name: str) -> str:
    cleaned = name.strip()
    if not cleaned:
        raise ValueError("Task name cannot be blank.")
    return cleaned.casefold().replace(" ", "-")


def build_progress_message(name: str, completed: int, total: int) -> TaskMessage:
    if completed < 0 or total < 0 or completed > total:
        raise ValueError("Invalid progress counts.")
    return TaskMessage("progress", normalize_task_name(name), completed, total)


def run_until_cancelled(names: list[str], cancel_event: Event, messages: Queue[TaskMessage]) -> None:
    total = len(names)
    completed = 0
    for name in names:
        if cancel_event.is_set():
            messages.put(TaskMessage("cancelled", "Cancel acknowledged.", completed, total))
            return
        completed += 1
        messages.put(build_progress_message(name, completed, total))
    messages.put(TaskMessage("done", "Complete.", completed, total))


def drain(messages: Queue[TaskMessage]) -> list[TaskMessage]:
    result: list[TaskMessage] = []
    while True:
        try:
            result.append(messages.get_nowait())
        except Empty:
            return result


class ResponsiveTaskTests(unittest.TestCase):
    def test_normalize_task_name(self) -> None:
        self.assertEqual(normalize_task_name(" Daily Report "), "daily-report")

    def test_blank_task_name_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            normalize_task_name("   ")

    def test_progress_counts_are_validated(self) -> None:
        with self.assertRaises(ValueError):
            build_progress_message("demo", completed=3, total=2)

    def test_batch_sends_done_message(self) -> None:
        messages: Queue[TaskMessage] = Queue()
        run_until_cancelled(["A", "B"], Event(), messages)
        drained = drain(messages)
        self.assertEqual(drained[-1].kind, "done")
        self.assertEqual(drained[-1].completed, 2)

    def test_batch_can_cancel_before_work(self) -> None:
        messages: Queue[TaskMessage] = Queue()
        cancel_event = Event()
        cancel_event.set()
        run_until_cancelled(["A", "B"], cancel_event, messages)
        drained = drain(messages)
        self.assertEqual(drained[0].kind, "cancelled")
        self.assertEqual(drained[0].completed, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
```

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Testing only by clicking | Slow and inconsistent | Test core functions directly |
| Sleeping in tests to "wait enough" | Timing luck | Use deterministic fake inputs |
| Ignoring error messages | Failures become silent | Assert error/cancel/done messages |
| Building tests around private files | Privacy and environment fragility | Use fictional in-memory data |
| Opening a GUI in automated tests | CI or sandbox failures | Gate GUI behind `--show` |

## 💡 Reminder

If a rule can be tested without a window, test it without a window.

## 🧼 Clean-Code Lens

- Keep message creation in pure functions.
- Keep cancellation checks deterministic.
- Use `unittest` assertions that describe the behavior.
- Avoid timing-dependent sleeps in tests.
- Keep GUI smoke checks separate from logic tests.

## 🧪 Practice Tasks

1. Add an `error` message test for a blank task inside `run_until_cancelled()`.
2. Add a `skipped` behavior for names beginning with `#`.
3. Add a test that drains an empty queue.
4. Write a manual GUI checklist for Start, Cancel, and Quit.
5. Explain why `--test` should not open a window in this course.

## ✅ Knowledge Check

1. Which parts of responsive task behavior can be tested without Tkinter?
2. Why are sleeps fragile in tests?
3. What does the final `done` message prove?
4. Why should GUI launch be explicit?
5. What is the difference between automated logic tests and manual GUI checks?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: try/except around normalization, TaskMessage kind error
END

TASK 2
BEGIN
  CONSIDER: startswith("#"), skipped message, count policy
END

TASK 3
BEGIN
  CONSIDER: Queue(), drain(), empty list
END

TASK 4
BEGIN
  CONSIDER: --show, start, cancel before done, close behavior
END

TASK 5
BEGIN
  CONSIDER: CI, headless machines, deterministic verification
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: processing/progress/cancel/messages, timing luck, completion sentinel, explicit GUI, complementary testing
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `queue` documentation](https://docs.python.org/3.14/library/queue.html)
- [Python 3.14 `threading` documentation](https://docs.python.org/3.14/library/threading.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Responsive GUI behavior has testable non-GUI rules.
- Progress and cancellation should be asserted, not guessed.
- Timing-based tests are brittle.
- GUI windows should not open during automated checks.
- Manual inspection still matters for layout and feel.
