# Separating Widgets From Logic

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why desktop tests become painful when business rules live inside callbacks.
- Move validation and decision-making into normal Python functions.
- Keep Tkinter code thin enough to review manually.
- Write a small `unittest` suite for GUI-adjacent logic.

## 🧠 Layman Explanation

A desktop window is like the front desk of a business. The front desk receives requests, but it should not invent company policy every time someone clicks a button. The policy should live in a clear procedure that any worker can follow and that a manager can check.

In a Python desktop app, widgets are the front desk. They collect input and display output. The rules should live in functions, dataclasses, and service objects that can be tested without opening a window.

> Key mental model: a button should ask for work; it should not secretly contain the whole business.

## 🌍 Why This Matters

Real desktop tools often handle local files, user records, settings, calculations, or operational workflows. If those decisions are tangled inside a Tkinter callback, every small change requires clicking through the app by hand. That slows teams down and makes bugs easier to miss.

| Layer | Job | Good Test Strategy |
|---|---|---|
| Widget layer | Read and update controls | Small manual/smoke checks |
| Core logic | Validate, calculate, decide | Automated unit tests |
| Adapter layer | Files, databases, dialogs | Fakes and temporary fixtures |
| Presentation helper | Format user-facing text | Automated unit tests |

## 📚 Concept Walkthrough

GUI-adjacent logic is code that supports the interface but does not need the interface to run. Examples include validating a form, building a status message, sorting display rows, or deciding whether the Save button should be enabled.

| Idea | Meaning | Practical Use |
|---|---|---|
| Callback | Function Tkinter calls after an event | Button command calls a tested function |
| Core | Plain Python decision-making code | Validation and state changes |
| Adapter | Boundary around outside systems | File, database, or dialog wrapper |
| View model | Display-ready data | Row text, colors, button states |

## 💻 Code Example

```python
from dataclasses import dataclass
import unittest


@dataclass(frozen=True)
class TicketDraft:
    customer: str
    summary: str
    priority: str


VALID_PRIORITIES = {"low", "normal", "urgent"}


def validate_ticket(draft: TicketDraft) -> list[str]:
    errors: list[str] = []
    if not draft.customer.strip():
        errors.append("Customer name is required.")
    if len(draft.summary.strip()) < 8:
        errors.append("Summary must be at least 8 characters.")
    if draft.priority not in VALID_PRIORITIES:
        errors.append("Priority must be low, normal, or urgent.")
    return errors


def save_button_state(draft: TicketDraft) -> str:
    return "normal" if not validate_ticket(draft) else "disabled"


class TicketValidationTests(unittest.TestCase):
    def test_valid_ticket_enables_save(self) -> None:
        draft = TicketDraft("Maya Chen", "Printer keeps jamming", "normal")
        self.assertEqual(save_button_state(draft), "normal")

    def test_short_summary_disables_save(self) -> None:
        draft = TicketDraft("Maya Chen", "Jam", "normal")
        self.assertEqual(save_button_state(draft), "disabled")


if __name__ == "__main__":
    unittest.main()
```

The function does not know whether the input came from an `Entry`, a file, or a test. That is the point. The button callback can read widget values, create `TicketDraft`, call `save_button_state`, and update the button.

## ⚠️ Common Mistakes

- Putting validation directly inside `Button(command=...)` callbacks.
- Returning raw exception text to users instead of clear status messages.
- Testing by clicking manually only, then forgetting edge cases.
- Letting tests create real files in personal folders.

## 💡 Reminder

If a rule can be explained without mentioning pixels or widget layout, it probably belongs outside the widget layer.

## 🧼 Clean-Code Lens

- Keep callbacks short: read input, call core, show result.
- Keep validation deterministic: same input, same output.
- Prefer immutable dataclasses for submitted form drafts.
- Return structured results instead of changing global UI state.

## 🧪 Practice Tasks

1. Add a `category` field with allowed values of `hardware`, `software`, and `access`.
2. Write a test showing that a blank customer and invalid priority return two errors.
3. Draft a thin callback outline that reads widget values but delegates validation.

## ✅ Knowledge Check

1. What makes GUI-adjacent logic different from widget code?
2. Why is a dataclass useful for representing form input?
3. What should a short button callback usually do?
4. Why is manual clicking not enough for validation behavior?
5. What is one sign that logic is too deeply coupled to Tkinter?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  ADD: category field
  CHECK: membership in allowed set
  RETURN: clear error message
END

TASK 2
BEGIN
  CREATE: draft with blank customer and invalid priority
  ASSERT: len(errors) == 2
  WATCH: summary length so it does not add a third error accidentally
END

TASK 3
BEGIN
  READ: entry variables
  BUILD: TicketDraft
  CALL: validate_ticket or save_button_state
  UPDATE: status label and button state
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: tkinter](https://docs.python.org/3.14/library/tkinter.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [TkDocs: Organizing complex interfaces](https://tkdocs.com/tutorial/complex.html)

## 🧭 Takeaways

- Desktop tests become easier when widgets delegate decisions.
- Plain Python functions are faster to test than full GUI flows.
- Tkinter remains important, but it should be the shell around tested behavior.

