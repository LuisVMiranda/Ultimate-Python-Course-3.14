from __future__ import annotations

import csv
import ipaddress
from dataclasses import dataclass
from io import StringIO


REQUIRED_FIELDS = ["service", "protocol", "local_endpoint", "remote_endpoint", "state", "owner", "purpose"]
ALLOWED_PROTOCOLS = {"tcp", "udp"}
ALLOWED_STATES = {"LISTEN", "ESTABLISHED", "TIME_WAIT", "CLOSED"}


@dataclass(frozen=True)
class Endpoint:
    host: str
    port: int


@dataclass(frozen=True)
class ConnectionRecord:
    service: str
    protocol: str
    local: Endpoint
    remote: Endpoint | None
    state: str
    owner: str
    purpose: str


@dataclass(frozen=True)
class ParseIssue:
    row_number: int
    message: str
    preview: str


def parse_endpoint(value: str) -> Endpoint:
    if ":" not in value:
        raise ValueError("endpoint must contain host:port")
    host, port_text = value.rsplit(":", 1)
    if not host or not port_text.isdecimal():
        raise ValueError("endpoint host and numeric port are required")
    port = int(port_text)
    if not 1 <= port <= 65535:
        raise ValueError("port must be between 1 and 65535")
    try:
        ipaddress.ip_address(host)
    except ValueError:
        if not all(part and part.replace("-", "").isalnum() for part in host.split(".")):
            raise ValueError("host must be an IP address or simple hostname") from None
    return Endpoint(host, port)


def parse_inventory(text: str) -> tuple[list[ConnectionRecord], list[ParseIssue]]:
    reader = csv.DictReader(StringIO(text))
    records: list[ConnectionRecord] = []
    issues: list[ParseIssue] = []

    if reader.fieldnames != REQUIRED_FIELDS:
        return [], [ParseIssue(1, "CSV header does not match the approved inventory format", "header")]

    for row_number, row in enumerate(reader, start=2):
        try:
            protocol = row["protocol"].strip().lower()
            state = row["state"].strip().upper()
            if protocol not in ALLOWED_PROTOCOLS:
                raise ValueError("unsupported protocol")
            if state not in ALLOWED_STATES:
                raise ValueError("unsupported connection state")
            remote_text = row["remote_endpoint"].strip()
            records.append(
                ConnectionRecord(
                    service=row["service"].strip(),
                    protocol=protocol,
                    local=parse_endpoint(row["local_endpoint"].strip()),
                    remote=None if remote_text == "-" else parse_endpoint(remote_text),
                    state=state,
                    owner=row["owner"].strip(),
                    purpose=row["purpose"].strip(),
                )
            )
        except ValueError as exc:
            safe_preview = f"service={row.get('service', '')[:24]} state={row.get('state', '')[:16]}"
            issues.append(ParseIssue(row_number, str(exc), safe_preview))
    return records, issues


sample_csv = """service,protocol,local_endpoint,remote_endpoint,state,owner,purpose
admin-api,tcp,0.0.0.0:443,-,LISTEN,platform,public web endpoint
dev-console,tcp,127.0.0.1:8000,-,LISTEN,developer,local development
broken,tcp,not an endpoint,-,LISTEN,unknown,needs cleanup
"""

parsed, parse_issues = parse_inventory(sample_csv)
print(parsed)
print(parse_issues)
