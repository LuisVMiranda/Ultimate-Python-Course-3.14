from __future__ import annotations

import argparse
import csv
import ipaddress
import json
import shutil
import sys
import unittest
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path


REQUIRED_FIELDS = ["service", "protocol", "local_endpoint", "remote_endpoint", "state", "owner", "purpose"]
ALLOWED_PROTOCOLS = {"tcp", "udp"}
ALLOWED_STATES = {"LISTEN", "ESTABLISHED", "TIME_WAIT", "CLOSED"}
APPROVED_PORTS = {22, 53, 80, 443, 5432, 8000}
MAX_CSV_BYTES = 1_000_000


@dataclass(frozen=True)
class Endpoint:
    host: str
    port: int
    host_kind: str


@dataclass(frozen=True)
class ConnectionRecord:
    service: str
    protocol: str
    local: Endpoint
    remote: Endpoint | None
    state: str
    owner: str
    purpose: str
    source_file: str


@dataclass(frozen=True)
class ParseIssue:
    source_file: str
    row_number: int
    message: str
    preview: str


@dataclass(frozen=True)
class ReviewFinding:
    label: str
    service: str
    evidence: str
    next_step: str


@dataclass(frozen=True)
class InventoryResult:
    files_reviewed: int
    records: list[ConnectionRecord]
    parse_issues: list[ParseIssue]
    findings: list[ReviewFinding]


def ensure_inside_workspace(workspace: Path, candidate: Path) -> Path:
    root = workspace.resolve()
    resolved = candidate.resolve()
    if resolved != root and root not in resolved.parents:
        raise ValueError("path must stay inside the approved workspace")
    return resolved


def classify_host(host: str) -> str:
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        if all(part and part.replace("-", "").isalnum() for part in host.split(".")):
            return "hostname"
        raise ValueError("host must be an IP address or simple hostname") from None
    if address.is_loopback:
        return "loopback"
    if address.is_private:
        return "internal_or_special"
    if address.is_global:
        return "public"
    return "special"


def parse_endpoint(value: str) -> Endpoint:
    if ":" not in value:
        raise ValueError("endpoint must contain host:port")
    host, port_text = value.rsplit(":", 1)
    if not host or not port_text.isdecimal():
        raise ValueError("endpoint host and numeric port are required")
    port = int(port_text)
    if not 1 <= port <= 65535:
        raise ValueError("port must be between 1 and 65535")
    return Endpoint(host=host, port=port, host_kind=classify_host(host))


def parse_inventory_csv(text: str, source_file: str) -> tuple[list[ConnectionRecord], list[ParseIssue]]:
    reader = csv.DictReader(text.splitlines())
    records: list[ConnectionRecord] = []
    issues: list[ParseIssue] = []

    if reader.fieldnames != REQUIRED_FIELDS:
        return [], [ParseIssue(source_file, 1, "CSV header does not match the approved inventory format", "header")]

    for row_number, row in enumerate(reader, start=2):
        try:
            protocol = row["protocol"].strip().lower()
            state = row["state"].strip().upper()
            service = row["service"].strip()
            owner = row["owner"].strip()
            purpose = row["purpose"].strip()
            if not service:
                raise ValueError("service is required")
            if protocol not in ALLOWED_PROTOCOLS:
                raise ValueError("unsupported protocol")
            if state not in ALLOWED_STATES:
                raise ValueError("unsupported connection state")
            remote_text = row["remote_endpoint"].strip()
            records.append(
                ConnectionRecord(
                    service=service,
                    protocol=protocol,
                    local=parse_endpoint(row["local_endpoint"].strip()),
                    remote=None if remote_text == "-" else parse_endpoint(remote_text),
                    state=state,
                    owner=owner,
                    purpose=purpose,
                    source_file=source_file,
                )
            )
        except ValueError as exc:
            preview = f"service={row.get('service', '')[:24]} state={row.get('state', '')[:16]}"
            issues.append(ParseIssue(source_file, row_number, str(exc), preview))
    return records, issues


def collect_inventory_files(workspace: Path) -> list[Path]:
    root = workspace.resolve()
    files: list[Path] = []
    for path in sorted(root.rglob("*.csv")):
        resolved = ensure_inside_workspace(root, path)
        if resolved.is_file() and resolved.stat().st_size <= MAX_CSV_BYTES:
            files.append(resolved)
    return files


def review_record(record: ConnectionRecord) -> list[ReviewFinding]:
    findings: list[ReviewFinding] = []
    owner = record.owner.lower()
    purpose = record.purpose.lower()

    if record.state == "LISTEN" and record.local.host_kind == "public":
        findings.append(
            ReviewFinding(
                "public_listener_review",
                record.service,
                f"{record.local.host}:{record.local.port} is listening",
                "Confirm exposure, firewall policy, and business need.",
            )
        )
    if record.state == "LISTEN" and record.local.host == "0.0.0.0":
        findings.append(
            ReviewFinding(
                "all_interfaces_listener_review",
                record.service,
                f"{record.local.host}:{record.local.port} listens on all IPv4 interfaces",
                "Confirm whether all-interface binding is intended.",
            )
        )
    if owner in {"", "unknown", "tbd"}:
        findings.append(
            ReviewFinding("unknown_owner_review", record.service, "owner is missing or unknown", "Assign or confirm an accountable owner.")
        )
    if len(purpose) < 12 or purpose in {"test", "misc", "unknown"}:
        findings.append(
            ReviewFinding("missing_purpose_review", record.service, "purpose is missing or too vague", "Document why the service exists.")
        )
    if record.local.port not in APPROVED_PORTS:
        findings.append(
            ReviewFinding("unusual_port_review", record.service, f"port {record.local.port} is outside the approved training list", "Verify expected port use.")
        )
    return findings


