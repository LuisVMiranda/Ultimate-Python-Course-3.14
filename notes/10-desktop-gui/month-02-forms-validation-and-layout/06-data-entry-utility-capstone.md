# 06 - Data Entry Utility Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small Tkinter data entry utility from a tested core.
- Validate and normalize contact ticket data.
- Keep records in memory for a beginner-safe local capstone.
- Run a demo and tests without opening the GUI.
- Launch the desktop form only with an explicit `--show` flag.

## 🧠 Layman Explanation

This capstone is a small front desk for support tickets. The user enters contact details, picks a priority, writes a short note, and submits the record. The app checks the form before saving anything.

The professional part is the structure. Validation, storage, and summaries are plain Python. Tkinter only collects user actions and displays feedback.

> Mental model: the form is the counter where requests arrive; the tested core is the office process that decides what gets filed.

## 🌍 Why This Matters

Data entry utilities are common in real workplaces. Teams use them to collect support requests, lab observations, delivery notes, inventory updates, and internal reminders. Even small tools need clear validation, privacy-aware fields, and predictable behavior.

This capstone is intentionally local and simple. It does not write files yet, send network requests, or store real private data. Later months will add files, settings, tables, packaging, and richer testing.

## 📚 Capstone Architecture

| Layer | Responsibility | Example |
|---|---|---|
| Data model | Store accepted ticket fields | `ContactTicket` |
| Validation | Check and normalize raw text | `validate_ticket()` |
| Store | Hold accepted records during the session | `TicketStore` |
| GUI class | Build fields and connect callbacks | `DataEntryApp` |
| CLI entry point | Choose demo, tests, or GUI | default, `--test`, `--show` |

## 💻 Complete Capstone

Save this as `data_entry_utility.py`.

