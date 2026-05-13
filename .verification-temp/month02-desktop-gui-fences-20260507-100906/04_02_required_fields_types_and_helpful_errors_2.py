import unittest
from dataclasses import dataclass


ALLOWED_PRIORITIES = {"low", "normal", "high"}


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


def normalize_text(value: str) -> str:
    return " ".join(value.strip().split())


def looks_like_simple_email(value: str) -> bool:
    if "@" not in value:
        return False
    local, domain = value.split("@", 1)
    return bool(local) and "." in domain and not domain.startswith(".")


def validate_ticket(raw_name: str, raw_email: str, raw_priority: str, raw_note: str) -> ValidationResult:
    name = normalize_text(raw_name)
    email = raw_email.strip().lower()
    priority = raw_priority.strip().lower()
    note = normalize_text(raw_note)
    errors: list[str] = []

    if not name:
        errors.append("Name is required.")
    if not email:
        errors.append("Email is required.")
    elif not looks_like_simple_email(email):
        errors.append("Email should look like name@example.com.")
    if priority not in ALLOWED_PRIORITIES:
        errors.append("Priority must be low, normal, or high.")
    if not note:
        errors.append("Note is required.")
    elif len(note) > 120:
        errors.append("Note must be 120 characters or fewer.")

    if errors:
        return ValidationResult(None, tuple(errors))
    return ValidationResult(ContactTicket(name, email, priority, note), ())


class TicketValidationTests(unittest.TestCase):
    def test_accepts_and_normalizes_valid_ticket(self) -> None:
        result = validate_ticket(" Ari  Silva ", "ARI@EXAMPLE.COM", "Normal", " Needs callback. ")
        self.assertTrue(result.is_valid())
        self.assertEqual(result.ticket, ContactTicket("Ari Silva", "ari@example.com", "normal", "Needs callback."))

    def test_collects_multiple_errors(self) -> None:
        result = validate_ticket(" ", "bad-email", "urgent", " ")
        self.assertFalse(result.is_valid())
        self.assertIn("Name is required.", result.errors)
        self.assertIn("Email should look like name@example.com.", result.errors)
        self.assertIn("Priority must be low, normal, or high.", result.errors)
        self.assertIn("Note is required.", result.errors)

    def test_rejects_long_note(self) -> None:
        result = validate_ticket("Ari", "ari@example.com", "low", "x" * 121)
        self.assertEqual(result.errors, ("Note must be 120 characters or fewer.",))


if __name__ == "__main__":
    unittest.main()
