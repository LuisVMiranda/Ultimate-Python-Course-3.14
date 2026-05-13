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
