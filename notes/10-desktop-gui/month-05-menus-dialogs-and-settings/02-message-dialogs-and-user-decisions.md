# 02 - Message Dialogs and User Decisions

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain when a desktop app should show a message dialog.
- Separate dialog display from the decision policy behind it.
- Model yes, no, and cancel outcomes clearly.
- Avoid overusing popups for normal workflow feedback.
- Keep confirmation logic testable without opening a window.

## 🧠 Layman Explanation

A message dialog is the app tapping the user on the shoulder. Sometimes that is useful: "This file has unsaved changes. Save before closing?" Sometimes it is annoying: "You clicked a button." Good desktop apps use dialogs for decisions that matter.

The dialog asks the question. Your code still needs a clear policy for what each answer means.

> Mental model: a popup collects a choice; a decision function decides what the app should do with that choice.

## 🌍 Why This Matters

Real desktop tools handle unsaved changes, failed file loads, validation errors, and destructive actions. If the app closes without asking, users lose work. If the app asks too often, users stop reading.

Professional GUI code treats dialogs as workflow boundaries. It asks only when the answer changes what the app will do.

## 📚 Concept Walkthrough

| Dialog Type | Typical Use | Clean-Code Boundary |
|---|---|---|
| Info | Operation succeeded | Use sparingly; status bars are often better |
| Warning | Risky but recoverable situation | Explain the risk in plain language |
| Error | Operation failed | Show a user-safe message, log details elsewhere |
| Confirmation | User must choose | Convert result into a named app action |
| Cancel path | User backs out | Leave state unchanged |

## 💻 Code Example

Save this as `dialog_decision_demo.py`.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class CloseDecision:
    has_unsaved_changes: bool
    user_answer: bool | None


def decide_close_action(decision: CloseDecision) -> str:
    if not decision.has_unsaved_changes:
        return "close"
    if decision.user_answer is True:
        return "save_then_close"
    if decision.user_answer is False:
        return "close_without_saving"
    return "cancel"


def describe_action(action: str) -> str:
    labels = {
        "close": "Close the window.",
        "save_then_close": "Save the document, then close.",
        "close_without_saving": "Close and discard unsaved edits.",
        "cancel": "Keep the window open.",
    }
    try:
        return labels[action]
    except KeyError as exc:
        raise ValueError(f"Unknown close action: {action}") from exc


def main() -> None:
    examples = [
        CloseDecision(False, None),
        CloseDecision(True, True),
        CloseDecision(True, False),
        CloseDecision(True, None),
    ]
    for example in examples:
        action = decide_close_action(example)
        print(f"{example} -> {describe_action(action)}")


if __name__ == "__main__":
    main()
```

In a Tkinter app, `messagebox.askyesnocancel()` can return `True`, `False`, or `None`. This example handles those outcomes without opening a dialog, which makes the policy easy to test.

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Treating Cancel like No | User loses the chance to back out | Give Cancel its own branch |
| Showing popups for every small success | Users ignore dialogs | Use status text for routine feedback |
| Displaying raw exception text | Confusing or sensitive details leak | Show safe summaries and log details separately |
| Hiding state changes inside dialog code | Hard to test | Convert dialog result into a named action |
| Asking vague questions | User guesses wrong | Make the consequence visible |

## 💡 Reminder

Every dialog should answer one workflow question. If the answer does not change the program's behavior, a status label may be better.

## 🧼 Clean-Code Lens

- Keep dialog text short and specific.
- Keep decision functions free of widgets.
- Keep destructive paths explicit.
- Keep Cancel as a safe no-change path.
- Keep sensitive internal details out of user-facing messages.

## 🧪 Practice Tasks

1. Add a `delete_record` decision with `delete`, `cancel`, and `blocked` outcomes.
2. Write a decision rule for "reload file with unsaved changes."
3. Replace a routine success popup with status text in a small app design.
4. Draft a user-safe error message for a missing settings file.
5. Explain which exception details should not appear in a public dialog.

## ✅ Knowledge Check

1. Why is Cancel different from No?
2. Why should dialog decisions be testable without Tkinter?
3. When is a status label better than a message box?
4. What should an error dialog avoid exposing?
5. Why does `decide_close_action()` return named strings instead of changing the UI directly?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: has_selection, user_answer, delete, cancel, blocked
END

TASK 2
BEGIN
  CONSIDER: unsaved edits, ask save, discard, cancel reload
END

TASK 3
BEGIN
  CONSIDER: status_text variable, no modal interruption
END

TASK 4
BEGIN
  CONSIDER: defaults restored, file path maybe hidden, next action
END

TASK 5
BEGIN
  CONSIDER: full paths, secrets, stack traces, internal identifiers
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: back out, pure policy, routine feedback, privacy, separation of concerns
END
```

## 🔗 Resources

- [Python 3.14 `tkinter.messagebox` documentation](https://docs.python.org/3.14/library/tkinter.messagebox.html)
- [Python 3.14 Tkinter dialogs documentation](https://docs.python.org/3.14/library/dialog.html)
- [Python 3.14 built-in exceptions documentation](https://docs.python.org/3.14/library/exceptions.html)

## 🧭 Takeaways

- Dialogs are for decisions that matter.
- Yes, No, and Cancel need distinct meanings.
- Decision logic should be testable without opening windows.
- User-facing errors should be safe, clear, and actionable.
- The next lesson applies the same boundary thinking to file dialogs.
