# Domain Model, Validation, And User Stories

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Convert user stories into a small domain model.
- Validate desktop form data before it reaches storage.
- Keep validation messages useful without exposing raw internal details.
- Write testable functions that do not need a GUI window.
- Explain how simple rules protect correctness and user trust.

## 🧠 Layman Explanation

A domain model is the app's understanding of the work. In a service-case tracker, a case is not just random text from a form. It has a title, a priority, a status, and a note. Some values are allowed and some are not.

Validation is the app asking, "Does this record make sense before I save it?" That question should happen before SQLite, before table refreshes, and before any user thinks their work is safely stored.

> Key mental model: widgets collect text, but the domain model decides whether the text is meaningful.

## 🌍 Why This Matters

Desktop apps often feel trustworthy because they run on a user's own machine. That trust disappears when the app accepts blank records, crashes on unexpected values, or saves confusing state.

| User Story | Validation Rule | Professional Reason |
|---|---|---|
| "I record a new case." | Title cannot be blank | Empty rows waste attention |
| "I rank urgent work." | Priority must be known | Sorting and filtering depend on stable values |
| "I track progress." | Status must be known | Reports need consistent language |
| "I add context." | Note length is limited | Keeps records readable and safe for display |

## 📚 Concept Walkthrough

The model should stay small enough to test. A beginner should be able to explain each rule.

| Concept | Meaning | Example |
|---|---|---|
| User story | What a user needs to do | "Create a case with a priority" |
| Domain object | Valid app record | `ServiceCase` |
| Normalization | Clean input before saving | trim whitespace |
| Validation error | Friendly reason a record is rejected | "Priority must be Low, Medium, or High" |
| Presentation label | Text shown in the UI | `HIGH - Printer offline` |

## 💻 Code Example: Validated Service Case

Save this as `service_case_model.py`.

```python
from __future__ import annotations

from dataclasses import dataclass


ALLOWED_PRIORITIES = {"Low", "Medium", "High"}
ALLOWED_STATUSES = {"Open", "Waiting", "Resolved"}


@dataclass(frozen=True)
class ServiceCase:
    title: str
    priority: str
    status: str
    note: str = ""


def clean_text(value: str) -> str:
    return " ".join(value.strip().split())


def build_case(title: str, priority: str, status: str, note: str = "") -> ServiceCase:
    cleaned_title = clean_text(title)
    cleaned_priority = clean_text(priority).title()
    cleaned_status = clean_text(status).title()
    cleaned_note = note.strip()

    if not cleaned_title:
        raise ValueError("Title is required.")
    if cleaned_priority not in ALLOWED_PRIORITIES:
        raise ValueError("Priority must be Low, Medium, or High.")
    if cleaned_status not in ALLOWED_STATUSES:
        raise ValueError("Status must be Open, Waiting, or Resolved.")
    if len(cleaned_note) > 240:
        raise ValueError("Note must stay under 240 characters.")

    return ServiceCase(
        title=cleaned_title,
        priority=cleaned_priority,
        status=cleaned_status,
        note=cleaned_note,
    )


def display_label(case: ServiceCase) -> str:
    return f"{case.priority.upper()} | {case.status}: {case.title}"


def main() -> None:
    case = build_case(
        title="  printer   offline near reception  ",
        priority="high",
        status="open",
        note="Fictional example for a local desktop tracker.",
    )
    print(display_label(case))


if __name__ == "__main__":
    main()
```

Notice that the example raises `ValueError` with friendly messages. A GUI can catch those messages and put them in a status label. A test can assert them without opening a window.

## ⚠️ Common Mistakes

- Trusting `Entry.get()` values because they came from the app's own form.
- Saving raw whitespace and inconsistent capitalization.
- Letting every callback invent its own validation rules.
- Showing raw tracebacks to users.
- Treating note fields as unlimited just because SQLite can store long text.

## 💡 Reminder

Validation is not a punishment for users. It is the app protecting their future work from confusing data.

## 🧼 Clean-Code Lens

- Use constants for allowed values.
- Normalize text in one place.
- Raise specific, user-safe messages for expected validation failures.
- Keep display formatting separate from storage.
- Test invalid cases as carefully as valid cases.

## 🧪 Practice Tasks

1. Add a `category` field with three allowed categories.
2. Reject titles shorter than three useful characters.
3. Create a function that returns a dictionary ready for a GUI table.
4. Write three invalid input examples and the message each should show.
5. Explain where the GUI should catch `ValueError`.

## ✅ Knowledge Check

1. What is the difference between cleaning text and validating text?
2. Why should allowed priorities live in one constant?
3. Why does this lesson avoid importing `tkinter`?
4. What should a user see when validation fails?
5. Why is a note length limit useful in a desktop app?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  ADD: field, allowed set, validation branch
  TEST: valid and invalid values
  DISPLAY: user-safe message
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: normalization, single source of truth, headless tests, friendly status text, readable records
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [Official Python 3.14 documentation: typing](https://docs.python.org/3.14/library/typing.html)

## 🧭 Takeaways

- Domain models turn user stories into enforceable rules.
- GUI text is still untrusted input until the model accepts it.
- Friendly validation errors improve trust.
- Headless validation code makes desktop apps easier to test.
