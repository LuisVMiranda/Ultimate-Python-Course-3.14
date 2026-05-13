# 04 - Validation Feedback and Assistive Text

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain validation feedback as guidance, not punishment.
- Write status messages that tell users what to fix next.
- Keep private form details out of logs and popups.
- Return validation results from pure functions.
- Connect validation results to focus movement in a GUI.

## 🧠 Layman Explanation

Validation feedback is the app saying, "Here is what needs attention before I can continue." It should not scold the user, expose raw technical details, or make them hunt for the problem.

Assistive text is a short explanation near the workflow. It tells the user what format is expected, what happened, or what to do next. A good message is specific enough to help and calm enough to keep trust.

> Mental model: validation feedback should point to the next safe step.

## 🌍 Why This Matters

Workplace forms often collect personal, operational, or customer-related information. Even fictional course examples should model privacy-aware habits. A status message like "Email is required" is useful. A raw exception with full local paths or pasted form content is not.

## 📚 Concept Walkthrough

| Feedback Type | Good Use | Poor Use |
|---|---|---|
| Inline hint | "Use a work email address." | A paragraph of policy text |
| Status message | "Name is required." | "Validation failed." |
| Focus movement | Move to `email` after email error | Jump randomly after saving |
| Warning dialog | Rare blocking risk | Every small typo |
| Log entry | Technical detail for developer-owned logs | Private form values |

## 💻 Code Example: Validation Result Model

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class ValidationResult:
    ok: bool
    message: str
    focus_key: str | None = None


def validate_support_form(values: dict[str, str]) -> ValidationResult:
    name = values.get("name", "").strip()
    email = values.get("email", "").strip()
    category = values.get("category", "").strip()
    details = values.get("details", "").strip()

    if not name:
        return ValidationResult(False, "Name is required.", "name")
    if "@" not in email or email.startswith("@") or email.endswith("@"):
        return ValidationResult(False, "Enter a valid email address.", "email")
    if category not in {"General", "Billing", "Technical"}:
        return ValidationResult(False, "Choose a supported category.", "category")
    if len(details) > 500:
        return ValidationResult(False, "Details must stay under 500 characters.", "details")
    return ValidationResult(True, "Form is ready to save.")


if __name__ == "__main__":
    result = validate_support_form({"name": "Mina", "email": "mina@example.com", "category": "General"})
    print(result.message)
```

## 💻 Code Example: Applying Feedback in a GUI

This snippet assumes `self.widgets` maps field keys to Tkinter widgets and `self.status` is a `StringVar`.

```python
def apply_validation_result(self, result) -> bool:
    self.status.set(result.message)
    if result.focus_key is not None:
        self.widgets[result.focus_key].focus_set()
    return result.ok
```

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Saying only "Invalid input" | User does not know what to fix | Name the field and rule |
| Showing raw exceptions | Leaks technical or private details | Convert to user-safe messages |
| Logging full form content | Privacy risk | Log event type, not values |
| Clearing fields after an error | User loses work | Preserve input and focus the issue |
| Using dialogs for every typo | Interrupts fast form entry | Use status text for normal validation |

## 💡 Reminder

Good validation preserves the user's work and reduces the next decision to one clear correction.

## 🧼 Clean-Code Lens

- Return structured validation results.
- Keep messages short and field-specific.
- Preserve typed values when validation fails.
- Treat names, emails, and details as private.
- Keep GUI focus movement separate from validation rules.

## 🧪 Practice Tasks

1. Add a rule that details must be present for `Technical` tickets.
2. Write a safe message for an unsupported category.
3. Explain why raw exception text is poor user feedback.
4. Add a maximum length rule for the name field.
5. Describe what should happen to focus after an email validation error.

## ✅ Knowledge Check

1. What should validation feedback help the user do?
2. Why should typed values remain after validation fails?
3. What is the purpose of `focus_key`?
4. Why should logs avoid full form values?
5. When is a status label better than a popup?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: category Technical, details blank, focus details
END

TASK 2
BEGIN
  CONSIDER: supported categories, choose from list
END

TASK 3
BEGIN
  CONSIDER: confusing, private paths, internal details
END

TASK 4
BEGIN
  CONSIDER: len(name), clear message, focus name
END

TASK 5
BEGIN
  CONSIDER: status message, focus email, preserve input
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: next correction, no data loss, target field, privacy, normal recoverable error
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [Python 3.14 Tkinter dialogs documentation](https://docs.python.org/3.14/library/dialog.html)

## 🧭 Takeaways

- Validation feedback should guide one clear next action.
- User input should not disappear after a normal mistake.
- Structured validation results keep GUI behavior predictable.
- Private form details should not leak into messages.
- Focus movement turns feedback into an accessible workflow.
