# 06 - Contact And Invoice Manager Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Plan a small data-centered Python project.
- Combine dataclasses, validation, JSON, CSV, and tests.
- Keep input/output separate from business logic.
- Define quality gates for a contact and invoice manager.
- Build a portfolio-ready beginner capstone without overcomplicating it.

## 🧠 Layman Explanation

The capstone is a small office assistant. It keeps a contact list, records invoice lines, saves the data, and exports a report.

The goal is not to build a full accounting system. The goal is to show that you can model data clearly, reject bad input, store records safely, and test important behavior.

> Mental model: a professional beginner project is small, useful, and trustworthy.

## 🌍 Why This Matters

This project connects beginner Python to real job tasks:

- Cleaning customer records.
- Validating spreadsheet imports.
- Saving structured application data.
- Calculating invoice totals correctly.
- Writing tests around business rules.
- Explaining tradeoffs in a `README.md`.

Hiring managers and teammates care less about huge feature lists and more about whether the project is understandable, safe, and maintainable.

## 📚 Project Scope

| Area | Required | Not Required Yet |
|---|---|---|
| Contacts | Add, list, save, load | Full search engine |
| Invoices | Add line items and totals | Tax law or payment processing |
| Storage | JSON app data | Database |
| Exchange | CSV import/export for lines | Excel formatting |
| Interface | CLI menu or simple command functions | GUI |
| Quality | Unit tests for core logic | Full CI pipeline |

## 🗂️ Suggested Project Layout

```text
contact_invoice_manager/
  app.py
  models.py
  validation.py
  storage.py
  csv_tools.py
  test_models.py
  test_validation.py
  test_storage.py
  data/
    app-data.json
```

Keep the first version small. A finished small project is better than an unfinished giant project.

## 💻 Core Model Shape

```python
from dataclasses import dataclass, field
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class Contact:
    contact_id: str
    name: str
    email: str
    company: str = ""


@dataclass(frozen=True, slots=True)
class InvoiceLine:
    description: str
    quantity: int
    unit_price: Decimal

    def total(self) -> Decimal:
        return self.unit_price * self.quantity


@dataclass(slots=True)
class InvoiceDraft:
    invoice_id: str
    contact_id: str
    lines: list[InvoiceLine] = field(default_factory=list)

    def add_line(self, line: InvoiceLine) -> None:
        self.lines.append(line)

    def total(self) -> Decimal:
        return sum((line.total() for line in self.lines), Decimal("0.00"))
```

This model is enough to build useful behavior without hiding logic inside the menu.

## 🧪 Minimum Tests

Start with behavior that must never silently break:

```python
import unittest
from decimal import Decimal


class InvoiceLineTests(unittest.TestCase):
    def test_line_total_uses_quantity_and_unit_price(self) -> None:
        line = InvoiceLine(
            description="Support session",
            quantity=3,
            unit_price=Decimal("40.00"),
        )

        self.assertEqual(line.total(), Decimal("120.00"))


class InvoiceDraftTests(unittest.TestCase):
    def test_empty_invoice_total_is_zero(self) -> None:
        invoice = InvoiceDraft(invoice_id="I-1001", contact_id="C-1001")

        self.assertEqual(invoice.total(), Decimal("0.00"))


if __name__ == "__main__":
    unittest.main()
```

Add validation, JSON conversion, and CSV parsing tests before expanding features.

## 🧭 Build Plan

| Step | Build | Prove It Works |
|---|---|---|
| 1 | `Contact`, `InvoiceLine`, `InvoiceDraft` | Model tests |
| 2 | Validation functions | Accepted and rejected input tests |
| 3 | JSON conversion functions | Round-trip tests |
| 4 | CSV import/export functions | Temporary file tests |
| 5 | CLI menu or command functions | Manual smoke test plus focused unit tests |
| 6 | README | Explain run, test, data, and privacy notes |

## 🔐 Security, Privacy, And Correctness Requirements

| Requirement | Reason |
|---|---|
| Use fake sample contacts | Avoid exposing real personal data |
| Validate imported rows | CSV files are external input |
| Use `Decimal` for invoice values | Avoid float surprises |
| Reject empty names and invalid quantities | Keep saved data trustworthy |
| Avoid printing full saved files in errors | Reduce privacy leakage |
| Keep destructive operations out of this capstone | Learners are practicing storage, not file cleanup |

## 🎓 Degree-Level Extension: Capstone Evaluation Rubric

A university-level capstone is judged by design evidence, not only by whether the happy path runs.

