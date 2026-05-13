# 02 - Focus Order, Labels, and Form Structure

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain focus order in plain language.
- Structure a Tkinter form so fields are visited predictably.
- Use labels that explain each input.
- Keep required-field rules close to the form model.
- Move focus to the first field that needs attention.

## 🧠 Layman Explanation

Focus order is the route the keyboard takes through the form. When the user presses `Tab`, the app should move through fields in the same order a person would naturally read and complete them.

A good form feels like a well-arranged paper form. The question appears before the blank space, related questions stay together, and the user does not jump from "name" to "submit" to "email" by accident.

> Mental model: focus order is the walking path through your interface.

## 🌍 Why This Matters

In real data-entry work, a confusing focus order causes mistakes. Users may skip required fields, type into the wrong box, or lose trust because the interface feels random. Clear labels and predictable structure also help future maintainers understand which field maps to which piece of data.

## 📚 Concept Walkthrough

| Form Part | Meaning | Professional Habit |
|---|---|---|
| Label | Text that names a field | Put it next to the field it describes |
| Entry | Single-line input | Use for short values like name or email |
| Combobox | Controlled option list | Use for a known set of categories |
| Focus order | Keyboard travel order | Match reading order |
| First invalid field | Earliest field needing correction | Move focus there after validation |

## 💻 Code Example: Field Order as Data

This logic can be tested without opening a window.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class FieldSpec:
    key: str
    label: str
    required: bool


FIELDS = [
    FieldSpec("name", "Name", True),
    FieldSpec("email", "Email", True),
    FieldSpec("category", "Category", True),
    FieldSpec("details", "Details", False),
]


def first_missing_required(values: dict[str, str]) -> str | None:
    for field in FIELDS:
        if field.required and not values.get(field.key, "").strip():
            return field.key
    return None


if __name__ == "__main__":
    sample = {"name": "Ari", "email": "", "category": "Billing", "details": ""}
    print(first_missing_required(sample))
```

## 💻 Code Example: Tkinter Form Skeleton

Save this as a reference snippet. It defines the structure but does not launch the GUI.

```python
import tkinter as tk
from tkinter import ttk


def build_form(parent: ttk.Frame) -> dict[str, tk.StringVar]:
    values = {
        "name": tk.StringVar(),
        "email": tk.StringVar(),
        "category": tk.StringVar(value="General"),
    }
    labels = [("Name", "name"), ("Email", "email"), ("Category", "category")]

    for row, (label_text, key) in enumerate(labels):
        ttk.Label(parent, text=f"{label_text}:").grid(row=row, column=0, sticky="e", padx=(0, 8), pady=4)
        widget = ttk.Entry(parent, textvariable=values[key])
        if key == "category":
            widget = ttk.Combobox(parent, textvariable=values[key], values=["General", "Billing", "Technical"])
        widget.grid(row=row, column=1, sticky="ew", pady=4)

    parent.columnconfigure(1, weight=1)
    return values
```

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Labels far from inputs | Users cannot tell what field means | Place label and widget in the same row |
| Random tab order | Keyboard users get lost | Create widgets in reading order |
| Required fields undocumented | Users discover rules too late | Mark and validate required fields |
| Validation starts at last field | User must search for the problem | Report the first invalid field |
| Business rules inside layout loops | Hard to test without GUI | Keep field specs as data |

## 💡 Reminder

The best focus order is boring: top to bottom, left to right, grouped by task.

## 🧼 Clean-Code Lens

- Store field metadata in one small structure.
- Create widgets in the same order users should visit them.
- Keep labels specific and short.
- Return the first invalid field key from validation.
- Let the GUI decide how to focus that field after validation.

## 🧪 Practice Tasks

1. Add a required `phone` field to the `FIELDS` list.
2. Change the sample data so `category` becomes the first missing field.
3. Write labels for a three-field appointment form.
4. Explain why optional fields should not block saving.
5. Sketch the focus order for a login form with "remember me" and "sign in".

## ✅ Knowledge Check

1. What is focus order?
2. Why should labels stay close to fields?
3. Why is field metadata useful?
4. What should happen after the first invalid field is found?
5. Why should optional fields be treated differently from required fields?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: FieldSpec, key phone, required true
END

TASK 2
BEGIN
  CONSIDER: name present, email present, category blank
END

TASK 3
BEGIN
  CONSIDER: date, time, reason, plain labels
END

TASK 4
BEGIN
  CONSIDER: required flag, user progress, valid incomplete data
END

TASK 5
BEGIN
  CONSIDER: email, password, checkbox, button
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: tab path, meaning, testable structure, focus and message, validation rule
END
```

## 🔗 Resources

- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [Python 3.14 `tkinter.ttk` documentation](https://docs.python.org/3.14/library/tkinter.ttk.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Focus order should match the user's mental reading order.
- Labels are part of functionality, not decoration.
- Field metadata keeps form rules visible.
- Validation should identify the first field that needs attention.
- Good structure makes GUI behavior easier to test.
