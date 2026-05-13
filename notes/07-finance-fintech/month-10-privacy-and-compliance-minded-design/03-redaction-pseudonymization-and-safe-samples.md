# Redaction, Pseudonymization, and Safe Samples

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain redaction and pseudonymization without overstating them.
- Mask account-like values for learner-safe review samples.
- Create stable pseudonymous IDs with a supplied salt.
- Avoid calling protected samples anonymous when they are not anonymous.

## 🧠 Layman Explanation

Redaction is like covering part of a receipt before showing it to someone. Pseudonymization is like replacing a person's name with a consistent nickname. Both reduce exposure, but neither magically makes the data harmless.

If the same pseudonymous ID appears across many records, someone may still infer behavior.

> Key mental model: protected samples are lower-risk, not risk-free.

## 🌍 Why This Matters

Finance teams often need examples for debugging, support tickets, training, dashboards, or audit evidence. Copying raw customer records into those places is a serious mistake.

Professional sample-building should be explicit:

| Technique | What It Does | What It Does Not Do |
|---|---|---|
| Redaction | Removes or replaces sensitive content | Preserve full analytical detail |
| Masking | Shows a small safe part of a value | Prove the person cannot be reidentified |
| Pseudonymization | Replaces identity with a stable token | Make data anonymous by itself |
| Aggregation | Combines rows into totals | Protect tiny groups automatically |

## 📚 Concept Walkthrough

| Field | Safer Sample Form | Reason |
|---|---|---|
| `customer_name` | `[redacted]` | Name is not needed for most reviews |
| `account_id` | `****1234` | Last digits may help support matching |
| `customer_id` | `cust_2b91c0...` | Stable token supports grouping |
| `amount` | Keep if needed, bucket if not | Amount may be needed for reconciliation |
| `merchant` | General category | Merchant can reveal habits |

## 💻 Code Example

This example creates a safe sample row. It uses SHA-256 for a stable pseudonymous token, but it still treats the output as sensitive.

```python
from __future__ import annotations

import hashlib


def mask_account(account_id: str) -> str:
    cleaned = "".join(character for character in account_id if character.isalnum())
    if len(cleaned) < 4:
        return "[masked]"
    return f"****{cleaned[-4:]}"


def pseudonymous_id(raw_id: str, salt: str) -> str:
    if not raw_id.strip():
        raise ValueError("raw_id is required")
    if len(salt) < 12:
        raise ValueError("salt must be at least 12 characters for this demo")

    digest = hashlib.sha256(f"{salt}:{raw_id}".encode("utf-8")).hexdigest()
    return f"cust_{digest[:12]}"


def redact_sample_row(row: dict[str, str], salt: str) -> dict[str, str]:
    return {
        "customer_ref": pseudonymous_id(row["customer_id"], salt),
        "account_mask": mask_account(row["account_id"]),
        "month": row["month"],
        "category": row["category"],
        "amount": row["amount"],
        "currency": row["currency"],
        "review_note": "[redacted]",
    }


if __name__ == "__main__":
    sample_row = {
        "customer_id": "C-1001",
        "customer_name": "Mina Park",
        "account_id": "ACCT-987654321",
        "month": "2026-04",
        "category": "Groceries",
        "amount": "82.14",
        "currency": "USD",
        "review_note": "called about card replacement",
    }
    print(redact_sample_row(sample_row, salt="training-salt-2026"))
```

This example is intentionally simple. In real systems, salt management, access control, rotation, logging, and legal review all matter.

## ⚠️ Common Mistakes

- Saying data is anonymous just because names are removed.
- Reusing the same pseudonymization salt across unrelated exports without review.
- Leaving free-text notes in "safe" samples.
- Showing too many last digits of an account-like identifier.
- Hashing low-entropy values without a salt and assuming the result is private.

## 💡 Reminder

Pseudonymized finance data can still be sensitive because patterns can identify people.

## 🧼 Clean-Code Lens

- Put redaction rules in named functions.
- Fail if required identifiers or salts are missing.
- Keep free-text fields out of samples unless they have a specific reviewed purpose.
- Label output as redacted or pseudonymized, not anonymous.
- Test the exact fields allowed in sample output.

## 🧪 Practice Tasks

1. Add a function that replaces merchant names with broad categories.
2. Reject output if `customer_name` appears in the redacted sample.
3. Add a `sample_type` metadata field with the value `pseudonymized_redacted`.
4. Explain why this sample should still be stored carefully.

## ✅ Knowledge Check

1. What is the difference between redaction and pseudonymization?
2. Why is pseudonymized data not automatically anonymous?
3. Why should free-text notes be treated carefully?
4. What does a salt add to the pseudonymous ID example?
5. Why should output labels avoid overstating privacy protection?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  MAP: merchant to category
  FALLBACK: other
  WATCH: overly specific labels
END

TASK 2
BEGIN
  CHECK: output keys
  IF customer_name exists
  RAISE: validation error
END

TASK 3
BEGIN
  ADD: metadata
  SET: sample_type
END

TASK 4
BEGIN
  CONSIDER: patterns, repeated ids, amounts, categories
  WATCH: false anonymity claim
END
```

## 🔗 Resources

- [Python 3.14 `hashlib`](https://docs.python.org/3.14/library/hashlib.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [NIST Privacy Framework](https://www.nist.gov/privacy-framework)
- [FTC Privacy and Security business guidance](https://www.ftc.gov/business-guidance/privacy-security)

## 🧭 Takeaways

- Redaction removes or replaces sensitive details.
- Pseudonymization supports repeated analysis but does not guarantee anonymity.
- Safe samples should have explicit labels and tests.
- Free-text notes are often the riskiest fields in finance datasets.
