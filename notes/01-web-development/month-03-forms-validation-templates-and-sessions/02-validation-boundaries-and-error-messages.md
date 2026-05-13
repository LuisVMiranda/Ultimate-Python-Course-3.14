# Validation Boundaries And Error Messages

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Turn raw form values into a validated application command.
- Report validation errors without exposing internal details.
- Use allowlists for fields such as job status.
- Keep validation logic testable and independent from HTML rendering.

## 🧠 Layman Explanation

Validation is the checklist at the door. A form may contain a company name, role, status, URL, and notes, but your app must check whether those values are complete, reasonable, and safe before it lets them into storage.

> Key mental model: validation turns messy outside text into trusted inside data.

## 🌍 Why This Matters

Business apps often fail quietly when validation is weak. A job tracker with blank company names, impossible statuses, oversized notes, or malformed links becomes hard to search and trust. Worse, unsafe validation can create security problems when data is later rendered, logged, exported, or used in redirects.

Good validation is not about blaming the user. It is about making the system predictable.

## 📚 Concept Walkthrough

| Validation Concern | Example Failure | Safer Rule |
|---|---|---|
| Required text | Blank company | Strip whitespace and reject empty values. |
| Length | 50,000-character notes field | Set a realistic maximum. |
| Allowed values | `status=admin` | Use an allowlist such as `applied`, `interview`, `offer`, `rejected`. |
| URL-like text | `javascript:alert(1)` | Accept only `http://` or `https://` links when links are allowed. |
| Error messages | Raw traceback in browser | Show clear user-level messages. |
| Storage command | Raw dictionary | Use a small validated dataclass. |

## 💻 Code Example

This validator accepts raw strings and returns either a validated command or field-specific errors.

```python
from dataclasses import dataclass
from urllib.parse import urlsplit


ALLOWED_STATUSES = {"applied", "interview", "offer", "rejected"}


@dataclass(frozen=True)
class ApplicationCommand:
    company: str
    role: str
    status: str
    posting_url: str
    notes: str


@dataclass(frozen=True)
class ValidationResult:
    command: ApplicationCommand | None
    errors: dict[str, str]


def clean_text(value: str, max_length: int) -> str:
    cleaned = " ".join(value.strip().split())
    if len(cleaned) > max_length:
        raise ValueError(f"Must be {max_length} characters or fewer.")
    return cleaned


def validate_posting_url(value: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        return ""

    parts = urlsplit(cleaned)
    if parts.scheme not in {"http", "https"} or not parts.netloc:
        raise ValueError("Use a complete http or https URL.")
    return cleaned


def validate_application(fields: dict[str, str]) -> ValidationResult:
    errors: dict[str, str] = {}

    try:
        company = clean_text(fields.get("company", ""), 80)
        if not company:
            errors["company"] = "Company is required."
    except ValueError as exc:
        company = ""
        errors["company"] = str(exc)

    try:
        role = clean_text(fields.get("role", ""), 80)
        if not role:
            errors["role"] = "Role is required."
    except ValueError as exc:
        role = ""
        errors["role"] = str(exc)

    status = fields.get("status", "").strip()
    if status not in ALLOWED_STATUSES:
        errors["status"] = "Choose a known application status."

    try:
        posting_url = validate_posting_url(fields.get("posting_url", ""))
    except ValueError as exc:
        posting_url = ""
        errors["posting_url"] = str(exc)

    try:
        notes = clean_text(fields.get("notes", ""), 500)
    except ValueError as exc:
        notes = ""
        errors["notes"] = str(exc)

    if errors:
        return ValidationResult(command=None, errors=errors)

    return ValidationResult(
        command=ApplicationCommand(company, role, status, posting_url, notes),
        errors={},
    )


result = validate_application(
    {
        "company": "  Northwind  ",
        "role": "Backend Developer",
        "status": "interview",
        "posting_url": "https://example.com/jobs/backend",
        "notes": "Follow up next Monday.",
    }
)
print(result.command)
```

`urlsplit()` helps inspect a URL, but it does not decide whether the URL is safe for your business rule. Your validator still owns that rule.

## ⚠️ Common Mistakes

- Validating only in the browser and trusting that the server will receive valid data.
- Allowing arbitrary status values because the form dropdown only showed valid choices.
- Showing Python exception text directly to the user.
- Treating URL parsing as complete URL safety.
- Storing data first and cleaning it later.

## 💡 Reminder

Every server-side route that accepts input needs its own validation path.

## 🧼 Clean-Code Lens

- Return validation results instead of raising for expected user mistakes.
- Raise or log internally only for unexpected programmer errors.
- Keep validation functions pure so tests can call them directly.
- Use allowlists for categorical values.
- Store validated dataclasses, not raw request dictionaries.

## 🧪 Practice Tasks

1. Add a `location` field with a maximum length of 80 characters.
2. Reject status values that are not in `ALLOWED_STATUSES`.
3. Write examples for blank company, oversized notes, and invalid URL.
4. Explain why a browser dropdown does not replace server-side validation.

## ✅ Knowledge Check

1. What boundary does validation protect?
2. Why should job status use an allowlist?
3. Why is `urlsplit()` not enough by itself?
4. What kind of message should a user see after a normal validation mistake?
5. Why is a dataclass useful after validation succeeds?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: outside request, inside application state
END

QUESTION 2
BEGIN
  LOOK_AT: known workflow states, prevent unexpected values
END

QUESTION 3
BEGIN
  WATCH: parsing versus business safety, scheme allowlist
END

QUESTION 4
BEGIN
  USE: clear field message, no traceback, no internals
END

QUESTION 5
BEGIN
  CONSIDER: named fields, trusted command, testability
END
```

## 🔗 Resources

- [Python 3.14 `urllib.parse` documentation](https://docs.python.org/3.14/library/urllib.parse.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [OWASP Input Validation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)

## 🧭 Takeaways

- Server-side validation is mandatory even when the browser has form controls.
- Use allowlists for known categories.
- Keep validation independent from templates and storage.
- Show user-level errors, not internal exception details.
