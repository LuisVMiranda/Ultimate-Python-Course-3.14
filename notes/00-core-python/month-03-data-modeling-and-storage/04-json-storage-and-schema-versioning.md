# 04 - JSON Storage And Schema Versioning

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why JSON is useful for beginner project storage.
- Convert dataclass records to JSON-friendly dictionaries.
- Load JSON defensively with shape checks.
- Add a simple schema version to saved files.
- Avoid unsafe serialization habits such as trusting arbitrary files.

## 🧠 Layman Explanation

JSON is like a labeled storage box that many programs can read. It stores simple values such as text, numbers, lists, and dictionaries.

But a storage box can still contain the wrong papers. Your program should check the label, open the box carefully, and confirm that the contents match what it expects.

> Mental model: JSON stores data, but your code is responsible for trusting it carefully.

## 🌍 Why This Matters

JSON appears in command-line tools, web APIs, configuration files, saved app state, test fixtures, and automation scripts. It is readable enough for humans and structured enough for programs.

For the contact and invoice manager, JSON is a good default for saved application state:

- Contacts need named fields.
- Invoices contain nested line items.
- A file can store a version number.
- Tests can compare dictionaries before writing files.

## 📚 JSON Storage Map

| Python Value | JSON Shape | Notes |
|---|---|---|
| `str` | string | Good for IDs, names, emails |
| `int` | number | Good for quantities |
| `Decimal` | string | Store money-like values as text |
| dataclass | object | Convert with your own function |
| `list[Contact]` | array | Validate each item when loading |
| schema version | number or string | Helps future migrations |

## 💻 Convert A Contact To JSON Data

```python
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Contact:
    contact_id: str
    name: str
    email: str
    company: str = ""


def contact_to_data(contact: Contact) -> dict[str, str]:
    return {
        "contact_id": contact.contact_id,
        "name": contact.name,
        "email": contact.email,
        "company": contact.company,
    }


def contact_from_data(data: dict[str, object]) -> Contact:
    contact_id = data.get("contact_id")
    name = data.get("name")
    email = data.get("email")
    company = data.get("company", "")

    if not isinstance(contact_id, str):
        raise ValueError("Contact ID must be text.")
    if not isinstance(name, str):
        raise ValueError("Contact name must be text.")
    if not isinstance(email, str):
        raise ValueError("Contact email must be text.")
    if not isinstance(company, str):
        raise ValueError("Contact company must be text.")

    return create_contact(contact_id, name, email, company)
```

This code intentionally converts through validation instead of trusting the file.

## 💾 Save And Load A Contact File

```python
import json
from pathlib import Path


SCHEMA_VERSION = 1


def save_contacts(path: Path, contacts: list[Contact]) -> None:
    payload = {
        "schema_version": SCHEMA_VERSION,
        "contacts": [contact_to_data(contact) for contact in contacts],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, indent=2, sort_keys=True),
        encoding="utf-8",
    )


def load_contacts(path: Path) -> list[Contact]:
    if not path.exists():
        return []

    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON in {path.name}.") from error

    if not isinstance(payload, dict):
        raise ValueError("Contact file must contain a JSON object.")
    if payload.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("Unsupported contact file schema version.")

    raw_contacts = payload.get("contacts")
    if not isinstance(raw_contacts, list):
        raise ValueError("Contact file must contain a contacts list.")

    contacts: list[Contact] = []
    for item in raw_contacts:
        if not isinstance(item, dict):
            raise ValueError("Every contact must be a JSON object.")
        contacts.append(contact_from_data(item))

    return contacts
```

This is still a beginner-friendly storage function. Later, larger applications may use atomic writes, backups, migrations, and databases.

## 🧭 Why Add A Schema Version?

A schema is the shape of your saved data. Versioning helps when that shape changes.

| Change | Without Version | With Version |
|---|---|---|
| Add `company` field | Old files may confuse code | Loader can provide a default |
| Rename `email` to `primary_email` | Hard to diagnose | Loader can reject or migrate |
| Add invoice records | File shape becomes ambiguous | Version explains expected shape |
| Change money storage | Totals may load incorrectly | Migration can convert safely |

## 🎓 Degree-Level Extension: Migration as a Contract

Stored data outlives code. That means every saved file becomes a contract with the future version of your program.

