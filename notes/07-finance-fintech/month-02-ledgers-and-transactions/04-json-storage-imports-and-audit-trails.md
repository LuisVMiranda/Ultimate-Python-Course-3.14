# JSON Storage, Imports, And Audit Trails

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Store fictional ledger transactions in local JSON.
- Load records through a validation boundary.
- Preserve import metadata for auditability.
- Avoid unsafe assumptions about file contents.
- Write simple import tests with temporary workspace files.

## 🧠 Layman Explanation

Saving a ledger to a file is like putting the notebook in a folder. Importing it later is like opening the folder and checking that every page still follows the rules before trusting it.

> Key mental model: file loading is not trust; it is the start of validation.

JSON is readable and useful for beginner projects, but it does not enforce your finance rules by itself. Your program must still check dates, transaction types, signs, and required fields.

## 🌍 Why This Matters

Many finance tools begin as file-based workflows: exported transactions, budget snapshots, ledger backups, or audit bundles. Professional systems add databases, permissions, and controls later, but the habit remains the same: validate at boundaries and keep metadata about where data came from.

| Storage Concern | Good Beginner Rule | Why It Helps |
|---|---|---|
| File path | Read only the path the user chose | Avoid surprising side effects. |
| Format | Expect a list of transaction objects | Reject unclear structures. |
| Metadata | Record import time and source name | Make reports easier to audit. |
| Privacy | Avoid printing raw notes by default | Reduce accidental exposure. |

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Serialization | Turning objects into file data | Writing JSON |
| Deserialization | Turning file data into objects | Reading JSON |
| Boundary validation | Checking data when it enters the system | Importing records safely |
| Audit metadata | Context about data origin | Source file, import count, generated time |

## 💻 Code Example

```python
from dataclasses import dataclass
from datetime import date, datetime, UTC
from decimal import Decimal
import json
from pathlib import Path

MONEY_PLACES = Decimal("0.01")


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    posted_on: date
    transaction_type: str
    category: str
    description: str
    amount: Decimal


def transaction_from_mapping(raw: dict[str, str]) -> Transaction:
    required = {"transaction_id", "posted_on", "transaction_type", "category", "description", "amount"}
    missing = sorted(required - raw.keys())
    if missing:
        raise ValueError(f"missing fields: {', '.join(missing)}")

    item = Transaction(
        transaction_id=raw["transaction_id"],
        posted_on=date.fromisoformat(raw["posted_on"]),
        transaction_type=raw["transaction_type"],
        category=raw["category"],
        description=raw["description"],
        amount=Decimal(raw["amount"]).quantize(MONEY_PLACES),
    )
    if item.transaction_type == "expense" and item.amount >= Decimal("0.00"):
        raise ValueError("expense amount must be negative")
    if item.transaction_type == "income" and item.amount <= Decimal("0.00"):
        raise ValueError("income amount must be positive")
    return item


def load_ledger(path: Path) -> tuple[list[Transaction], dict[str, str]]:
    raw_data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw_data, list):
        raise ValueError("ledger file must contain a list")

    transactions = [transaction_from_mapping(item) for item in raw_data]
    metadata = {
        "source_file": path.name,
        "imported_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "transaction_count": str(len(transactions)),
    }
    return transactions, metadata
```

The loader validates the shape and money signs before returning transactions. In a real application, you would also decide how to handle duplicate IDs and larger import files.

## ⚠️ Common Mistakes

- Treating JSON fields as trusted just because the file was local.
- Loading data and calculating reports in the same function.
- Storing money as JSON numbers instead of strings.
- Printing entire imported records in logs.
- Forgetting import metadata, which makes later questions harder to answer.

## 💡 Reminder

Every file import is a boundary: parse, validate, then summarize.

## 🧼 Clean-Code Lens

- Keep `load_ledger()` focused on reading and validation.
- Store money values as strings in JSON to preserve decimal intent.
- Use UTF-8 explicitly when reading and writing examples.
- Return metadata instead of scattering print statements through the loader.

## 🧪 Practice Tasks

1. Create a fictional JSON file with two income transactions and three expenses.
2. Add a duplicate transaction ID check.
3. Add a validation rule for blank descriptions.
4. Write a short import summary that prints only count, source file, and net balance.

## ✅ Knowledge Check

1. Why should JSON money values be stored as strings?
2. What does boundary validation mean during file import?
3. Why is import metadata useful?
4. What should the loader do if the JSON root is not a list?
5. Why should raw transaction notes not be printed by default?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: Decimal string input, avoid JSON float ambiguity
END

CHECK 2
BEGIN
  CONSIDER: parse, validate, reject before reports
END

CHECK 3
BEGIN
  CONSIDER: source, time, count, audit trail
END

CHECK 4
BEGIN
  CONSIDER: ValueError, clear message, no partial trust
END

CHECK 5
BEGIN
  CONSIDER: privacy, minimization, financial notes
END
```

## 🔗 Resources

- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)

## 🧭 Takeaways

- File storage does not replace validation.
- Store money as strings when using JSON.
- Import metadata helps humans review reports later.
- Keep loaders separate from calculations and printing.
