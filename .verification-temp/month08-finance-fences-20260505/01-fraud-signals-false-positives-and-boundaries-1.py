from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
import re

MONEY_PLACES = Decimal("0.01")
TRANSACTION_ID_RE = re.compile(r"^TXN-[0-9]{4}$")


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    account_id: str
    occurred_on: date
    merchant: str
    amount: Decimal
    channel: str


def parse_money(raw: str, field: str) -> Decimal:
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError(f"{field} must be decimal text")
    if "," in raw or "$" in raw:
        raise ValueError(f"{field} must not include currency formatting")
    try:
        amount = Decimal(raw).quantize(MONEY_PLACES)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{field} must be decimal text") from exc
    if amount <= Decimal("0.00"):
        raise ValueError(f"{field} must be positive")
    return amount


def parse_transaction_id(raw: str) -> str:
    clean = raw.strip().upper()
    if not TRANSACTION_ID_RE.fullmatch(clean):
        raise ValueError("transaction_id must look like TXN-0001")
    return clean


def build_transaction(
    transaction_id: str,
    account_id: str,
    occurred_on: str,
    merchant: str,
    amount: str,
    channel: str,
) -> Transaction:
    clean_account = account_id.strip().upper()
    if not clean_account.startswith("ACCT-"):
        raise ValueError("account_id must start with ACCT-")

    clean_merchant = " ".join(merchant.strip().split()).title()
    if len(clean_merchant) < 3:
        raise ValueError("merchant must be descriptive")

    clean_channel = channel.strip().lower()
    if clean_channel not in {"card", "transfer", "atm", "online"}:
        raise ValueError("channel must be card, transfer, atm, or online")

    return Transaction(
        transaction_id=parse_transaction_id(transaction_id),
        account_id=clean_account,
        occurred_on=date.fromisoformat(occurred_on),
        merchant=clean_merchant,
        amount=parse_money(amount, "amount"),
        channel=clean_channel,
    )


def high_amount_signal(transaction: Transaction, threshold: Decimal) -> str | None:
    if transaction.amount >= threshold:
        return f"review: amount {transaction.amount} is at or above {threshold}"
    return None


example = build_transaction(
    "txn-0001",
    "acct-demo-1",
    "2026-05-05",
    "fictional electronics shop",
    "845.25",
    "card",
)
print(example)
print(high_amount_signal(example, Decimal("500.00")))