| Change | Compatibility Risk | Migration Strategy |
|---|---|---|
| Add optional field | Low | Fill default when loading |
| Rename field | Medium | Accept old name and write new name |
| Change type | High | Convert carefully or reject with explanation |
| Remove required field | High | Archive old data or provide migration notes |
| Split one record into several records | Very high | Write explicit migration tests |

### Migration Example

```python
def migrate_contact_document(document: dict[str, object]) -> dict[str, object]:
    version = document.get("schema_version", 1)

    if version == 1:
        contact = document.get("contact")
        if not isinstance(contact, dict):
            raise ValueError("Version 1 document must contain a contact object")
        contact.setdefault("company", None)
        return {"schema_version": 2, "contact": contact}

    if version == 2:
        return document

    raise ValueError(f"Unsupported schema version: {version}")
```

The migration is intentionally small and explicit. A professional project would test each supported old version.

### Design Review Questions

- Which schema versions does this program promise to read?
- What defaults are safe for newly added fields?
- Which migrations could lose information?
- How will tests prove old files still load?
- What error should users see when a file is too new or unsupported?

## ⚠️ Common Mistakes

- Saving dataclasses directly without deciding the file shape.
- Loading JSON and assuming every key exists.
- Using `pickle` for untrusted saved data.
- Storing `Decimal` money values as floats.
- Ignoring schema changes until old files break.
- Printing full contact or invoice files in logs.

## 🔐 Security And Reliability Notes

JSON is safer than many binary serialization formats for beginner projects, but a JSON file can still be malformed, edited, incomplete, or private.

| Risk | Safer Habit |
|---|---|
| Corrupt JSON | Catch `json.JSONDecodeError` and show a helpful message |
| Wrong shape | Check object, list, and field types |
| Sensitive contents | Do not upload sample files with real contacts |
| Partial writes | Keep backups for important user data |
| Future changes | Store a schema version |

## 💡 Reminder

Loading data is user input by another name. Validate it.

## 🧼 Clean-Code Lens

- Keep model-to-data conversion in small functions.
- Keep JSON reading and writing separate from menu code.
- Store `Decimal` values as strings, then parse them back with validation.
- Include a schema version before your first migration problem appears.
- Raise helpful errors at the boundary.
- Avoid logging full saved files when they contain private information.

## 🧪 Advanced Practice Lab

Create a migration test plan for a saved contact file.

| Version | Stored Shape | Expected Loader Behavior |
|---|---|---|
| 1 | Contact has ID, name, and email | Add `company: None` during migration |
| 2 | Contact has ID, name, email, and company | Load without migration |
| 99 | Unknown future version | Reject with a clear unsupported-version error |
| Missing version | Old file from before versioning | Treat as version 1 only if the shape is safe |

Write the test names before writing the migration code. This keeps the compatibility promise visible and prevents the loader from becoming a vague pile of special cases.

## 🧪 Practice Tasks

1. Write `contact_to_data(contact)` for a `Contact` dataclass.
2. Write `contact_from_data(data)` with type checks.
3. Add `schema_version` to a saved JSON payload.
4. Write a loader that returns an empty list when the file is missing.
5. Explain why `pickle` is not the right beginner default for untrusted project files.

## ✅ Knowledge Check

1. Why is JSON useful for beginner project storage?
2. Why should `Decimal` values be stored as text in JSON?
3. What problem does a schema version solve?
4. Why should a loader check the type of the top-level JSON value?
5. What should a program do when a JSON file is invalid?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: dict with text fields, no display formatting
END

TASK 2
BEGIN
  CONSIDER: isinstance checks, required fields, create_contact reuse
END

TASK 3
BEGIN
  CONSIDER: payload object, schema_version key, contacts list
END

TASK 4
BEGIN
  CONSIDER: Path.exists, empty list, no traceback for first run
END

TASK 5
BEGIN
  CONSIDER: arbitrary object loading risk, trusted data only, JSON readability
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: readable structured text, Decimal string, future shape changes, defensive load, helpful error
END
```

## 🔗 Resources

- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 Tutorial: Reading and Writing Files](https://docs.python.org/3.14/tutorial/inputoutput.html#reading-and-writing-files)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `decimal` documentation](https://docs.python.org/3.14/library/decimal.html)

## 🧭 Takeaways

- JSON stores simple structured data well.
- Dataclasses should be converted to explicit JSON-friendly shapes.
- Loaders must validate file shape and field types.
- Schema versions make future changes safer.
- Saved project files may contain private data.