```python
import argparse
import tkinter as tk
import unittest
from dataclasses import dataclass, field
from tkinter import ttk


ALLOWED_PRIORITIES = ("low", "normal", "high")
MAX_NOTE_LENGTH = 120


@dataclass(frozen=True)
class ContactTicket:
    name: str
    email: str
    priority: str
    note: str

    def summary(self) -> str:
        return f"{self.priority.upper()}: {self.name} <{self.email}>"


@dataclass(frozen=True)
class ValidationResult:
    ticket: ContactTicket | None
    errors: tuple[str, ...]

    def is_valid(self) -> bool:
        return self.ticket is not None and not self.errors


@dataclass
class TicketStore:
    records: list[ContactTicket] = field(default_factory=list)

    def add(self, ticket: ContactTicket) -> None:
        self.records.append(ticket)

    def count(self) -> int:
        return len(self.records)

    def latest_summary(self) -> str:
        if not self.records:
            return "No tickets saved."
        return self.records[-1].summary()


def normalize_text(value: str) -> str:
    return " ".join(value.strip().split())


def looks_like_simple_email(value: str) -> bool:
    if "@" not in value:
        return False
    local, domain = value.split("@", 1)
    return bool(local) and "." in domain and not domain.startswith(".")


def validate_ticket(name: str, email: str, priority: str, note: str) -> ValidationResult:
    clean_name = normalize_text(name)
    clean_email = email.strip().lower()
    clean_priority = priority.strip().lower()
    clean_note = normalize_text(note)
    errors: list[str] = []

    if len(clean_name) < 2:
        errors.append("Name must be at least 2 characters.")
    if not clean_email:
        errors.append("Email is required.")
    elif not looks_like_simple_email(clean_email):
        errors.append("Email should look like name@example.com.")
    if clean_priority not in ALLOWED_PRIORITIES:
        errors.append("Priority must be low, normal, or high.")
    if not clean_note:
        errors.append("Note is required.")
    elif len(clean_note) > MAX_NOTE_LENGTH:
        errors.append("Note must be 120 characters or fewer.")

    if errors:
        return ValidationResult(None, tuple(errors))
    return ValidationResult(ContactTicket(clean_name, clean_email, clean_priority, clean_note), ())


class DataEntryApp:
    def __init__(self, root: tk.Tk, store: TicketStore) -> None:
        self.store = store
        self.name_text = tk.StringVar()
        self.email_text = tk.StringVar()
        self.priority_text = tk.StringVar(value="normal")
        self.note_text = tk.StringVar()
        self.feedback_text = tk.StringVar(value="Enter a ticket, then submit.")
        self.saved_text = tk.StringVar(value="Saved tickets: 0")

        root.title("Data Entry Utility")
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)

        main = ttk.Frame(root, padding=16)
        main.grid(row=0, column=0, sticky="nsew")
        main.columnconfigure(0, weight=1)

        self.build_contact_group(main)
        self.build_ticket_group(main)
        self.build_actions(main)

    def build_contact_group(self, parent: ttk.Frame) -> None:
        group = ttk.LabelFrame(parent, text="Contact Details", padding=12)
        group.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        group.columnconfigure(1, weight=1)

        ttk.Label(group, text="Name").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(group, textvariable=self.name_text).grid(row=0, column=1, sticky="ew", pady=4)

        ttk.Label(group, text="Email").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(group, textvariable=self.email_text).grid(row=1, column=1, sticky="ew", pady=4)

    def build_ticket_group(self, parent: ttk.Frame) -> None:
        group = ttk.LabelFrame(parent, text="Ticket Details", padding=12)
        group.grid(row=1, column=0, sticky="ew")
        group.columnconfigure(1, weight=1)

        ttk.Label(group, text="Priority").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Combobox(
            group,
            textvariable=self.priority_text,
            values=ALLOWED_PRIORITIES,
            state="readonly",
            width=12,
        ).grid(row=0, column=1, sticky="w", pady=4)

        ttk.Label(group, text="Note").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(group, textvariable=self.note_text).grid(row=1, column=1, sticky="ew", pady=4)

    def build_actions(self, parent: ttk.Frame) -> None:
        actions = ttk.Frame(parent)
        actions.grid(row=2, column=0, sticky="ew", pady=(12, 0))
        actions.columnconfigure(2, weight=1)

        ttk.Button(actions, text="Submit", command=self.handle_submit).grid(row=0, column=0, padx=(0, 8))
        ttk.Button(actions, text="Reset", command=self.handle_reset).grid(row=0, column=1)
        ttk.Label(actions, textvariable=self.saved_text).grid(row=0, column=2, sticky="e")
        ttk.Label(parent, textvariable=self.feedback_text).grid(row=3, column=0, sticky="w", pady=(12, 0))

    def handle_submit(self) -> None:
        result = validate_ticket(
            self.name_text.get(),
            self.email_text.get(),
            self.priority_text.get(),
            self.note_text.get(),
        )
        if not result.is_valid():
            self.feedback_text.set("Fix: " + " ".join(result.errors))
            return

        assert result.ticket is not None
        self.store.add(result.ticket)
        self.feedback_text.set(f"Saved {result.ticket.summary()}.")
        self.saved_text.set(f"Saved tickets: {self.store.count()}")
        self.clear_fields()

    def handle_reset(self) -> None:
        self.clear_fields()
        self.feedback_text.set("Form reset. Enter a new ticket.")

    def clear_fields(self) -> None:
        self.name_text.set("")
        self.email_text.set("")
        self.priority_text.set("normal")
        self.note_text.set("")


class CapstoneTests(unittest.TestCase):
    def test_valid_ticket_is_normalized(self) -> None:
        result = validate_ticket(" Ari  Silva ", "ARI@EXAMPLE.COM", "High", " Needs   callback. ")
        self.assertTrue(result.is_valid())
        self.assertEqual(
            result.ticket,
            ContactTicket("Ari Silva", "ari@example.com", "high", "Needs callback."),
        )

    def test_invalid_ticket_collects_errors(self) -> None:
        result = validate_ticket("A", "broken", "urgent", "")
        self.assertFalse(result.is_valid())
        self.assertIn("Name must be at least 2 characters.", result.errors)
        self.assertIn("Email should look like name@example.com.", result.errors)
        self.assertIn("Priority must be low, normal, or high.", result.errors)
        self.assertIn("Note is required.", result.errors)

    def test_note_length_boundary(self) -> None:
        valid = validate_ticket("Ari", "ari@example.com", "normal", "x" * 120)
        too_long = validate_ticket("Ari", "ari@example.com", "normal", "x" * 121)
        self.assertTrue(valid.is_valid())
        self.assertEqual(too_long.errors, ("Note must be 120 characters or fewer.",))

    def test_store_counts_and_summarizes_records(self) -> None:
        store = TicketStore()
        self.assertEqual(store.latest_summary(), "No tickets saved.")
        store.add(ContactTicket("Ari", "ari@example.com", "high", "Needs callback."))
        self.assertEqual(store.count(), 1)
        self.assertEqual(store.latest_summary(), "HIGH: Ari <ari@example.com>")


def run_demo() -> None:
    store = TicketStore()
    result = validate_ticket("Ari Silva", "ari@example.com", "normal", "Needs callback.")
    if result.ticket is not None:
        store.add(result.ticket)
    print(store.latest_summary())
    print(f"Saved tickets: {store.count()}")


def run_tests() -> None:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(CapstoneTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true", help="open the desktop GUI")
    parser.add_argument("--test", action="store_true", help="run capstone tests")
    args = parser.parse_args()

    if args.test:
        run_tests()
        return

    if not args.show:
        run_demo()
        return

    root = tk.Tk()
    DataEntryApp(root, TicketStore())
    root.mainloop()


if __name__ == "__main__":
    main()
```

