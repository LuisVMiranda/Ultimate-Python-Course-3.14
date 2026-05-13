from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from dataclasses import asdict, dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import re
import shutil
import unittest

MONEY_PLACES = Decimal("0.01")
HIGH_AMOUNT_THRESHOLD = Decimal("750.00")
DAILY_COUNT_THRESHOLD = 4
DAILY_TOTAL_THRESHOLD = Decimal("1200.00")
TRANSACTION_ID_RE = re.compile(r"^TXN-[0-9]{4}$")
REQUIRED_COLUMNS = {"transaction_id", "account_id", "occurred_on", "merchant", "amount", "channel"}


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    account_id: str
    occurred_on: date
    merchant: str
    amount: Decimal
    channel: str


@dataclass(frozen=True)
class DailyFeatures:
    account_id: str
    occurred_on: date
    transaction_count: int
    total_amount: Decimal
    largest_amount: Decimal


@dataclass(frozen=True)
class ReviewFlag:
    subject_id: str
    account_id: str
    reason_code: str
    severity: str
    explanation: str


def parse_money(raw: object, field: str) -> Decimal:
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError(f"{field} must be decimal text")
    if "," in raw or "$" in raw:
        raise ValueError(f"{field} must not include currency formatting")
    try:
        value = Decimal(raw).quantize(MONEY_PLACES)
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{field} must be decimal text") from exc
    if value <= Decimal("0.00"):
        raise ValueError(f"{field} must be positive")
    return value


def parse_transaction_id(raw: object) -> str:
    if not isinstance(raw, str):
        raise ValueError("transaction_id must be text")
    clean = raw.strip().upper()
    if not TRANSACTION_ID_RE.fullmatch(clean):
        raise ValueError("transaction_id must look like TXN-0001")
    return clean


def parse_account_id(raw: object) -> str:
    if not isinstance(raw, str):
        raise ValueError("account_id must be text")
    clean = raw.strip().upper()
    if not clean.startswith("ACCT-") or len(clean) < 7:
        raise ValueError("account_id must start with ACCT-")
    return clean


def parse_channel(raw: object) -> str:
    if not isinstance(raw, str):
        raise ValueError("channel must be text")
    clean = raw.strip().lower()
    if clean not in {"card", "transfer", "atm", "online"}:
        raise ValueError("channel must be card, transfer, atm, or online")
    return clean


def parse_transaction(row: dict[str, str], row_number: int) -> Transaction:
    try:
        merchant = " ".join(row["merchant"].strip().split()).title()
        if len(merchant) < 3:
            raise ValueError("merchant must be descriptive")
        return Transaction(
            transaction_id=parse_transaction_id(row["transaction_id"]),
            account_id=parse_account_id(row["account_id"]),
            occurred_on=date.fromisoformat(row["occurred_on"]),
            merchant=merchant,
            amount=parse_money(row["amount"], "amount"),
            channel=parse_channel(row["channel"]),
        )
    except (KeyError, ValueError) as exc:
        raise ValueError(f"row {row_number}: {exc}") from exc


def load_transactions(path: Path) -> list[Transaction]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = set(reader.fieldnames or [])
        missing = REQUIRED_COLUMNS - fieldnames
        if missing:
            raise ValueError(f"missing required columns: {sorted(missing)}")
        return [parse_transaction(row, row_number) for row_number, row in enumerate(reader, start=2)]


def build_daily_features(transactions: list[Transaction]) -> list[DailyFeatures]:
    grouped: dict[tuple[str, date], list[Transaction]] = defaultdict(list)
    for transaction in transactions:
        grouped[(transaction.account_id, transaction.occurred_on)].append(transaction)

    features: list[DailyFeatures] = []
    for (account_id, occurred_on), rows in sorted(grouped.items()):
        amounts = [row.amount for row in rows]
        features.append(
            DailyFeatures(
                account_id=account_id,
                occurred_on=occurred_on,
                transaction_count=len(rows),
                total_amount=sum(amounts, Decimal("0.00")),
                largest_amount=max(amounts),
            )
        )
    return features


def high_amount_rule(transaction: Transaction) -> ReviewFlag | None:
    if transaction.amount < HIGH_AMOUNT_THRESHOLD:
        return None
    return ReviewFlag(
        subject_id=transaction.transaction_id,
        account_id=transaction.account_id,
        reason_code="HIGH_AMOUNT_REVIEW",
        severity="medium",
        explanation=f"Amount {transaction.amount} is at or above {HIGH_AMOUNT_THRESHOLD}.",
    )


def online_high_amount_rule(transaction: Transaction) -> ReviewFlag | None:
    if transaction.channel != "online" or transaction.amount < HIGH_AMOUNT_THRESHOLD:
        return None
    return ReviewFlag(
        subject_id=transaction.transaction_id,
        account_id=transaction.account_id,
        reason_code="ONLINE_HIGH_AMOUNT_REVIEW",
        severity="high",
        explanation="Online transaction also meets the high-amount review threshold.",
    )


def daily_velocity_rule(features: DailyFeatures) -> ReviewFlag | None:
    if features.transaction_count < DAILY_COUNT_THRESHOLD and features.total_amount < DAILY_TOTAL_THRESHOLD:
        return None
    return ReviewFlag(
        subject_id=f"{features.account_id}:{features.occurred_on.isoformat()}",
        account_id=features.account_id,
        reason_code="DAILY_VELOCITY_REVIEW",
        severity="medium",
        explanation=(
            f"{features.transaction_count} transactions totaling {features.total_amount} "
            f"on {features.occurred_on.isoformat()}."
        ),
    )


