# 05 - User Feedback, Errors, and Responsive Habits

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why desktop apps need visible feedback for success and failure.
- Write beginner-friendly error messages.
- Keep callbacks short so the interface remains responsive.
- Use `after()` for small scheduled UI updates.
- Identify work that should not run directly inside a GUI callback.

## 🧠 Layman Explanation

A desktop app should not leave the user guessing. If something works, say what happened. If something fails, say what the user can fix. If the app is busy, avoid making it look broken.

Responsiveness means the window keeps reacting to clicks, typing, resizing, and repainting. A callback that does too much work can block the event loop and make the app feel frozen.

> Mental model: the event loop is a receptionist. If one visitor monopolizes the desk, everyone else waits.

## 🌍 Why This Matters

Professional desktop tools often run close to files, reports, devices, exports, and internal workflows. A user might click a button that imports a CSV, writes a local report, or validates hundreds of rows. If the app freezes with no feedback, users may force-close it, click repeatedly, or assume the data is lost.

This month stays beginner-safe. We will not build background threads yet. The key habit is to keep callbacks short, give feedback immediately, and use testable functions for decisions.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Feedback label | Text that tells the user what happened | "Converted 21.5 C to 70.7 F" |
| Error message | Explanation of a problem | "Enter a number such as 21.5" |
| Responsive UI | Interface keeps reacting | Window can repaint and accept input |
| Blocking work | Work that holds the event loop too long | Large file scan inside a button callback |
| Scheduled callback | Callback run later by the event loop | Clear a status message after 2 seconds |

## 💻 Feedback Decisions As Plain Python

Keep feedback messages predictable by making helper functions.

```python
def success_message(action: str, detail: str) -> str:
    cleaned_action = action.strip()
    cleaned_detail = detail.strip()
    if not cleaned_action or not cleaned_detail:
        raise ValueError("Action and detail are required.")
    return f"{cleaned_action}: {cleaned_detail}"


def validation_message(field_name: str, example: str) -> str:
    cleaned_field = field_name.strip()
    cleaned_example = example.strip()
    if not cleaned_field or not cleaned_example:
        return "Check the highlighted field and try again."
    return f"Enter {cleaned_field} such as {cleaned_example}."


def demo() -> None:
    print(success_message("Converted", "21.5 C became 70.7 F"))
    print(validation_message("a Celsius value", "21.5"))


if __name__ == "__main__":
    demo()
```

## 🧪 Testing Feedback Helpers

```python
import unittest


def success_message(action: str, detail: str) -> str:
    cleaned_action = action.strip()
    cleaned_detail = detail.strip()
    if not cleaned_action or not cleaned_detail:
        raise ValueError("Action and detail are required.")
    return f"{cleaned_action}: {cleaned_detail}"


def validation_message(field_name: str, example: str) -> str:
    cleaned_field = field_name.strip()
    cleaned_example = example.strip()
    if not cleaned_field or not cleaned_example:
        return "Check the highlighted field and try again."
    return f"Enter {cleaned_field} such as {cleaned_example}."


class FeedbackTests(unittest.TestCase):
    def test_success_message_is_specific(self) -> None:
        self.assertEqual(
            success_message("Converted", "21.5 C became 70.7 F"),
            "Converted: 21.5 C became 70.7 F",
        )

    def test_success_message_requires_detail(self) -> None:
        with self.assertRaises(ValueError):
            success_message("Converted", " ")

    def test_validation_message_has_example(self) -> None:
        self.assertEqual(
            validation_message("a Celsius value", "21.5"),
            "Enter a Celsius value such as 21.5.",
        )


if __name__ == "__main__":
    unittest.main()
```

## 🪟 Scheduling A Small Status Reset

Tkinter's `after()` method schedules a callback to run later on the event loop. This is useful for short UI timing tasks, such as clearing a temporary status message. It is not a replacement for a real background-worker design, which comes later in the realm.

```python
import argparse
import tkinter as tk
from tkinter import ttk


def validation_message(field_name: str, example: str) -> str:
    cleaned_field = field_name.strip()
    cleaned_example = example.strip()
    if not cleaned_field or not cleaned_example:
        return "Check the highlighted field and try again."
    return f"Enter {cleaned_field} such as {cleaned_example}."


class FeedbackApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.status_text = tk.StringVar(value="Ready.")

        root.title("Feedback Practice")
        frame = ttk.Frame(root, padding=16)
        frame.grid(row=0, column=0, sticky="nsew")

        ttk.Label(frame, textvariable=self.status_text).grid(row=0, column=0, sticky="w")
        ttk.Button(frame, text="Show feedback", command=self.handle_feedback).grid(row=1, column=0)

    def handle_feedback(self) -> None:
        self.status_text.set(validation_message("a Celsius value", "21.5"))
        self.root.after(2000, self.clear_status)

    def clear_status(self) -> None:
        self.status_text.set("Ready.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true")
    args = parser.parse_args()

    if not args.show:
        print(validation_message("a Celsius value", "21.5"))
        return

    root = tk.Tk()
    FeedbackApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

| Mistake | User Experience | Better Habit |
|---|---|---|
| Silent success | User repeats the action unnecessarily | Show what happened |
| Vague failure | User cannot fix the input | Name the field and give an example |
| Long work inside callback | Window freezes | Keep callbacks short and plan background work later |
| Catching all exceptions and hiding them | Real bugs disappear | Catch expected errors specifically |
| Clearing feedback immediately | User cannot read it | Schedule a reasonable delay |

## 💡 Reminder

A responsive desktop app respects the user's attention. It answers quickly, explains clearly, and does not pretend long work is instant.

## 🧼 Clean-Code Lens

- Prefer clear status labels over mysterious console prints.
- Write messages from the user's point of view.
- Keep validation errors separate from programmer errors.
- Use `after()` for small scheduled UI updates.
- Defer threads, processes, and async patterns until the learner has the foundation to use them safely.

## 🧪 Practice Tasks

1. Write a helper that returns `"Saved: filename"` after validating a non-empty filename.
2. Test blank filenames and normal filenames.
3. Add a button that shows a temporary "Saved" message and clears it after two seconds.
4. Write a list of three actions that should not run directly inside a beginner callback.

## ✅ Knowledge Check

1. What does responsive mean in a desktop app?
2. Why should GUI error messages include a useful example?
3. What does `after()` schedule?
4. Why should long-running work avoid the event loop?
5. Why is catching `Exception` broadly a weak beginner habit?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: strip filename, require non-empty, format success message
END

TASK 2
BEGIN
  CONSIDER: normal value, blank value, expected ValueError
END

TASK 3
BEGIN
  CONSIDER: status StringVar, button callback, root.after, clear_status
END

TASK 4
BEGIN
  CONSIDER: large file scan, slow network call, big report generation
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: keeps reacting, actionable guidance, delayed callback, event loop freeze, hides bugs
END
```

## 🔗 Resources

- [Python 3.14 `tkinter` documentation: bindings and events](https://docs.python.org/3.14/library/tkinter.html#bindings-and-events)
- [Python 3.14 `tkinter` documentation: threading model](https://docs.python.org/3.14/library/tkinter.html#threading-model)
- [Python 3.14 built-in exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [TkDocs: Event loop](https://tkdocs.com/tutorial/eventloop.html)

## 🧭 Takeaways

- Desktop apps need visible feedback.
- Validation messages should help the user recover.
- GUI callbacks should be short.
- `after()` schedules small UI work through the event loop.
- Long-running tasks require careful designs taught later in the realm.
