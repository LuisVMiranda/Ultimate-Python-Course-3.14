from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from dataclasses import asdict, dataclass
from datetime import date, timedelta
from pathlib import Path


FIELD_CLASSIFICATIONS = {
    "customer_id": "direct identifier",
    "customer_name": "direct identifier",
    "account_id": "financial identifier",
    "month": "reporting period",
    "category": "derived business label",
    "amount": "financial value",
    "currency": "financial value",
    "private_note": "sensitive free text",
}

APPROVED_REPORT_FIELDS = ("month", "category", "amount", "currency")


@dataclass(frozen=True)
class FieldFinding:
    field_name: str
    classification: str
    exported: bool


@dataclass(frozen=True)
class RetentionFinding:
    dataset_name: str
    action: str
    reason: str


def classify_field(field_name: str) -> str:
    return FIELD_CLASSIFICATIONS.get(field_name.strip().lower(), "unknown - needs review")


def read_rows(csv_path: Path) -> list[dict[str, str]]:
    with csv_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        return [dict(row) for row in reader]


def inventory_fields(field_names: list[str]) -> list[FieldFinding]:
    approved = set(APPROVED_REPORT_FIELDS)
    return [
        FieldFinding(
            field_name=name,
            classification=classify_field(name),
            exported=name in approved,
        )
        for name in field_names
    ]


def validate_allowed_fields(field_names: list[str]) -> list[str]:
    warnings: list[str] = []
    for name in field_names:
        classification = classify_field(name)
        if name not in APPROVED_REPORT_FIELDS and classification != "unknown - needs review":
            warnings.append(f"{name} is present in source but excluded from export")
        if classification == "unknown - needs review":
            warnings.append(f"{name} needs manual classification before export")
    return warnings


def pseudonymous_id(raw_id: str, salt: str) -> str:
    digest = hashlib.sha256(f"{salt}:{raw_id}".encode("utf-8")).hexdigest()
    return f"cust_{digest[:12]}"


def mask_account(account_id: str) -> str:
    cleaned = "".join(character for character in account_id if character.isalnum())
    return f"****{cleaned[-4:]}" if len(cleaned) >= 4 else "[masked]"


def redacted_sample(rows: list[dict[str, str]], salt: str, limit: int = 3) -> list[dict[str, str]]:
    sample: list[dict[str, str]] = []
    for row in rows[:limit]:
        sample.append(
            {
                "customer_ref": pseudonymous_id(row.get("customer_id", "missing"), salt),
                "account_mask": mask_account(row.get("account_id", "")),
                "month": row.get("month", ""),
                "category": row.get("category", ""),
                "amount": row.get("amount", ""),
                "currency": row.get("currency", ""),
                "private_note": "[redacted]",
            }
        )
    return sample


def retention_plan(dataset_name: str, created_on: date, today: date, retention_days: int) -> RetentionFinding:
    if retention_days < 1:
        raise ValueError("retention_days must be positive")
    cutoff = today - timedelta(days=retention_days)
    if created_on <= cutoff:
        return RetentionFinding(
            dataset_name=dataset_name,
            action="would_delete",
            reason=f"created on {created_on.isoformat()} is outside {retention_days}-day retention",
        )
    return RetentionFinding(dataset_name=dataset_name, action="keep", reason="inside retention window")


def build_review_report(
    csv_path: Path,
    purpose: str,
    salt: str,
    created_on: date,
    today: date,
    retention_days: int,
) -> dict[str, object]:
    if not purpose.strip():
        raise ValueError("purpose is required")
    rows = read_rows(csv_path)
    field_names = list(rows[0]) if rows else []
    findings = inventory_fields(field_names)

    return {
        "purpose": purpose,
        "source_file": csv_path.name,
        "allowed_export_fields": list(APPROVED_REPORT_FIELDS),
        "field_inventory": [asdict(finding) for finding in findings],
        "warnings": validate_allowed_fields(field_names),
        "redacted_sample": redacted_sample(rows, salt=salt),
        "retention_plan": asdict(retention_plan(csv_path.name, created_on, today, retention_days)),
        "notices": [
            "educational review evidence only",
            "not legal, tax, banking, investment, or compliance certification advice",
        ],
    }


def write_json_report(report: dict[str, object], output_path: Path) -> None:
    output_path.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Review a fictional finance CSV for data minimization.")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--purpose", required=True)
    parser.add_argument("--salt", required=True)
    parser.add_argument("--created-on", required=True)
    parser.add_argument("--today", required=True)
    parser.add_argument("--retention-days", type=int, default=90)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    report = build_review_report(
        csv_path=args.input,
        purpose=args.purpose,
        salt=args.salt,
        created_on=date.fromisoformat(args.created_on),
        today=date.fromisoformat(args.today),
        retention_days=args.retention_days,
    )
    write_json_report(report, args.output)
    return 0


def demo() -> None:
    input_path = Path("fictional_finance_rows.csv")
    output_path = Path("data_minimization_review.json")
    input_path.write_text(
        "customer_id,customer_name,account_id,month,category,amount,currency,private_note\n"
        "C-1001,Mina Park,ACCT-987654321,2026-04,Groceries,82.14,USD,support call\n",
        encoding="utf-8",
    )
    main(
        [
            "--input",
            str(input_path),
            "--output",
            str(output_path),
            "--purpose",
            "monthly category reporting for fictional local records",
            "--salt",
            "training-salt-2026",
            "--created-on",
            "2026-01-01",
            "--today",
            "2026-05-05",
            "--retention-days",
            "90",
        ]
    )
    print(output_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    if len(sys.argv) == 1:
        demo()
    else:
        raise SystemExit(main())