## 🧪 Verification Workflow

| Command | What It Proves | Window Opens? |
|---|---|---|
| `python data_entry_utility.py` | Demo path creates and summarizes a local record | No |
| `python data_entry_utility.py --test` | Validation and store tests pass | No |
| `python data_entry_utility.py --show` | GUI launches for manual inspection | Yes |
| `python -m tkinter` | Tkinter is installed on the machine | Yes |

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Saving invalid submissions | Bad records enter the workflow | Store only validated tickets |
| Writing real private data into examples | Privacy risk | Use fictional local data |
| Opening the GUI in automated checks | Tests can hang | Keep GUI launch behind `--show` |
| Putting validation inside widget creation | Rules become hard to test | Use pure functions |
| Ignoring layout after tests pass | App may still be awkward | Do a focused manual GUI pass |

## 💡 Reminder

The capstone is complete when it proves both sides: the tested core works, and the GUI can be manually opened for the human workflow.

## 🧼 Clean-Code Lens

- Keep validation pure and deterministic.
- Keep storage simple and local for this beginner capstone.
- Keep callbacks short and named after user actions.
- Keep GUI launch explicit.
- Keep records fictional during practice and demos.

## 🧪 Practice Tasks

1. Add a `department` field with three allowed choices.
2. Add tests for valid and invalid departments.
3. Add a "Latest ticket" label that shows `store.latest_summary()`.
4. Add a manual checklist to your project README.
5. Decide what should change before this app writes records to disk.

## ✅ Knowledge Check

1. Why does the capstone keep data in memory for now?
2. Which functions are safe to test without a GUI?
3. Why is `--show` separate from the default run?
4. What does the note length boundary test prove?
5. What privacy habit does this capstone teach?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: dataclass field, StringVar, Combobox values, validation set
END

TASK 2
BEGIN
  CONSIDER: accepted department, rejected department, expected errors
END

TASK 3
BEGIN
  CONSIDER: StringVar, after store.add, latest_summary
END

TASK 4
BEGIN
  CONSIDER: launch, labels, tab order, validation messages, reset
END

TASK 5
BEGIN
  CONSIDER: files month, path safety, permissions, privacy, backups
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: beginner-safe scope, validate_ticket and store, automation safety, edge case, fictional minimal data
END
```

## 🔗 Resources

- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [Python 3.14 `tkinter.ttk` documentation](https://docs.python.org/3.14/library/tkinter.ttk.html)
- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [TkDocs: Tkinter tutorial](https://tkdocs.com/tutorial/)

## 🧭 Takeaways

- A useful desktop form needs validation, layout, feedback, and tests.
- The GUI should coordinate user actions, not hide all business rules.
- Explicit launch modes make examples safer to verify.
- Fictional, minimal records reduce privacy risk.
- This capstone prepares learners for local files, settings, tables, and packaging.