def collect_flags(transactions: list[Transaction]) -> list[ReviewFlag]:
    flags: list[ReviewFlag] = []
    for transaction in transactions:
        for rule in (high_amount_rule, online_high_amount_rule):
            flag = rule(transaction)
            if flag is not None:
                flags.append(flag)
    for features in build_daily_features(transactions):
        flag = daily_velocity_rule(features)
        if flag is not None:
            flags.append(flag)
    return sorted(flags, key=lambda flag: (flag.account_id, flag.reason_code, flag.subject_id))


def mask_identifier(identifier: str, visible: int = 4) -> str:
    clean = identifier.strip().upper()
    if len(clean) <= visible:
        return "*" * len(clean)
    return f"{'*' * (len(clean) - visible)}{clean[-visible:]}"


def build_report(flags: list[ReviewFlag]) -> dict[str, object]:
    queue = [
        {
            "masked_subject": mask_identifier(flag.subject_id),
            "masked_account": mask_identifier(flag.account_id),
            "reason_code": flag.reason_code,
            "severity": flag.severity,
            "explanation": flag.explanation,
        }
        for flag in flags
    ]
    return {
        "report_type": "educational_suspicious_transaction_review",
        "limits": [
            "Flags are review prompts, not fraud conclusions.",
            "The report uses fictional local data only.",
            "The tool is not a banking, legal, compliance, or law-enforcement system.",
        ],
        "thresholds": {
            "high_amount": str(HIGH_AMOUNT_THRESHOLD),
            "daily_count": DAILY_COUNT_THRESHOLD,
            "daily_total": str(DAILY_TOTAL_THRESHOLD),
        },
        "flag_count": len(queue),
        "queue": queue,
    }


def write_report(report: dict[str, object], path: Path) -> None:
    path.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")


def run(input_path: Path, output_path: Path) -> dict[str, object]:
    transactions = load_transactions(input_path)
    report = build_report(collect_flags(transactions))
    write_report(report, output_path)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Flag fictional transactions for educational review.")
    parser.add_argument("--input", required=True, type=Path, help="Path to fictional transaction CSV.")
    parser.add_argument("--output", required=True, type=Path, help="Path for minimized JSON report.")
    args = parser.parse_args(argv)
    run(args.input, args.output)
    return 0


class SuspiciousTransactionCapstoneTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workdir = Path(".verification-temp/month08-capstone-fixture")
        if self.workdir.exists():
            shutil.rmtree(self.workdir)
        self.workdir.mkdir(parents=True)

    def tearDown(self) -> None:
        if self.workdir.exists():
            shutil.rmtree(self.workdir)

    def write_csv(self, rows: list[dict[str, str]]) -> Path:
        path = self.workdir / "transactions.csv"
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=sorted(REQUIRED_COLUMNS))
            writer.writeheader()
            writer.writerows(rows)
        return path

    def test_capstone_flags_high_amount_and_daily_velocity(self) -> None:
        input_path = self.write_csv(
            [
                {
                    "transaction_id": "TXN-0001",
                    "account_id": "ACCT-DEMO-1",
                    "occurred_on": "2026-05-05",
                    "merchant": "Fictional Market",
                    "amount": "100.00",
                    "channel": "card",
                },
                {
                    "transaction_id": "TXN-0002",
                    "account_id": "ACCT-DEMO-1",
                    "occurred_on": "2026-05-05",
                    "merchant": "Fictional Electronics",
                    "amount": "800.00",
                    "channel": "online",
                },
                {
                    "transaction_id": "TXN-0003",
                    "account_id": "ACCT-DEMO-1",
                    "occurred_on": "2026-05-05",
                    "merchant": "Fictional Cafe",
                    "amount": "150.00",
                    "channel": "card",
                },
                {
                    "transaction_id": "TXN-0004",
                    "account_id": "ACCT-DEMO-1",
                    "occurred_on": "2026-05-05",
                    "merchant": "Fictional Pharmacy",
                    "amount": "200.00",
                    "channel": "card",
                },
            ]
        )
        output_path = self.workdir / "report.json"

        report = run(input_path, output_path)

        self.assertEqual(report["flag_count"], 3)
        reason_codes = {item["reason_code"] for item in report["queue"]}
        self.assertEqual(
            reason_codes,
            {"HIGH_AMOUNT_REVIEW", "ONLINE_HIGH_AMOUNT_REVIEW", "DAILY_VELOCITY_REVIEW"},
        )
        saved = json.loads(output_path.read_text(encoding="utf-8"))
        self.assertEqual(saved["flag_count"], 3)
        self.assertNotIn("ACCT-DEMO-1", json.dumps(saved))

    def test_below_threshold_single_transaction_stays_quiet(self) -> None:
        input_path = self.write_csv(
            [
                {
                    "transaction_id": "TXN-0001",
                    "account_id": "ACCT-DEMO-2",
                    "occurred_on": "2026-05-05",
                    "merchant": "Fictional Grocer",
                    "amount": "49.95",
                    "channel": "card",
                }
            ]
        )

        report = run(input_path, self.workdir / "quiet-report.json")

        self.assertEqual(report["flag_count"], 0)
        self.assertEqual(report["queue"], [])

    def test_missing_columns_are_rejected(self) -> None:
        path = self.workdir / "bad.csv"
        path.write_text("transaction_id,amount\nTXN-0001,10.00\n", encoding="utf-8")

        with self.assertRaises(ValueError):
            load_transactions(path)


if __name__ == "__main__":
    unittest.main()
