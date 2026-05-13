from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass
from decimal import Decimal
from pathlib import Path


@dataclass(frozen=True)
class Finding:
    reference: str
    status: str


def summarize_findings(findings: list[Finding]) -> dict[str, object]:
    status_counts: dict[str, int] = {}
    for finding in findings:
        status_counts[finding.status] = status_counts.get(finding.status, 0) + 1
    return {
        "finding_count": len(findings),
        "status_counts": dict(sorted(status_counts.items())),
        "sample_references": [finding.reference for finding in findings[:3]],
    }


def build_minimized_report(
    transaction_count: int,
    net_total: Decimal,
    findings: list[Finding],
    source_name: str,
) -> dict[str, object]:
    return {
        "schema_version": 1,
        "source_name": Path(source_name).name,
        "transaction_count": transaction_count,
        "net_total": str(net_total),
        "reconciliation": summarize_findings(findings),
        "privacy_notice": "Report excludes account labels, private notes, and raw transaction rows.",
        "project_notice": "Educational portfolio evidence only; not financial, legal, tax, banking, or compliance advice.",
    }


def write_report(report: dict[str, object], output_path: Path) -> None:
    if output_path.exists() and output_path.is_dir():
        raise ValueError("Output path must be a file, not a directory")
    output_path.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Write a minimized fictional finance report.")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-name", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    findings = [
        Finding("invoice-100", "amount_mismatch"),
        Finding("external-999", "missing_ledger"),
    ]
    report = build_minimized_report(
        transaction_count=4,
        net_total=Decimal("1297.65"),
        findings=findings,
        source_name=args.source_name,
    )
    write_report(report, args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())