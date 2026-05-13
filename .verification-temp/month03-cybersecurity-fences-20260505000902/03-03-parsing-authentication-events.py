from __future__ import annotations

import ipaddress
import re
from dataclasses import dataclass
from datetime import datetime


LINE_PATTERN = re.compile(
    r"^(?P<timestamp>\S+)\s+"
    r"event=(?P<event>login_success|login_failed)\s+"
    r"user=(?P<user>[A-Za-z0-9_.@-]{1,80})\s+"
    r"source=(?P<source>[0-9A-Fa-f:.]{3,45})\s+"
    r"reason=(?P<reason>[a-z_]{1,40})$"
)


@dataclass(frozen=True)
class AuthEvent:
    timestamp: datetime
    event: str
    user: str
    source: str
    reason: str


@dataclass(frozen=True)
class ParseIssue:
    line_number: int
    message: str
    raw_preview: str


def parse_auth_line(line: str) -> AuthEvent:
    match = LINE_PATTERN.fullmatch(line.strip())
    if match is None:
        raise ValueError("line does not match the approved authentication format")

    timestamp = datetime.fromisoformat(match.group("timestamp"))
    if timestamp.tzinfo is None:
        raise ValueError("timestamp must include a timezone offset")

    source = str(ipaddress.ip_address(match.group("source")))
    return AuthEvent(
        timestamp=timestamp,
        event=match.group("event"),
        user=match.group("user"),
        source=source,
        reason=match.group("reason"),
    )


def parse_auth_lines(lines: list[str]) -> tuple[list[AuthEvent], list[ParseIssue]]:
    events: list[AuthEvent] = []
    issues: list[ParseIssue] = []
    for line_number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            events.append(parse_auth_line(line))
        except ValueError as exc:
            issues.append(ParseIssue(line_number, str(exc), line[:80]))
    return events, issues


sample_lines = [
    "2026-05-05T08:00:00+00:00 event=login_failed user=ana source=203.0.113.10 reason=bad_password",
    "not a useful authentication log line",
]

parsed, parse_issues = parse_auth_lines(sample_lines)
print(parsed)
print(parse_issues)
