# 04 - Status Messages, Dialogs, and User Trust

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Choose between status labels, inline messages, and dialogs.
- Write feedback that tells users what happened and what to do next.
- Avoid overusing modal dialogs.
- Keep technical details out of normal UI messages.
- Build a small feedback presenter that can be tested without a window.

## 🧠 Layman Explanation

User feedback is like signage in a building. A small sign near a door is enough for "closed." A clear warning sign is needed for "wet floor." A locked gate is needed only when the person must stop before continuing.

Desktop apps need the same judgment. Not every message deserves a pop-up. Some messages belong in a status line. Some need a dialog because the user must choose before the app continues.

> Mental model: feedback should match the seriousness of the decision.

## 🌍 Why This Matters

Users judge desktop tools by how they behave when something goes wrong. A tool that interrupts constantly feels noisy. A tool that hides failures feels unsafe. A professional app uses calm, specific feedback: what happened, whether work was saved, and what the user can do next.

This matters especially around files, settings, and destructive actions because the user may be protecting real local work.

## 📚 Concept Walkthrough

| Feedback Surface | Best For | Avoid Using It For |
|---|---|---|
| Status label | Normal progress, success, cancelled actions | Critical decisions |
| Inline field message | Validation near a specific input | Whole-app failures |
| Modal dialog | Confirming destructive or blocking choices | Routine success messages |
| Log view | Detailed history for support | Private raw content |
| Disabled button | Preventing invalid actions | Explaining every rule alone |

## 💻 Code Example: Feedback Decisions Without A Window

This example creates a small presenter policy. A GUI can later translate `surface` into a label update or dialog call.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Feedback:
    surface: str
    title: str
    message: str
    next_action: str


def success(message: str) -> Feedback:
    return Feedback(
        surface="status",
        title="Done",
        message=message,
        next_action="Continue working.",
    )


def recoverable_error(title: str, message: str, hint: str) -> Feedback:
    return Feedback(
        surface="status",
        title=title,
        message=message,
        next_action=hint,
    )


def destructive_confirmation(item_name: str) -> Feedback:
    cleaned = item_name.strip() or "selected item"
    return Feedback(
        surface="dialog",
        title="Confirm replacement",
        message=f"Replace {cleaned}?",
        next_action="Ask the user before replacing existing content.",
    )


def format_status(feedback: Feedback) -> str:
    return f"{feedback.title}: {feedback.message} {feedback.next_action}"


def demo() -> None:
    messages = [
        success("Cleaned copy saved."),
        recoverable_error("Unsupported file", "Choose a .txt file.", "Select another local file."),
        destructive_confirmation("fictional-report.txt"),
    ]
    for item in messages:
        print(f"{item.surface}: {format_status(item)}")


if __name__ == "__main__":
    demo()
```

## ⚠️ Common Mistakes

| Mistake | User Experience Problem | Better Habit |
|---|---|---|
| Pop-up for every success | Users learn to dismiss without reading | Use a status label for routine success |
| Vague message like "Error" | User cannot recover | Say what happened and what can be tried |
| Raw exception text in UI | Privacy and clarity risk | Translate expected failures |
| Silent failure | User may keep working with wrong assumptions | Show at least a status update |
| Confirming harmless actions | Adds friction | Reserve dialogs for meaningful decisions |

## 💡 Reminder

The best message is specific enough to help and quiet enough to stay out of the way.

## 🧼 Clean-Code Lens

- Keep feedback decisions in a small policy function.
- Use consistent words for success, warning, error, and cancelled states.
- Do not reveal full paths or raw file contents in normal feedback.
- Use dialogs only when the user must decide before proceeding.
- Test feedback objects without opening a window.

## 🧪 Practice Tasks

1. Add a `severity` field to `Feedback`.
2. Add a `cancelled()` helper that uses the status surface.
3. Add a policy that turns permission failures into recovery feedback.
4. Write three versions of an error message and choose the clearest one.
5. Explain when a confirmation dialog is justified.

## ✅ Knowledge Check

1. Why should routine success usually avoid a modal dialog?
2. What are the three pieces of a useful error message?
3. Why should raw exception text stay out of normal UI feedback?
4. When is a dialog better than a status label?
5. Why is a feedback policy easier to test than direct widget updates?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: info, warning, error, confirmation
END

TASK 2
BEGIN
  CONSIDER: neutral title, status surface, no failure language
END

TASK 3
BEGIN
  CONSIDER: PermissionError, close other apps, choose another location
END

TASK 4
BEGIN
  CONSIDER: what happened, data state, next action
END

TASK 5
BEGIN
  CONSIDER: destructive action, replacement, irreversible choice
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: interruption, specific recovery, privacy, blocking decision, pure function
END
```

## 🔗 Resources

- [Python 3.14 `tkinter.messagebox` documentation](https://docs.python.org/3.14/library/tkinter.messagebox.html)
- [Python 3.14 Tkinter dialogs documentation](https://docs.python.org/3.14/library/dialog.html)
- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [TkDocs: Menus and dialogs](https://tkdocs.com/tutorial/menus.html)

## 🧭 Takeaways

- Feedback should match the seriousness of the event.
- Status labels are better for routine progress and success.
- Dialogs are for decisions that block the workflow.
- Good messages explain what happened and what to do next.
- Feedback policy can be tested before any GUI code exists.
