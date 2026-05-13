# 03 - Type Hints And Validation Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the difference between type hints and validation.
- Add useful type hints to beginner project functions.
- Validate user input before creating trusted records.
- Understand the beginner impact of Python 3.14 deferred annotations.
- Write small tests for validation behavior.

## 🧠 Layman Explanation

Type hints are labels on storage boxes. Validation is checking what someone actually put inside the box.

If a box says "invoices," that label helps everyone understand where it should go. But someone can still put a sandwich in the box. The label did not physically stop them. Your program still needs checks at the door.

> Mental model: type hints explain intent; validation enforces rules.

## 🌍 Why This Matters

Professional Python code often receives data from users, files, APIs, forms, spreadsheets, or databases. That outside data is not trustworthy just because the program wants it to be correct.

Type hints help:

- Readers understand expected values.
- Editors offer better completion.
- Static analysis tools find suspicious code.
- Tests and refactors stay easier to reason about.

Validation protects:

- User input from menus and prompts.
- JSON loaded from disk.
- CSV rows from spreadsheets.
- Money-like values and quantities.
- Required fields such as names and emails.

## 📚 Hint Versus Check

| Tool | What It Does | What It Does Not Do |
|---|---|---|
| Type hint | Communicates intended type | Guarantee runtime input is correct |
| `ValueError` | Rejects invalid value | Decide the whole program design |
| Dataclass | Gives data a named shape | Validate every field automatically |
| Unit test | Proves expected behavior | Replace careful input handling |
| Static checker | Finds likely mistakes before running | Understand every business rule |

## 💻 Validation Before Construction

```python
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Contact:
    contact_id: str
    name: str
    email: str
    company: str = ""


def clean_required_text(raw: str, field_name: str) -> str:
    cleaned = raw.strip()
    if not cleaned:
        raise ValueError(f"{field_name} is required.")
    return cleaned


def clean_email(raw: str) -> str:
    email = clean_required_text(raw, "Email").lower()
    if "@" not in email or email.startswith("@") or email.endswith("@"):
        raise ValueError("Email must look like name@example.com.")
    return email


def create_contact(contact_id: str, name: str, email: str, company: str = "") -> Contact:
    return Contact(
        contact_id=clean_required_text(contact_id, "Contact ID"),
        name=clean_required_text(name, "Name"),
        email=clean_email(email),
        company=company.strip(),
    )
```

The dataclass represents a trusted contact. The validation functions protect the boundary where raw strings enter the program.

## 🧪 Testing Validation

```python
import unittest


class ContactValidationTests(unittest.TestCase):
    def test_valid_contact_is_cleaned(self) -> None:
        contact = create_contact(" C-1001 ", " Ada ", "ADA@example.com ")

        self.assertEqual(contact.contact_id, "C-1001")
        self.assertEqual(contact.email, "ada@example.com")

    def test_empty_name_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            create_contact("C-1002", "   ", "grace@example.com")

    def test_invalid_email_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            create_contact("C-1003", "Grace", "not-an-email")


if __name__ == "__main__":
    unittest.main()
```

These tests check behavior, not implementation details.

## 🧠 Python 3.14 Annotation Note

Python 3.14 changes how annotations are evaluated. In normal beginner code, this mostly means type hints become cheaper and forward references are easier. For now, keep the rule simple:

| Beginner Rule | Why |
|---|---|
| Use hints for readability | They help humans and tools understand intent |
| Do not parse raw `__annotations__` yourself | Python 3.14 has newer annotation behavior |
| Use validation functions for runtime checks | Hints alone do not reject bad external data |
| Learn `annotationlib` later when introspection matters | Most beginner projects do not need it |

## 🎓 Degree-Level Extension: Static Contracts Versus Runtime Truth

Type hints are a static contract: they tell readers and tools what should be true. Runtime validation checks what actually arrived.

| Situation | Type Hint Helps? | Runtime Validation Needed? | Reason |
|---|---:|---:|---|
| Internal helper receives known values | Yes | Sometimes | Tests may be enough |
| User enters terminal text | Yes | Yes | `input()` always starts as text |
| JSON file is loaded | Yes | Yes | File contents may be old or malformed |
| CSV row is imported | Yes | Yes | Every cell arrives as text |
| Function returns a constructed dataclass | Yes | Less often | Constructor can enforce rules |

### Boundary Classification Example

```python
def classify_value_source(source_name: str) -> str:
    external_sources = {"user", "json", "csv", "network", "environment"}
    if source_name in external_sources:
        return "validate at boundary"
    return "document with type hints and tests"
```

The point is not that this exact function belongs in production. The point is learning to ask where truth enters the system.

