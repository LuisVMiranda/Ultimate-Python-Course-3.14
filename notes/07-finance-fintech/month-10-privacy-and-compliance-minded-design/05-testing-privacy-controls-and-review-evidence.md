# Testing Privacy Controls and Review Evidence

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Write tests for privacy controls in finance data tools.
- Check that forbidden fields do not appear in exports.
- Verify redaction and retention behavior with deterministic fixtures.
- Produce review evidence without claiming compliance certification.

## 🧠 Layman Explanation

A privacy promise without a test is like a locked door no one has checked. It may work, but you do not know until someone tries the handle.

Testing privacy controls means checking the exact behavior that protects data: forbidden fields are excluded, account IDs are masked, unknown fields are flagged, and retention plans do not silently delete anything.

> Key mental model: privacy requirements should become assertions.

## 🌍 Why This Matters

Finance teams need evidence. A manager, reviewer, auditor, or teammate may ask, "How do we know the report does not include names?" The best answer is not "I think it does not." The best answer is a small deterministic test and a generated report that shows the rule.

| Privacy Control | Test Assertion |
|---|---|
| Minimized report schema | Output keys equal approved allowlist |
| Redacted sample | `customer_name` is absent and account is masked |
| Unknown field review | Unknown fields produce warnings |
| Retention dry run | Output says `would_delete`, not actual deletion |
| Evidence metadata | Report includes purpose and generated timestamp |

## 📚 Concept Walkthrough

| Testing Idea | Plain Meaning | Useful In Privacy Work |
|---|---|---|
| Fixture | Small known input | Fictional transaction rows |
| Assertion | A fact the code must satisfy | Name is not exported |
| Negative test | Proves something does not happen | Raw account ID is absent |
| Regression test | Protects against future breakage | Schema cannot expand silently |

## 💻 Code Example

This test suite protects a minimized report function from accidental field expansion.

```python
from __future__ import annotations

import unittest


APPROVED_EXPORT_FIELDS = {"month", "category", "total", "currency"}
FORBIDDEN_EXPORT_FIELDS = {"customer_name", "customer_email", "account_id", "private_note"}


def build_export(row: dict[str, str]) -> dict[str, str]:
    return {
        "month": row["month"],
        "category": row["category"],
        "total": row["amount"],
        "currency": row["currency"],
    }


def validate_export_schema(export: dict[str, str]) -> None:
    keys = set(export)
    if keys != APPROVED_EXPORT_FIELDS:
        raise AssertionError(f"unexpected export fields: {sorted(keys)}")
    forbidden = keys & FORBIDDEN_EXPORT_FIELDS
    if forbidden:
        raise AssertionError(f"forbidden fields exported: {sorted(forbidden)}")


class PrivacyControlTests(unittest.TestCase):
    def test_export_uses_exact_approved_schema(self) -> None:
        raw_row = {
            "customer_name": "Mina Park",
            "account_id": "ACCT-100",
            "month": "2026-04",
            "category": "Groceries",
            "amount": "82.14",
            "currency": "USD",
            "private_note": "support call",
        }

        export = build_export(raw_row)

        validate_export_schema(export)
        self.assertNotIn("customer_name", export)
        self.assertNotIn("account_id", export)

    def test_schema_validator_rejects_extra_sensitive_field(self) -> None:
        export = {
            "month": "2026-04",
            "category": "Groceries",
            "total": "82.14",
            "currency": "USD",
            "account_id": "ACCT-100",
        }

        with self.assertRaises(AssertionError):
            validate_export_schema(export)


if __name__ == "__main__":
    unittest.main()
```

The second test is important. It proves the validator catches a privacy regression.

## ⚠️ Common Mistakes

- Testing only happy paths and never checking forbidden output.
- Asserting that a report "looks right" without checking exact keys.
- Using real customer data as test fixtures.
- Creating screenshots as evidence while leaving raw CSV exports untested.
- Treating passing tests as legal compliance certification.

## 💡 Reminder

Good privacy tests include negative assertions: sensitive fields should not be there.

## 🧼 Clean-Code Lens

- Keep fixtures fictional, tiny, and deterministic.
- Test exact output schemas for privacy-sensitive exports.
- Include failure tests for unsafe extra fields.
- Separate validation from rendering.
- Store evidence reports as structured JSON when possible.

## 🧪 Practice Tasks

1. Add a test that rejects `customer_email` in the export.
2. Add a test that verifies an account mask starts with `****`.
3. Add a test for a retention decision with `legal_hold=True`.
4. Explain why passing tests are not the same as legal compliance.

## ✅ Knowledge Check

1. Why should privacy requirements become assertions?
2. What is a negative test?
3. Why should test fixtures be fictional?
4. Why is exact schema checking useful for privacy exports?
5. What is the limit of a passing privacy test suite?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CREATE: export with customer_email
  EXPECT: schema validation failure
END

TASK 2
BEGIN
  CALL: mask function
  ASSERT: prefix and safe length
END

TASK 3
BEGIN
  BUILD: record with legal_hold true
  EXPECT: action keep
END

TASK 4
BEGIN
  CONSIDER: law, policy, jurisdiction, human review
  WATCH: overclaiming
END
```

## 🔗 Resources

- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [NIST Privacy Framework](https://www.nist.gov/privacy-framework)
- [FTC Privacy and Security business guidance](https://www.ftc.gov/business-guidance/privacy-security)

## 🧭 Takeaways

- Privacy controls need tests, not just promises.
- Exact schema tests catch accidental field expansion.
- Negative tests prove sensitive fields stay out.
- Evidence reports support review but do not certify compliance by themselves.
