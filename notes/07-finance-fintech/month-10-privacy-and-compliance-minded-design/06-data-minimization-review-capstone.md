# Data Minimization Review Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine inventory, minimization, redaction, retention, and testing concepts.
- Build a local data minimization review tool for fictional finance CSV files.
- Produce a JSON evidence report with purpose, warnings, and dry-run decisions.
- Explain the boundaries of educational compliance-minded tooling.

## 🧠 Layman Explanation

This capstone is a privacy checklist that can run. Instead of only asking, "Do we collect too much?", the program inspects a small fictional file and writes down what it found.

The goal is not to become a lawyer or compliance officer. The goal is to build Python tools that make responsible review easier.

> Key mental model: compliance-minded engineering creates evidence for human review.

## 🌍 Why This Matters

In real finance work, privacy problems often hide in ordinary exports: a CSV sent to a vendor, a dashboard copied into a ticket, a debug sample attached to a bug, or an old import kept forever.

This capstone produces four kinds of evidence:

| Evidence | Purpose |
|---|---|
| Field inventory | Shows which fields exist and how sensitive they may be |
| Minimized schema | Shows which fields are allowed for the stated purpose |
| Redacted sample | Supports debugging without raw identity fields |
| Retention plan | Shows what would be kept or reviewed for deletion |

## 📚 Concept Walkthrough

| Component | Input | Output |
|---|---|---|
| Inventory builder | CSV headers | Field classifications |
| Schema validator | Allowed fields | Warnings for risky or unknown fields |
| Sample redactor | First rows | Redacted examples |
| Retention planner | Dataset metadata | Dry-run actions |
| Evidence writer | Review results | JSON report |

## 💻 Code Example

The code below is intentionally standard-library-only and local-file-only. When run with no command-line arguments, it creates a fictional demo input in the current folder and writes a review report.

```python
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
```

This is a capstone, not a production compliance platform. A real organization would need policy owners, legal review, access control, deletion authorization, logging, incident handling, vendor review, and regulator-specific interpretation.

## ⚠️ Common Mistakes

- Calling the output a compliance certificate.
- Exporting raw identities in a review sample.
- Treating unknown fields as safe.
- Letting a retention script delete without a reviewed dry-run plan.
- Forgetting that warnings and evidence reports can themselves contain sensitive metadata.

## 💡 Reminder

A good capstone report should help a human reviewer ask better questions.

## 🧼 Clean-Code Lens

- Keep parsing, review logic, redaction, retention, and output writing separate.
- Use constants for approved export fields.
- Keep CLI arguments explicit and readable.
- Write JSON evidence with predictable keys.
- Include disclaimers that prevent overclaiming.
- Use fictional local fixtures in tests and demonstrations.

## 🧪 Practice Tasks

1. Add a `legal_hold` option that forces the retention action to `keep`.
2. Add a test that fails if `customer_name` appears in `redacted_sample`.
3. Add a warning when the source file contains more than 20 fields.
4. Add a `generated_on` metadata field.
5. Explain how you would ask a compliance or legal reviewer to inspect this report.

## ✅ Knowledge Check

1. What evidence does the capstone report produce?
2. Why does the tool use an allowlist for export fields?
3. Why are unknown fields warnings instead of silent exports?
4. Why is the retention plan dry-run-only in this lesson?
5. Why is the report not a compliance certification?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  ADD: CLI flag or policy field
  IF legal_hold true
  SET: retention action keep
END

TASK 2
BEGIN
  BUILD: sample report
  SERIALIZE: redacted_sample
  ASSERT: customer_name absent
END

TASK 3
BEGIN
  COUNT: field_names
  IF count greater than 20
  ADD: broad export warning
END

TASK 4
BEGIN
  ADD: generated_on to report metadata
  USE: ISO date string
END

TASK 5
BEGIN
  ASK: purpose, fields, retention, sharing, legal hold
  WATCH: overclaiming
END
```

## 🔗 Resources

- [Python 3.14 `argparse`](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `csv`](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [NIST Privacy Framework](https://www.nist.gov/privacy-framework)
- [FTC Privacy and Security business guidance](https://www.ftc.gov/business-guidance/privacy-security)

## 🧭 Takeaways

- Privacy-minded finance tools should create review evidence.
- Inventory, minimization, redaction, retention, and tests work best together.
- Unknown fields and excluded sensitive fields should be visible in warnings.
- Educational tools can teach compliance-minded thinking without pretending to certify compliance.
