# Privacy Mental Models and Sensitive Financial Fields

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain privacy engineering in plain language.
- Identify sensitive financial fields in a small dataset.
- Record a field inventory with purpose and retention notes.
- Avoid treating a privacy review as legal, tax, banking, or investment advice.

## 🧠 Layman Explanation

Privacy-minded design is like packing for a trip with a strict luggage limit. If you bring every item you own, you have more to lose, more to inspect, and more to explain. If you bring only what the trip needs, the whole journey is easier to protect.

In finance software, "luggage" means data: names, account labels, balances, merchants, transaction notes, device hints, report files, and derived risk signals.

> Key mental model: every extra field is extra responsibility.

## 🌍 Why This Matters

Financial data can reveal how a person lives. Even a fictional-looking transaction row can expose habits, health clues, location patterns, income timing, family responsibilities, or financial stress.

A professional Python tool should make these questions easy to answer:

| Privacy Question | Engineering Translation | Example |
|---|---|---|
| What do we collect? | Field inventory | `customer_name`, `account_id`, `amount` |
| Why do we collect it? | Purpose note | "Monthly category totals" |
| Who sees it? | Sharing boundary | Local analyst report, support queue, vendor export |
| How long does it stay? | Retention rule | 30, 90, or 365 days |
| What leaves the system? | Export schema | Redacted JSON summary |

This lesson is educational, not legal advice. Real compliance programs depend on jurisdiction, contracts, company policy, regulators, and legal review.

## 📚 Concept Walkthrough

| Concept | Plain Meaning | Finance Example |
|---|---|---|
| Direct identifier | A field that points to a person or account directly | Full name, email, account number |
| Sensitive financial field | Data that can expose money behavior or risk | Balance, transaction amount, merchant |
| Operational metadata | Data about how a record was created or processed | import file, row number, reviewer |
| Derived signal | A computed label from raw data | `high_spend_flag`, `review_reason` |
| Purpose | The specific reason a field is needed | "Reconcile imported statement rows" |

## 💻 Code Example

The first privacy tool is not fancy. It is a field inventory.

```python
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


FIELD_CLASSIFICATIONS = {
    "customer_name": "direct identifier",
    "customer_email": "direct identifier",
    "account_id": "financial identifier",
    "transaction_id": "operational identifier",
    "posted_date": "financial activity",
    "merchant": "financial activity",
    "amount": "financial value",
    "category": "derived business label",
    "review_reason": "derived signal",
}


@dataclass(frozen=True)
class FieldInventory:
    field_name: str
    classification: str
    purpose: str
    retention_days: int
    shared_with: str


def classify_field(field_name: str) -> str:
    normalized = field_name.strip().lower()
    return FIELD_CLASSIFICATIONS.get(normalized, "unknown - needs review")


def build_inventory(
    field_names: Iterable[str],
    purpose: str,
    retention_days: int,
    shared_with: str,
) -> list[FieldInventory]:
    if not purpose.strip():
        raise ValueError("purpose is required for a privacy inventory")
    if retention_days < 1:
        raise ValueError("retention_days must be positive")

    return [
        FieldInventory(
            field_name=name,
            classification=classify_field(name),
            purpose=purpose,
            retention_days=retention_days,
            shared_with=shared_with,
        )
        for name in field_names
    ]


def summarize_inventory(inventory: Iterable[FieldInventory]) -> dict[str, int]:
    summary: dict[str, int] = {}
    for item in inventory:
        summary[item.classification] = summary.get(item.classification, 0) + 1
    return summary


if __name__ == "__main__":
    fields = ["customer_name", "account_id", "amount", "category", "notes"]
    inventory = build_inventory(
        fields,
        purpose="monthly finance report for fictional local records",
        retention_days=90,
        shared_with="local analyst report only",
    )
    print(summarize_inventory(inventory))
```

The code does three professional things:

- It refuses to create an inventory without a purpose.
- It makes unknown fields visible instead of silently ignoring them.
- It separates classification from reporting, so the rules can be tested.

## ⚠️ Common Mistakes

- Treating financial data as harmless because it is "just CSV."
- Keeping names and account IDs in reports that only need totals.
- Calling a dataset anonymous when it is only masked or pseudonymized.
- Writing privacy notes in prose but not in code, tests, or generated evidence.
- Letting unknown fields pass through exports without review.

## 💡 Reminder

Before writing a finance data export, ask: "Which fields do I truly need for this purpose?"

## 🧼 Clean-Code Lens

- Keep field classification rules in one place.
- Use explicit categories instead of vague labels like `private`.
- Fail fast when purpose or retention rules are missing.
- Return structured inventory records instead of loose strings.
- Treat unknown fields as review work, not as safe defaults.

## 🧪 Practice Tasks

1. Add `phone_number`, `device_id`, and `balance` to the classification map.
2. Create an inventory for a fictional reconciliation report that keeps data for 30 days.
3. Print every field classified as `unknown - needs review`.
4. Explain which fields should not appear in a public dashboard.

## ✅ Knowledge Check

1. Why is an extra field an extra responsibility?
2. What is the difference between a direct identifier and a derived signal?
3. Why should unknown fields be flagged instead of exported silently?
4. What does a purpose note help reviewers understand?
5. Why is this lesson not legal or financial advice?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: direct identifier, device metadata, financial value
  WATCH: vague labels
END

TASK 2
BEGIN
  CONSIDER: purpose, retention_days, shared_with
  WATCH: missing purpose
END

TASK 3
BEGIN
  LOOP: inventory items
  IF classification equals unknown review label
  OUTPUT: field name
END

TASK 4
BEGIN
  CONSIDER: names, emails, account ids, transaction notes
  WATCH: derived signals that still expose behavior
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 typing support](https://docs.python.org/3.14/library/typing.html)
- [NIST Privacy Framework](https://www.nist.gov/privacy-framework)
- [FTC Privacy and Security business guidance](https://www.ftc.gov/business-guidance/privacy-security)

## 🧭 Takeaways

- Privacy starts with knowing what fields exist.
- Financial data can be sensitive even when it is not a password or secret.
- Purpose, retention, and sharing boundaries should be visible in code and reports.
- Unknown fields should trigger review before export.
