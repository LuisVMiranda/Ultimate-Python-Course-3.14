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
