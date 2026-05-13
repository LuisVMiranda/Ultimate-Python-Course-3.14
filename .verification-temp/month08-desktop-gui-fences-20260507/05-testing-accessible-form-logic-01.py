import unittest
from dataclasses import dataclass


@dataclass(frozen=True)
class ValidationResult:
    ok: bool
    message: str
    focus_key: str | None = None


def validate(values: dict[str, str]) -> ValidationResult:
    if not values.get("name", "").strip():
        return ValidationResult(False, "Name is required.", "name")
    if "@" not in values.get("email", ""):
        return ValidationResult(False, "Enter a valid email address.", "email")
    if values.get("category") not in {"General", "Billing", "Technical"}:
        return ValidationResult(False, "Choose a supported category.", "category")
    return ValidationResult(True, "Form is ready to save.")


class AccessibleFormLogicTests(unittest.TestCase):
    def test_missing_name_targets_name_field(self) -> None:
        result = validate({"name": "", "email": "a@example.com", "category": "General"})
        self.assertFalse(result.ok)
        self.assertEqual(result.focus_key, "name")

    def test_invalid_email_targets_email_field(self) -> None:
        result = validate({"name": "Ari", "email": "not-email", "category": "General"})
        self.assertFalse(result.ok)
        self.assertEqual(result.message, "Enter a valid email address.")
        self.assertEqual(result.focus_key, "email")

    def test_valid_form_is_ready(self) -> None:
        result = validate({"name": "Ari", "email": "ari@example.com", "category": "Billing"})
        self.assertTrue(result.ok)
        self.assertIsNone(result.focus_key)


if __name__ == "__main__":
    unittest.main(verbosity=2)