| Criterion | Strong Evidence |
|---|---|
| Model clarity | Records, identifiers, required fields, optional fields, and invariants are documented. |
| Boundary safety | User input, JSON files, and CSV rows are validated before construction. |
| Money correctness | Invoice-like values use `Decimal`, preserve exact totals, and reject invalid quantities. |
| Persistence design | JSON includes a schema version and load errors are handled intentionally. |
| Import/export reliability | CSV parsing reports rejected rows without corrupting trusted data. |
| Tests | Tests cover construction, validation, totals, load/save conversion, and malformed input. |
| Privacy | Logs and errors avoid full private records and sensitive file contents. |

### Architecture Review Prompt

```text
CAPSTONE DESIGN REVIEW
Trusted data models:
Untrusted boundaries:
Validation rules:
Storage format and schema version:
CSV import/export policy:
Money precision policy:
Known limitations:
Tests that prove the risky parts:
```

This gives an instructor, interviewer, or teammate evidence that the learner understands the design, not just the syntax.

## ⚠️ Common Mistakes

- Trying to build authentication, databases, PDFs, and web screens in the first version.
- Letting the menu directly edit raw dictionaries everywhere.
- Saving invalid data and hoping the loader can fix it later.
- Using `float` for invoice totals.
- Writing CSV parsing without header checks.
- Keeping all code in one long file after the model grows.
- Skipping tests because the project "looks simple."

## 💡 Reminder

Finish the reliable core first: model, validate, store, test, then polish.

## 🧼 Clean-Code Lens

- `models.py` should define records and close calculations.
- `validation.py` should clean and reject boundary input.
- `storage.py` should know JSON, not menu choices.
- `csv_tools.py` should know CSV rows, not user prompts.
- `app.py` should coordinate actions without hiding business rules.
- Tests should focus on behavior that protects data correctness.

## 🧪 Advanced Practice Lab

Before building the final capstone, write an instructor-style acceptance checklist.

| Feature Area | Minimum Evidence | Strong Evidence |
|---|---|---|
| Contact model | Valid contact can be created | Invalid contact reports specific problems |
| Invoice lines | Totals use `Decimal` | Reconciliation catches mismatched totals |
| JSON storage | Save/load round trip works | Unsupported schema version fails clearly |
| CSV import | Valid rows are imported | Rejected rows are counted and explained |
| Privacy | README mentions private data | Logs avoid full contact and invoice dumps |
| Tests | Core functions are tested | Boundary, malformed-file, and capstone flow tests exist |

Treat this checklist like a grading rubric. If a feature has no evidence, it is not complete yet, even if it works once during manual testing.

## 🧪 Practice Tasks

1. Create the suggested project files.
2. Implement the three core model classes.
3. Add validation for contact ID, email, quantity, and money text.
4. Save and load contacts through JSON with a schema version.
5. Import invoice lines from CSV and export a summary CSV.
6. Write a `README.md` that explains how to run the app and tests.

## ✅ Knowledge Check

1. Why is this capstone intentionally small?
2. Which module should know about JSON file structure?
3. Why should validation be reused across CLI, JSON, and CSV data?
4. What tests should be written before polishing the menu?
5. What privacy note belongs in the project README?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: app, models, validation, storage, csv_tools, tests, data folder
END

TASK 2
BEGIN
  CONSIDER: dataclass, Decimal, default_factory, total method
END

TASK 3
BEGIN
  CONSIDER: required text, C- ID, @ email, positive quantity, Decimal parsing
END

TASK 4
BEGIN
  CONSIDER: schema version, contact_to_data, contact_from_data, missing file
END

TASK 5
BEGIN
  CONSIDER: DictReader, headers, row numbers, DictWriter, Decimal as string
END

TASK 6
BEGIN
  CONSIDER: setup, run command, test command, fake data, data file warning
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: finishable scope, storage module, shared boundary, model validation storage csv tests, fake contacts
END
```

## 🧑‍🏫 Seminar Discussion Prompts

Use these prompts before final submission:

1. Which capstone behavior would be most dangerous if it silently accepted bad data?
2. What should the program do when JSON loads successfully but has the wrong schema version?
3. What evidence proves invoice totals are exact and auditable?
4. Which functions would you show in a job interview to demonstrate clean boundaries?
5. Which known limitation is acceptable for version one, and which limitation would block release?

Learners should answer with references to their own files, tests, and README. A claim without evidence should become a new task.

## 🔗 Resources

- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)

## 🧭 Takeaways

- The capstone proves data modeling, validation, storage, exchange, and tests.
- Keep the first version small enough to finish well.
- Use `Decimal` for invoice-like values.
- Treat JSON and CSV as external input.
- A clear project layout makes the code easier to test and explain.
