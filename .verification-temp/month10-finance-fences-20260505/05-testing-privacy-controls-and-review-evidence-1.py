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