### Academic Checkpoint

For each function in a project, label it as one of these:

- **Boundary function:** receives untrusted data and validates it.
- **Domain function:** assumes trusted model values and applies business rules.
- **Storage function:** converts trusted data to or from a storage format.
- **Presentation function:** formats data for humans.

Mixing all four roles in one function is a design smell.

## ⚠️ Common Mistakes

- Assuming `name: str` rejects an empty string.
- Treating `quantity: int` as proof that a CSV cell is already an integer.
- Putting validation only in the menu, then forgetting JSON and CSV imports.
- Catching `ValueError` and continuing with bad data.
- Writing one giant validation function that handles every model in the app.

## 🔐 Security Notes

Validation is a security habit, not only a correctness habit.

| Boundary | Risk | Safer Habit |
|---|---|---|
| User input | Empty or misleading values | Strip and reject invalid data |
| JSON file | Corrupt or edited data | Check shape and required fields |
| CSV file | Spreadsheet formulas or wrong columns | Treat cells as text and validate |
| Logs | Private data leakage | Avoid printing full records |
| Future web form | Untrusted public input | Validate again on the server side |

## 💡 Reminder

Every place where outside data enters your program is a validation boundary.

## 🧼 Clean-Code Lens

- Keep validators small and named after one rule.
- Return cleaned values instead of mutating global state.
- Raise specific, helpful errors for invalid values.
- Validate before creating trusted dataclass records.
- Test both accepted and rejected values.
- Reuse validators across CLI, JSON, and CSV paths.

## 🧪 Advanced Practice Lab

Take one function from the capstone and classify its role before writing code.

| Function Idea | Likely Role | Evidence Needed |
|---|---|---|
| `parse_invoice_row(row)` | Boundary | Tests for missing columns and bad numbers |
| `calculate_invoice_total(lines)` | Domain | Tests for exact `Decimal` totals |
| `contact_to_json(contact)` | Storage | Tests for JSON-compatible shape |
| `format_contact(contact)` | Presentation | Tests for readable text without private over-sharing |

Then write one paragraph explaining why type hints alone are not enough for the boundary function. A strong explanation mentions that CSV and JSON data are external, text-shaped, and not guaranteed to follow the program's internal model.

## 🧪 Practice Tasks

1. Write `clean_required_text(raw, field_name)` for non-empty strings.
2. Write `clean_positive_int(raw, field_name)` for quantities.
3. Write `clean_contact_id(raw)` that requires IDs to start with `C-`.
4. Add tests for valid and invalid quantity values.
5. Explain why type hints and validation should work together.

## ✅ Knowledge Check

1. What is the difference between a type hint and validation?
2. Why should validation happen before creating a trusted dataclass?
3. What changed about annotations in Python 3.14 at a high level?
4. Why should JSON and CSV imports use the same validation rules as user input?
5. What makes a validation test useful?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: strip, empty check, ValueError, return cleaned text
END

TASK 2
BEGIN
  CONSIDER: int conversion, ValueError, greater than zero
END

TASK 3
BEGIN
  CONSIDER: strip, uppercase policy, startswith C-, stable ID
END

TASK 4
BEGIN
  CONSIDER: valid number, zero, negative, non-number string
END

TASK 5
BEGIN
  CONSIDER: human intent, tool support, runtime boundary, external data
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: label vs check, trusted construction, deferred annotations, shared boundary, accepted and rejected cases
END
```

## 🧑‍🏫 Seminar Discussion Prompts

Discuss these with examples from the capstone:

1. Why does `list[InvoiceLine]` help readers but not prove a CSV file contains valid invoice lines?
2. Which function should be responsible for turning raw text into trusted `Decimal` values?
3. How does Python 3.14's deferred annotation behavior affect advanced introspection, and why should beginner validation avoid relying on it?
4. What is the difference between "this function accepts a string" and "this string is a valid email"?
5. How can tests and type hints work together without pretending they solve the same problem?

The best answers identify program boundaries first, then choose type hints, validation, and tests as separate tools.

## 🔗 Resources

- [Python 3.14 `typing` documentation](https://docs.python.org/3.14/library/typing.html)
- [Python 3.14 `annotationlib` documentation](https://docs.python.org/3.14/library/annotationlib.html)
- [What is new in Python 3.14: deferred annotations](https://docs.python.org/3.14/whatsnew/3.14.html#pep-649-pep-749-deferred-evaluation-of-annotations)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Type hints document intent; validation enforces rules.
- Python 3.14 changes annotation evaluation, but beginner code can keep using normal hints.
- Validate all external data, including files.
- Small validators are easier to reuse and test.
- Good tests include both successful and rejected inputs.
