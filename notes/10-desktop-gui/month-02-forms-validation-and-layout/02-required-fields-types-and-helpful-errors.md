# 02 - Required Fields, Types, and Helpful Errors

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why required fields need explicit validation.
- Normalize text before storing it.
- Validate a small email-like value without pretending to solve all email rules.
- Return multiple clear errors from one form submission.
- Write validation code that can be tested without Tkinter.

## 🧠 Layman Explanation

A form can look complete while still containing unusable data. A user might leave the name blank, type spaces into the note, choose an unsupported priority, or enter an email without an `@` sign.

Validation is the checkpoint between "the user typed something" and "the program trusts this record." Helpful validation does not scold. It tells the user what to fix.

> Mental model: validation is the front desk that checks the paperwork before it enters the filing cabinet.

## 🌍 Why This Matters

Professional desktop tools often create records that other people rely on. Bad form data can lead to missed callbacks, duplicate work, broken reports, incorrect labels, or privacy leaks. Clear validation protects the workflow and reduces support noise.

For beginner GUI apps, the strongest habit is to validate with plain Python functions first. Then the GUI callback can simply display the result.

## 📚 Concept Walkthrough

| Validation Idea | Plain Meaning | Example |
|---|---|---|
| Required field | Must not be blank | Name is required |
| Normalization | Clean safe formatting differences | Strip surrounding spaces |
| Type check | Value must fit a category | Priority must be `low`, `normal`, or `high` |
| Range or length check | Value must stay within limits | Note must be 120 characters or fewer |
| Error collection | Return all useful problems | Show name and email issues together |

## 💻 Code Example: Validate a Contact Ticket

```python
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
        return ValidationResult(ticket=None, errors=tuple(errors))

    return ValidationResult(
        ticket=ContactTicket(name=name, email=email, priority=priority, note=note),
        errors=(),
    )


def main() -> None:
    result = validate_ticket(" Ari  Silva ", "ARI@EXAMPLE.COM", "Normal", "  Needs callback. ")
    if result.is_valid():
        print(result.ticket)
    else:
        print("\n".join(result.errors))


if __name__ == "__main__":
    main()
```

## 🧪 Code Example: Test Normal and Bad Input

```python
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
```

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Stopping at the first error | User fixes one issue at a time slowly | Collect all useful field errors |
| Using vague messages | User cannot recover | Say which field failed and why |
| Overclaiming email validation | False confidence | Use simple checks and explain the limit |
| Forgetting normalization | Duplicate-looking records differ | Strip and collapse safe whitespace |
| Returning strings sometimes and records other times | Confusing caller code | Use a clear result object |

## 💡 Reminder

Validation is not about proving the user is wrong. It is about helping the record become safe enough for the app to use.

## 🧼 Clean-Code Lens

- Keep validation functions pure.
- Use constants for allowed choices.
- Use a result object instead of raising for normal form mistakes.
- Normalize only safe formatting differences.
- Keep error text specific and user-facing.

## 🧪 Practice Tasks

1. Add a `department` value with allowed choices of `sales`, `support`, and `billing`.
2. Add a test that rejects an unsupported department.
3. Change the note length limit to 200 characters and update the tests.
4. Add a rule that names must be at least two characters after trimming.
5. Write one error message that helps without blaming the user.

## ✅ Knowledge Check

1. Why should validation collect multiple errors when possible?
2. What is the purpose of normalization?
3. Why does the email helper use a simple "looks like" check instead of promising full validation?
4. What makes `ValidationResult` easier to use than returning mixed types?
5. Why should validation be testable without a GUI window?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: allowed set, normalized department, ContactTicket field
END

TASK 2
BEGIN
  CONSIDER: invalid input, expected error text, is_valid false
END

TASK 3
BEGIN
  CONSIDER: boundary value 200, value 201, updated message
END

TASK 4
BEGIN
  CONSIDER: len(name), after normalize_text, field-specific error
END

TASK 5
BEGIN
  CONSIDER: field name, accepted example, calm wording
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: faster correction, consistent storage, realistic scope, explicit contract, deterministic tests
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 built-in exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [TkDocs: Entry widgets](https://tkdocs.com/tutorial/widgets.html#entry)

## 🧭 Takeaways

- Required fields need explicit checks.
- Helpful validation returns clear, field-specific messages.
- Normalization reduces harmless formatting variation.
- Simple email checks should be described honestly.
- A pure validation layer makes the GUI safer and easier to test.
