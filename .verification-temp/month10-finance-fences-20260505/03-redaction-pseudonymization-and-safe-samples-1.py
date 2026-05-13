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