from __future__ import annotations

import ipaddress
from dataclasses import asdict, dataclass


APPROVED_PORTS = {22, 53, 80, 443, 5432, 8000}


@dataclass(frozen=True)
class ConnectionRecord:
    service: str
    protocol: str
    local_host: str
    local_port: int
    state: str
    owner: str
    purpose: str


@dataclass(frozen=True)
class ReviewFinding:
    label: str
    service: str
    evidence: str
    next_step: str


def is_public_host(host: str) -> bool:
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        return False
    return address.is_global


def review_connection(record: ConnectionRecord) -> list[ReviewFinding]:
    findings: list[ReviewFinding] = []
    owner = record.owner.strip().lower()
    purpose = record.purpose.strip().lower()

    if record.state == "LISTEN" and is_public_host(record.local_host):
        findings.append(
            ReviewFinding(
                "public_listener_review",
                record.service,
                f"{record.local_host}:{record.local_port} is listening",
                "Confirm public exposure and business need.",
            )
        )
    if owner in {"", "unknown", "tbd"}:
        findings.append(
            ReviewFinding("unknown_owner_review", record.service, "owner is missing or unknown", "Assign an accountable owner.")
        )
    if len(purpose) < 12 or purpose in {"test", "misc", "unknown"}:
        findings.append(
            ReviewFinding("missing_purpose_review", record.service, "purpose is too vague", "Document why the service exists.")
        )
    if record.local_port not in APPROVED_PORTS:
        findings.append(
            ReviewFinding("unusual_port_review", record.service, f"port {record.local_port} is outside the approved list", "Verify expected port use.")
        )
    return findings


records = [
    ConnectionRecord("admin-api", "tcp", "203.0.113.10", 443, "LISTEN", "platform", "public web endpoint"),
    ConnectionRecord("debug-console", "tcp", "127.0.0.1", 9001, "LISTEN", "unknown", "test"),
]

report = {"findings": [asdict(finding) for record in records for finding in review_connection(record)]}
print(report)
