# 04 - Parsing Local Connection Inventory Fixtures

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a small CSV format for connection inventory fixtures.
- Parse rows into structured Python records.
- Validate protocol, port, state, owner, and purpose fields.
- Record parse issues without exposing full sensitive rows.
- Keep file reading bounded and local.

## 🧠 Layman Explanation

A connection inventory file is like a spreadsheet of doors and routes. Each row says which service was observed, where it was listening or connecting, who owns it, and why it exists.

Your parser is the front desk clerk. It checks whether each row has the expected fields before handing it to the reviewer.

> Mental model: parse first, judge later; messy rows are data quality issues, not mysteries to guess through.

## 🌍 Why This Matters

Real security reports depend on boring correctness. If your parser silently accepts malformed rows, your analysis can miss exposure or blame the wrong owner. If your parser copies full broken rows into reports, it may leak hostnames, usernames, or private service names.

This lesson uses local CSV fixtures because CSV is common in inventories and easy to inspect. The same design habits later transfer to JSON exports, ticket attachments, and asset-management reports.

## 📚 Concept Walkthrough

| Field | Example | Validation Habit |
|---|---|---|
| `service` | `admin-api` | Required short label |
| `protocol` | `tcp` | Allowlist known protocols |
| `local_endpoint` | `0.0.0.0:443` | Split host and port carefully |
| `remote_endpoint` | `203.0.113.10:51514` | Allow `-` when no remote exists |
| `state` | `LISTEN` | Normalize to uppercase |
| `owner` | `platform` | Flag blank or unknown owners |
| `purpose` | `public web endpoint` | Require a meaningful note |

The parser should produce two outputs: valid records and parse issues. That lets the report explain both security review items and data quality problems.

## 💻 Code Example

```python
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
```

The parse issue preview intentionally avoids copying a full raw row. Broken inventory can contain private hostnames or notes.

## ⚠️ Common Mistakes

- Trusting CSV headers without checking the expected schema.
- Splitting endpoints on the first colon and breaking IPv6-style data.
- Treating blank owners as acceptable because the row parses.
- Reporting full malformed rows with private details.
- Letting one bad row stop the entire inventory review.

## 💡 Reminder

A parser should be strict about shape and gentle about failure: reject bad rows, preserve useful records, and explain what needs correction.

## 🧼 Clean-Code Lens

- Keep endpoint parsing separate from row parsing.
- Use allowlists for protocols and states.
- Normalize values once at the boundary.
- Return both records and parse issues for testing.
- Keep previews short and privacy-aware.

## 🧪 Practice Tasks

1. Add a check that `service`, `owner`, and `purpose` cannot be blank.
2. Add a `source_file` field to `ParseIssue`.
3. Add a fixture row for UDP DNS traffic.
4. Write a test case for a port value of `65536`.
5. Write a short data-quality note for a report with three malformed rows.

## ✅ Knowledge Check

1. Why should the parser validate the CSV header?
2. Why does the parser return parse issues instead of raising on the first bad row?
3. Why should malformed row previews be short?
4. Why is endpoint parsing separate from inventory row parsing?
5. What should happen when a protocol is not in the allowlist?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: stable contract, missing fields, wrong order
END

CHECK 2
BEGIN
  CONSIDER: partial success, data quality, reviewer handoff
END

CHECK 3
BEGIN
  CONSIDER: privacy, hostnames, owners, notes, secrets
END

CHECK 4
BEGIN
  CONSIDER: small functions, reuse, easier tests
END

CHECK 5
BEGIN
  CONSIDER: reject row, parse issue, no guessing
END
```

## 🔗 Resources

- [Python 3.14 `csv`](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `ipaddress`](https://docs.python.org/3.14/library/ipaddress.html)
- [Python 3.14 `io`](https://docs.python.org/3.14/library/io.html)

## 🧭 Takeaways

- Good inventory parsing is strict, local, and privacy-aware.
- Bad rows should become reviewable data-quality issues.
- Separating parser pieces makes the final capstone easier to test.