def analyze_workspace(workspace: Path) -> InventoryResult:
    files = collect_inventory_files(workspace)
    records: list[ConnectionRecord] = []
    issues: list[ParseIssue] = []
    for path in files:
        parsed, parse_issues = parse_inventory_csv(path.read_text(encoding="utf-8"), path.name)
        records.extend(parsed)
        issues.extend(parse_issues)
    findings = [finding for record in records for finding in review_record(record)]
    return InventoryResult(len(files), records, issues, findings)


def build_report(result: InventoryResult) -> dict[str, object]:
    label_counts = Counter(finding.label for finding in result.findings)
    return {
        "generated_by": "training-connection-inventory-reporter",
        "scope_note": "Approved local CSV fixtures only; findings are review labels, not final risk decisions.",
        "summary": {
            "files_reviewed": result.files_reviewed,
            "records_parsed": len(result.records),
            "parse_issues": len(result.parse_issues),
            "findings": len(result.findings),
            "label_counts": dict(sorted(label_counts.items())),
        },
        "parse_issues": [asdict(issue) for issue in result.parse_issues],
        "findings": [asdict(finding) for finding in result.findings],
    }


def write_reports(payload: dict[str, object], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "connection-inventory-report.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    summary = payload["summary"]
    findings = payload["findings"]
    if not isinstance(summary, dict) or not isinstance(findings, list):
        raise TypeError("report payload has invalid shape")
    lines = [
        "# Connection Inventory Report",
        "",
        str(payload["scope_note"]),
        "",
        "## Summary",
        "",
        f"- Files reviewed: {summary['files_reviewed']}",
        f"- Records parsed: {summary['records_parsed']}",
        f"- Parse issues: {summary['parse_issues']}",
        f"- Review findings: {summary['findings']}",
        "",
        "## Findings",
        "",
    ]
    if findings:
        for finding in findings:
            if isinstance(finding, dict):
                lines.append(f"- `{finding['label']}` `{finding['service']}`: {finding['evidence']} - {finding['next_step']}")
    else:
        lines.append("- No review labels were generated from the approved fixtures.")
    lines.extend(
        [
            "",
            "## Handoff",
            "",
            "- Confirm owner and business context before escalation.",
            "- Keep raw inventory files restricted to approved reviewers.",
            "- Treat parse issues as data quality work.",
        ]
    )
    (output_dir / "connection-inventory-report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="connection-inventory-reporter", suggest_on_error=True)
    parser.add_argument("--workspace", required=True)
    parser.add_argument("--output-dir", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    workspace = Path(args.workspace)
    output_dir = Path(args.output_dir)
    result = analyze_workspace(workspace)
    write_reports(build_report(result), output_dir)
    return 1 if result.findings or result.parse_issues else 0


class ConnectionInventoryReporterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = Path(".verification-temp/cyber-month04-capstone")
        if self.base.exists():
            shutil.rmtree(self.base)
        self.workspace = self.base / "inventory"
        self.output = self.base / "out"
        self.workspace.mkdir(parents=True)
        self.output.mkdir(parents=True)
        (self.workspace / "connections.csv").write_text(
            "\n".join(
                [
                    "service,protocol,local_endpoint,remote_endpoint,state,owner,purpose",
                    "public-web,tcp,203.0.113.10:443,-,LISTEN,platform,public website endpoint",
                    "debug-console,tcp,0.0.0.0:9001,-,LISTEN,unknown,test",
                    "worker,tcp,127.0.0.1:8000,203.0.113.20:443,ESTABLISHED,automation,scheduled API sync",
                    "broken,tcp,not-an-endpoint,-,LISTEN,platform,needs correction",
                ]
            )
            + "\n",
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        if self.base.exists():
            shutil.rmtree(self.base)

    def test_analyzer_reports_findings_and_parse_issues(self) -> None:
        result = analyze_workspace(self.workspace)
        labels = {finding.label for finding in result.findings}
        self.assertEqual(result.files_reviewed, 1)
        self.assertEqual(len(result.records), 3)
        self.assertEqual(len(result.parse_issues), 1)
        self.assertIn("all_interfaces_listener_review", labels)
        self.assertIn("unknown_owner_review", labels)
        self.assertIn("unusual_port_review", labels)

    def test_endpoint_classification_handles_loopback_and_public(self) -> None:
        self.assertEqual(parse_endpoint("127.0.0.1:8000").host_kind, "loopback")
        self.assertEqual(parse_endpoint("93.184.216.34:443").host_kind, "public")

    def test_report_files_are_written(self) -> None:
        exit_code = main(["--workspace", str(self.workspace), "--output-dir", str(self.output)])
        self.assertEqual(exit_code, 1)
        self.assertTrue((self.output / "connection-inventory-report.json").exists())
        self.assertTrue((self.output / "connection-inventory-report.md").exists())

    def test_bad_header_becomes_parse_issue(self) -> None:
        records, issues = parse_inventory_csv("wrong,header\nx,y\n", "bad.csv")
        self.assertEqual(records, [])
        self.assertEqual(len(issues), 1)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        unittest.main()
    else:
        raise SystemExit(main())
