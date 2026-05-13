import unittest
from dataclasses import dataclass, field


ALLOWED_PRIORITIES = {"low", "normal", "high"}
MAX_NOTE_LENGTH = 120


@dataclass(frozen=True)
class ContactTicket:
    name: str
    email: str
    priority: str
    note: str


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


def normalize_text(value: str) -> str:
    return " ".join(value.strip().split())


def validate_ticket(name: str, email: str, priority: str, note: str) -> ValidationResult:
    clean_name = normalize_text(name)
    clean_email = email.strip().lower()
    clean_priority = priority.strip().lower()
    clean_note = normalize_text(note)
    errors: list[str] = []

    if not clean_name:
        errors.append("Name is required.")
    if "@" not in clean_email:
        errors.append("Email should include @.")
    if clean_priority not in ALLOWED_PRIORITIES:
        errors.append("Priority must be low, normal, or high.")
    if not clean_note:
        errors.append("Note is required.")
    elif len(clean_note) > MAX_NOTE_LENGTH:
        errors.append("Note must be 120 characters or fewer.")

    if errors:
        return ValidationResult(None, tuple(errors))
    return ValidationResult(ContactTicket(clean_name, clean_email, clean_priority, clean_note), ())


def submit_ticket(store: TicketStore, name: str, email: str, priority: str, note: str) -> ValidationResult:
    result = validate_ticket(name, email, priority, note)
    if result.ticket is not None:
        store.add(result.ticket)
    return result


class FormCoreTests(unittest.TestCase):
    def test_normalizes_name_and_note(self) -> None:
        result = validate_ticket(" Ari  Silva ", "ari@example.com", "normal", " Needs   callback. ")
        self.assertTrue(result.is_valid())
        self.assertEqual(result.ticket, ContactTicket("Ari Silva", "ari@example.com", "normal", "Needs callback."))

    def test_rejects_blank_required_fields(self) -> None:
        result = validate_ticket(" ", " ", "normal", " ")
        self.assertIn("Name is required.", result.errors)
        self.assertIn("Email should include @.", result.errors)
        self.assertIn("Note is required.", result.errors)

    def test_rejects_note_over_limit(self) -> None:
        result = validate_ticket("Ari", "ari@example.com", "normal", "x" * 121)
        self.assertEqual(result.errors, ("Note must be 120 characters or fewer.",))

    def test_submit_adds_only_valid_records(self) -> None:
        store = TicketStore()
        submit_ticket(store, " ", "bad", "normal", " ")
        self.assertEqual(store.records, [])

        submit_ticket(store, "Ari", "ari@example.com", "high", "Needs callback.")
        self.assertEqual(len(store.records), 1)


if __name__ == "__main__":
    unittest.main()
