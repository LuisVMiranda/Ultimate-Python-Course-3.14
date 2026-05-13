# 01 - Data Modeling For Real Programs

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain data modeling in everyday language.
- Identify records, fields, identifiers, and rules in a real workflow.
- Choose basic Python containers for simple structured data.
- Separate data decisions from display and storage decisions.
- Spot privacy and correctness risks in beginner data projects.

## 🧠 Layman Explanation

Data modeling means deciding what information your program cares about and how that information fits together.

Imagine organizing a small office. You do not throw every paper into one drawer. You separate contacts, invoices, notes, and receipts. Then you decide what each paper must contain: a contact needs a name and email; an invoice needs a customer and line items.

> Mental model: before Python can help with information, you must decide what the information means.

## 🌍 Why This Matters

Most professional Python work is not just "doing math" or "printing text." It is moving information through a system without losing meaning.

Data modeling appears in:

- Customer relationship tools.
- Billing and invoice systems.
- Data imports from spreadsheets.
- Web APIs that receive JSON.
- Automation scripts that turn files into reports.
- Testing tools that compare expected records with actual records.

If the model is unclear, the code becomes a pile of special cases. If the model is clear, validation, storage, testing, and refactoring become much easier.

## 📚 Core Vocabulary

| Idea | Plain Meaning | Contact/Invoice Example |
|---|---|---|
| Entity | A thing your program tracks | Contact, invoice, invoice line |
| Field | One piece of information | Email address, due date, quantity |
| Identifier | A stable label for one record | `contact_id`, `invoice_id` |
| Invariant | A rule that should always be true | Quantity must be greater than zero |
| Relationship | How records connect | An invoice belongs to one contact |
| Representation | The Python shape you choose | Dictionary, dataclass, list, tuple |

## 💻 Start With A Plain Dictionary

A dictionary is useful when you are first discovering the shape of your data:

```python
def make_contact(contact_id: str, name: str, email: str) -> dict[str, str]:
    clean_name = name.strip()
    clean_email = email.strip().lower()

    if not contact_id.strip():
        raise ValueError("Contact ID is required.")
    if not clean_name:
        raise ValueError("Contact name is required.")
    if "@" not in clean_email:
        raise ValueError("Contact email must contain @.")

    return {
        "contact_id": contact_id.strip(),
        "name": clean_name,
        "email": clean_email,
    }


contact = make_contact("C-1001", " Ada Lovelace ", "ADA@example.com")
print(contact["name"])
```

This is not the final design for a larger program, but it teaches a good habit: clean and validate data before the rest of the program trusts it.

## 🧭 Model Before You Store

Storage is where information lives. Modeling is what the information means.

| Question | Modeling Concern | Storage Concern |
|---|---|---|
| What fields does a contact need? | Model | No |
| Should empty names be allowed? | Model | No |
| Should the file be JSON or CSV? | No | Storage |
| Should invoice totals use `Decimal`? | Model | Partly |
| Should records be saved with indentation? | No | Storage |

Do not start by asking, "What file format should I use?" Start by asking, "What data must be correct?"

## 🔐 Security And Privacy Notes

Contacts and invoices can contain private information: names, email addresses, billing details, and business relationships. Even a beginner project should model safer habits.

| Risk | Example | Safer Habit |
|---|---|---|
| Over-sharing logs | Printing every customer email during debugging | Print counts or IDs instead |
| Weak identifiers | Using a person's name as the only key | Use stable IDs like `C-1001` |
| Invalid money values | Accepting negative quantity | Validate before storing |
| Hidden data loss | Reusing the same ID by accident | Check duplicates before adding |
| Confused formats | Treating CSV rows as trusted | Validate every imported row |

## 🎓 Degree-Level Extension: Invariants and Data Lifecycles

A model is not only a collection of fields. It is also a set of rules about how records are born, changed, stored, and retired.

| Lifecycle Stage | Question | Example Rule |
|---|---|---|
| Create | What must be true before a record exists? | Contact needs a non-empty ID, name, and email |
| Update | Which fields may change? | Email can change; stable ID should not |
| Store | What shape is safe to save? | Only JSON-compatible values |
| Load | What must be checked before trusting old data? | Required keys and schema version |
| Delete or archive | What evidence should remain? | Invoice records may need audit history |

The word **invariant** means a rule that should remain true whenever the record is valid. For example, an invoice line with quantity `0` should not exist in the trusted part of the program.

### Model Review Example

