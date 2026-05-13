# 06 - Accessible Form App Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small Tkinter form with keyboard-friendly workflow.
- Validate fictional intake records with user-safe messages.
- Move focus to the first invalid field.
- Route buttons and keyboard shortcuts to shared commands.
- Test form logic without opening a window.
- Keep GUI launch behind an explicit `--show` flag.

## 🧠 Layman Explanation

This capstone is a fictional support-intake form. A user enters a name, email, category, and short details. The app validates the fields, shows a clear status message, and saves the record only when the data is acceptable.

The important part is not the form's size. The important part is the workflow: a person can move through fields with the keyboard, save with `Ctrl+S`, clear with `Ctrl+L`, and understand what to fix when validation fails.

> Mental model: an accessible form helps the user finish the task without guessing, hunting, or losing typed work.

## 🌍 Why This Matters

Many workplace desktop apps are forms wrapped around local business rules. Internal support tools, intake utilities, lab checklists, small clinic tools, and operations dashboards all depend on clear form workflows. If validation is confusing or mouse-only, people make avoidable mistakes.

This capstone uses fictional local data only. It does not send data to a network, store secrets, or process real customer records.

## 📚 Capstone Architecture

| Layer | Responsibility | Example |
|---|---|---|
| Data model | Hold form values | `SupportRecord` |
| Validation | Return status and focus target | `validate_record()` |
| App state | Track saved records and status | `FormState` |
| Commands | Save, clear, and quit | `save_record()` |
| GUI | Display labels, fields, buttons, and status | `AccessibleFormApp` |
| CLI | Choose demo, tests, or GUI | default, `--test`, `--show` |

## 💻 Code Example: Complete Capstone

Save this as `accessible_form_app.py`.

