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