```python
def validate_contact_record(record: dict[str, object]) -> list[str]:
    problems: list[str] = []

    contact_id = record.get("contact_id")
    name = record.get("name")
    email = record.get("email")

    if not isinstance(contact_id, str) or not contact_id.strip():
        problems.append("contact_id is required")
    if not isinstance(name, str) or not name.strip():
        problems.append("name is required")
    if not isinstance(email, str) or "@" not in email:
        problems.append("email must contain @")

    return problems
```

Returning a list of problems is useful for imports because one record may have several issues. Raising an exception is useful when a single invalid record should stop the operation. The model decision comes before the Python mechanism.

### Design Review Questions

- Which rules must always be true?
- Which fields can change after creation?
- Which identifier stays stable when display text changes?
- What happens to old stored records after the model evolves?
- Which fields are private enough that they should not appear in logs?

## ⚠️ Common Mistakes

- Starting with file saving before deciding required fields.
- Using a list when records need lookup by ID.
- Storing money-like values as `float`.
- Mixing display text with the saved data model.
- Letting invalid input enter the program and hoping to fix it later.
- Treating imported files as safe just because they are local.

## 💡 Reminder

A good model makes bad data harder to accept and good data easier to use.

## 🧼 Clean-Code Lens

- Name records after business ideas: `Contact`, `Invoice`, `InvoiceLine`.
- Use stable identifiers instead of display names as keys.
- Keep validation near the boundary where data enters the program.
- Keep formatting separate from the stored record.
- Use dictionaries for early discovery, then move to dataclasses when the shape stabilizes.
- Avoid hidden global lists that every function can mutate.

## 🧪 Advanced Practice Lab

Design a model brief for a small freelance billing system. Do not write the full program yet. Produce design evidence first:

| Deliverable | What To Include |
|---|---|
| Entity list | Contact, invoice, invoice line, payment status, and any relationship between them |
| Invariant list | Rules that must always be true, such as positive quantities and non-empty identifiers |
| Privacy note | Which fields should not appear in logs or screenshots |
| Change scenario | What happens if a contact changes email after invoices already exist |
| Storage note | Which parts would save well as JSON and which would export well as CSV |

A strong answer explains tradeoffs. For example, using a customer's email as an identifier looks convenient until the email changes. A stable `contact_id` is less human-friendly, but it protects relationships over time.

## 🧪 Practice Tasks

1. Write down the fields needed for a contact record.
2. Write down the fields needed for an invoice line.
3. Decide which fields are required and which are optional.
4. Add duplicate-ID checking to a list of contact dictionaries.
5. Explain why invoice totals should not use `float`.

## ✅ Knowledge Check

1. What is data modeling in plain language?
2. Why should a contact have a stable identifier?
3. What is the difference between a field and an invariant?
4. Why is storage format a separate decision from the data model?
5. What privacy risk can appear when printing contact data during debugging?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: contact_id, name, email, company, required vs optional
END

TASK 2
BEGIN
  CONSIDER: description, quantity, unit_price, line total
END

TASK 3
BEGIN
  CONSIDER: empty strings, optional company, positive quantity
END

TASK 4
BEGIN
  CONSIDER: set of IDs, check before append, helpful error
END

TASK 5
BEGIN
  CONSIDER: binary floating point, Decimal, cents, auditability
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: meaning before code, stable lookup, rule, storage boundary, private data
END
```

## 🧑‍🏫 Seminar Discussion Prompts

Use these prompts in a study group, instructor review, or portfolio reflection:

1. A learner wants to use customer email as the contact ID. What breaks when a customer changes email?
2. A CSV import has 1,000 rows and 12 invalid rows. Should the program reject the whole file, skip the bad rows, or ask for manual review?
3. Which fields in the contact/invoice model are private enough that they should be hidden from debug logs?
4. How would the model change if invoices can be partially paid?
5. Which business rule belongs in validation code, and which belongs only in display or reporting code?

The expected answer is not one sentence. Learners should defend the decision with correctness, privacy, and future-change arguments.

## 🔗 Resources

- [Python 3.14 Tutorial: Data Structures](https://docs.python.org/3.14/tutorial/datastructures.html)
- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)

## 🧭 Takeaways

- Data modeling is deciding what information means.
- Required fields and rules should be clear before storage code.
- Stable identifiers make records easier to update safely.
- Contacts and invoices deserve privacy-aware handling.
- Clear models reduce messy conditionals later.