```python
import argparse
import tkinter as tk
import unittest
from dataclasses import dataclass, field
from tkinter import messagebox, ttk


CATEGORIES = ("General", "Billing", "Technical")
MAX_DETAILS_LENGTH = 500


@dataclass(frozen=True)
class SupportRecord:
    name: str
    email: str
    category: str
    details: str = ""


@dataclass(frozen=True)
class ValidationResult:
    ok: bool
    message: str
    focus_key: str | None = None


@dataclass
class FormState:
    saved_records: list[SupportRecord] = field(default_factory=list)
    status: str = "Ready."


def normalize_record(record: SupportRecord) -> SupportRecord:
    return SupportRecord(
        name=record.name.strip(),
        email=record.email.strip(),
        category=record.category.strip(),
        details=record.details.strip(),
    )


def validate_record(record: SupportRecord) -> ValidationResult:
    cleaned = normalize_record(record)
    if not cleaned.name:
        return ValidationResult(False, "Name is required.", "name")
    if len(cleaned.name) > 80:
        return ValidationResult(False, "Name must stay under 80 characters.", "name")
    if "@" not in cleaned.email or cleaned.email.startswith("@") or cleaned.email.endswith("@"):
        return ValidationResult(False, "Enter a valid email address.", "email")
    if cleaned.category not in CATEGORIES:
        return ValidationResult(False, "Choose General, Billing, or Technical.", "category")
    if cleaned.category == "Technical" and not cleaned.details:
        return ValidationResult(False, "Technical requests need short details.", "details")
    if len(cleaned.details) > MAX_DETAILS_LENGTH:
        return ValidationResult(False, "Details must stay under 500 characters.", "details")
    return ValidationResult(True, "Record is ready to save.")


def save_record(state: FormState, record: SupportRecord) -> ValidationResult:
    result = validate_record(record)
    if not result.ok:
        state.status = result.message
        return result
    state.saved_records.append(normalize_record(record))
    state.status = "Record saved."
    return ValidationResult(True, state.status)


def clear_state(state: FormState) -> None:
    state.status = "Form cleared."


def summarize_record(record: SupportRecord) -> str:
    cleaned = normalize_record(record)
    return f"{cleaned.name} | {cleaned.email} | {cleaned.category}"


class AccessibleFormApp:
    def __init__(self, root: tk.Tk, state: FormState | None = None) -> None:
        self.root = root
        self.state = state if state is not None else FormState()
        self.values = {
            "name": tk.StringVar(),
            "email": tk.StringVar(),
            "category": tk.StringVar(value=CATEGORIES[0]),
        }
        self.status = tk.StringVar(value=self.state.status)
        self.details_text: tk.Text | None = None
        self.widgets: dict[str, tk.Widget] = {}

        root.title("Accessible Support Intake")
        root.columnconfigure(0, weight=1)

        frame = ttk.Frame(root, padding=12)
        frame.grid(row=0, column=0, sticky="nsew")
        frame.columnconfigure(1, weight=1)

        self._add_entry(frame, 0, "Name", "name")
        self._add_entry(frame, 1, "Email", "email")
        self._add_category(frame, 2)
        self._add_details(frame, 3)
        self._add_status_and_buttons(frame, 4)
        self._bind_shortcuts()
        self.widgets["name"].focus_set()

    def _add_entry(self, parent: ttk.Frame, row: int, label: str, key: str) -> None:
        ttk.Label(parent, text=f"{label}:").grid(row=row, column=0, sticky="e", padx=(0, 8), pady=4)
        entry = ttk.Entry(parent, textvariable=self.values[key])
        entry.grid(row=row, column=1, sticky="ew", pady=4)
        self.widgets[key] = entry

    def _add_category(self, parent: ttk.Frame, row: int) -> None:
        ttk.Label(parent, text="Category:").grid(row=row, column=0, sticky="e", padx=(0, 8), pady=4)
        combo = ttk.Combobox(parent, textvariable=self.values["category"], values=CATEGORIES, state="readonly")
        combo.grid(row=row, column=1, sticky="ew", pady=4)
        self.widgets["category"] = combo

    def _add_details(self, parent: ttk.Frame, row: int) -> None:
        ttk.Label(parent, text="Details:").grid(row=row, column=0, sticky="ne", padx=(0, 8), pady=4)
        self.details_text = tk.Text(parent, width=48, height=6, wrap="word")
        self.details_text.grid(row=row, column=1, sticky="ew", pady=4)
        self.widgets["details"] = self.details_text

    def _add_status_and_buttons(self, parent: ttk.Frame, row: int) -> None:
        ttk.Label(parent, textvariable=self.status, wraplength=480).grid(
            row=row, column=0, columnspan=2, sticky="w", pady=(8, 6)
        )
        buttons = ttk.Frame(parent)
        buttons.grid(row=row + 1, column=0, columnspan=2, sticky="e")
        ttk.Button(buttons, text="Save", command=self.save_record).grid(row=0, column=0, padx=(0, 6))
        ttk.Button(buttons, text="Clear", command=self.clear_form).grid(row=0, column=1, padx=(0, 6))
        ttk.Button(buttons, text="Quit", command=self.root.destroy).grid(row=0, column=2)

    def _bind_shortcuts(self) -> None:
        self.root.bind_all("<Control-s>", lambda event: self.save_record())
        self.root.bind_all("<Control-l>", lambda event: self.clear_form())
        self.root.bind_all("<Escape>", lambda event: self.clear_status())

    def current_record(self) -> SupportRecord:
        details = ""
        if self.details_text is not None:
            details = self.details_text.get("1.0", "end").strip()
        return SupportRecord(
            name=self.values["name"].get(),
            email=self.values["email"].get(),
            category=self.values["category"].get(),
            details=details,
        )

    def apply_result(self, result: ValidationResult) -> None:
        self.status.set(result.message)
        if result.focus_key is not None:
            self.widgets[result.focus_key].focus_set()

    def save_record(self) -> None:
        result = save_record(self.state, self.current_record())
        self.apply_result(result)
        if result.ok:
            messagebox.showinfo("Saved", "Fictional support record saved locally in memory.")

    def clear_form(self) -> None:
        for value in self.values.values():
            value.set("")
        self.values["category"].set(CATEGORIES[0])
        if self.details_text is not None:
            self.details_text.delete("1.0", "end")
        clear_state(self.state)
        self.status.set(self.state.status)
        self.widgets["name"].focus_set()

    def clear_status(self) -> None:
        self.state.status = "Ready."
        self.status.set(self.state.status)


class AccessibleFormTests(unittest.TestCase):
    def test_missing_name_targets_name(self) -> None:
        record = SupportRecord("", "ari@example.com", "General")
        result = validate_record(record)
        self.assertFalse(result.ok)
        self.assertEqual(result.focus_key, "name")

    def test_invalid_email_targets_email(self) -> None:
        record = SupportRecord("Ari", "not-email", "General")
        result = validate_record(record)
        self.assertFalse(result.ok)
        self.assertEqual(result.message, "Enter a valid email address.")
        self.assertEqual(result.focus_key, "email")

    def test_technical_requires_details(self) -> None:
        record = SupportRecord("Ari", "ari@example.com", "Technical", "")
        result = validate_record(record)
        self.assertFalse(result.ok)
        self.assertEqual(result.focus_key, "details")

    def test_valid_record_saves_normalized_data(self) -> None:
        state = FormState()
        record = SupportRecord(" Ari ", " ari@example.com ", "Billing", " Refund question ")
        result = save_record(state, record)
        self.assertTrue(result.ok)
        self.assertEqual(state.status, "Record saved.")
        self.assertEqual(summarize_record(state.saved_records[0]), "Ari | ari@example.com | Billing")

    def test_details_length_is_limited(self) -> None:
        record = SupportRecord("Ari", "ari@example.com", "General", "x" * 501)
        result = validate_record(record)
        self.assertFalse(result.ok)
        self.assertEqual(result.focus_key, "details")

    def test_clear_state_updates_status(self) -> None:
        state = FormState(status="Record saved.")
        clear_state(state)
        self.assertEqual(state.status, "Form cleared.")


def run_demo() -> None:
    state = FormState()
    sample = SupportRecord("Mina", "mina@example.com", "Technical", "Keyboard shortcut stopped responding.")
    result = save_record(state, sample)
    print(result.message)
    for record in state.saved_records:
        print(summarize_record(record))


def run_tests() -> None:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(AccessibleFormTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Accessible fictional support-intake form")
    parser.add_argument("--show", action="store_true", help="open the Tkinter UI")
    parser.add_argument("--test", action="store_true", help="run deterministic tests")
    args = parser.parse_args()

    if args.test:
        run_tests()
    elif args.show:
        root = tk.Tk()
        AccessibleFormApp(root)
        root.mainloop()
    else:
        run_demo()


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Clearing fields after validation fails | User loses work | Preserve input and focus the problem |
| Having buttons and shortcuts use different logic | Behavior drifts | Route both to shared methods |
| Saving raw untrimmed values | Data quality suffers | Normalize at the boundary |
| Opening GUI during tests | CI and headless machines fail | Use `--test` for deterministic checks |
| Treating names and emails as harmless | Privacy risk | Keep messages and logs minimal |

## 💡 Reminder

The app is more accessible when the fastest path and the safest path are the same path.

## 🧼 Clean-Code Lens

- Keep `SupportRecord`, `ValidationResult`, and `FormState` separate from widgets.
- Return focus keys from validation instead of calling GUI methods there.
- Route shortcuts and buttons to shared command methods.
- Preserve input when validation fails.
- Use fictional local data in examples and avoid hidden storage.

## 🧪 Practice Tasks

1. Add a `Priority` combobox with `Low`, `Normal`, and `Urgent`.
2. Add a validation rule that urgent requests require details.
3. Add a preview command that summarizes the record without saving.
4. Add a test for the preview summary.
5. Write a manual keyboard review checklist for the capstone.

## ✅ Knowledge Check

1. Why does validation return a `focus_key` instead of calling `focus_set()` directly?
2. Why does default mode run a demo instead of opening the GUI?
3. What makes the `--test` mode useful for this course?
4. Why should the clear command move focus back to the first field?
5. What privacy habit does the capstone model with status messages?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: CATEGORIES-like tuple, StringVar, Combobox, field key
END

TASK 2
BEGIN
  CONSIDER: priority Urgent, details blank, focus details
END

TASK 3
BEGIN
  CONSIDER: summarize_record, status, no append to saved_records
END

TASK 4
BEGIN
  CONSIDER: exact summary, normalized values, no GUI
END

TASK 5
BEGIN
  CONSIDER: Tab order, Shift+Tab, Ctrl+S, Ctrl+L, validation focus
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: separation, test-safe default, headless verification, restart workflow, minimal private detail
END
```

## 🔗 Resources

- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [Python 3.14 `tkinter.ttk` documentation](https://docs.python.org/3.14/library/tkinter.ttk.html)
- [Python 3.14 Tkinter dialogs documentation](https://docs.python.org/3.14/library/dialog.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [TkDocs: Event loop](https://tkdocs.com/tutorial/eventloop.html)

## 🧭 Takeaways

- Accessible forms preserve work and guide the next correction.
- Keyboard shortcuts should reuse button command logic.
- Validation can decide focus targets without knowing about widgets.
- `--test` and `--show` keep the capstone useful in automated and interactive environments.
- Privacy-aware status messages are part of professional desktop design.
