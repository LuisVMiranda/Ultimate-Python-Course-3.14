from __future__ import annotations

import argparse
import ipaddress
import json
import re
import shutil
import sys
import unittest
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path


ALLOWED_SUFFIXES = {".log", ".txt"}
MAX_LOG_BYTES = 1_000_000
SECRET_PATTERNS = [
    re.compile(r"(?i)\b(token|api_key|password)=\S+"),
    re.compile(r"(?i)\bauthorization=Bearer\s+\S+"),
    re.compile(r"(?i)\bBearer\s+\S+"),
]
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


@dataclass(frozen=True)
class Anomaly:
    rule: str
    subject: str
    count: int
    threshold: int
    message: str


@dataclass(frozen=True)
class AnalysisResult:
    files_reviewed: int
    events: list[AuthEvent]
    parse_issues: list[ParseIssue]
    anomalies: list[Anomaly]


def ensure_inside_workspace(workspace: Path, candidate: Path) -> Path:
    root = workspace.resolve()
    resolved = candidate.resolve()
    if resolved != root and root not in resolved.parents:
        raise ValueError("path must stay inside the approved workspace")
    return resolved


def redact_secrets(line: str) -> str:
    redacted = line
    for pattern in SECRET_PATTERNS:
        redacted = pattern.sub(lambda match: match.group(0).split("=", 1)[0] + "=[REDACTED]" if "=" in match.group(0) else "Bearer [REDACTED]", redacted)
    return redacted


def collect_log_lines(workspace: Path) -> tuple[list[str], int]:
    root = workspace.resolve()
    lines: list[str] = []
    files_reviewed = 0
    for path in sorted(root.rglob("*")):
        resolved = ensure_inside_workspace(root, path)
        if not resolved.is_file():
            continue
        if resolved.suffix.lower() not in ALLOWED_SUFFIXES:
            continue
        if resolved.stat().st_size > MAX_LOG_BYTES:
            continue
        files_reviewed += 1
        for line in resolved.read_text(encoding="utf-8").splitlines():
            if line.strip():
                lines.append(redact_secrets(line))
    return lines, files_reviewed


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
        try:
            events.append(parse_auth_line(line))
        except ValueError as exc:
            issues.append(ParseIssue(line_number, str(exc), line[:80]))
    return events, issues


def find_auth_anomalies(
    events: list[AuthEvent],
    *,
    user_failure_threshold: int,
    source_user_threshold: int,
) -> list[Anomaly]:
    failures_by_user: Counter[str] = Counter()
    users_by_source: dict[str, set[str]] = defaultdict(set)

    for event in events:
        if event.event != "login_failed":
            continue
        failures_by_user[event.user] += 1
        users_by_source[event.source].add(event.user)

    anomalies: list[Anomaly] = []
    for user, count in sorted(failures_by_user.items()):
        if count >= user_failure_threshold:
            anomalies.append(
                Anomaly(
                    "user_failure_threshold",
                    user,
                    count,
                    user_failure_threshold,
                    "repeated failures for one account; review context before escalation",
                )
            )

    for source, users in sorted(users_by_source.items()):
        if len(users) >= source_user_threshold:
            anomalies.append(
                Anomaly(
                    "source_many_users",
                    source,
                    len(users),
                    source_user_threshold,
                    "one source touched many users; review shared network and business context",
                )
            )
    return anomalies


def analyze_workspace(workspace: Path, user_threshold: int, source_threshold: int) -> AnalysisResult:
    lines, files_reviewed = collect_log_lines(workspace)
    events, parse_issues = parse_auth_lines(lines)
    anomalies = find_auth_anomalies(
        events,
        user_failure_threshold=user_threshold,
        source_user_threshold=source_threshold,
    )
    return AnalysisResult(files_reviewed, events, parse_issues, anomalies)


def build_report(result: AnalysisResult) -> dict[str, object]:
    return {
        "generated_by": "training-auth-log-summarizer",
        "scope_note": "Approved local log fixtures only; findings are review signals, not verdicts.",
        "summary": {
            "files_reviewed": result.files_reviewed,
            "events_parsed": len(result.events),
            "parse_issues": len(result.parse_issues),
            "anomalies_found": len(result.anomalies),
        },
        "parse_issues": [asdict(issue) for issue in result.parse_issues],
        "findings": [asdict(anomaly) for anomaly in result.anomalies],
    }


def write_reports(payload: dict[str, object], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "auth-log-summary.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    summary = payload["summary"]
    findings = payload["findings"]
    if not isinstance(summary, dict) or not isinstance(findings, list):
        raise TypeError("report payload has invalid shape")
    lines = [
        "# Authentication Log Summary",
        "",
        str(payload["scope_note"]),
        "",
        "## Summary",
        "",
        f"- Files reviewed: {summary['files_reviewed']}",
        f"- Events parsed: {summary['events_parsed']}",
        f"- Parse issues: {summary['parse_issues']}",
        f"- Anomalies found: {summary['anomalies_found']}",
        "",
        "## Findings",
        "",
    ]
    if findings:
        for finding in findings:
            if isinstance(finding, dict):
                lines.append(f"- `{finding['rule']}` `{finding['subject']}`: {finding['count']} / {finding['threshold']} - {finding['message']}")
    else:
        lines.append("- No threshold-based anomalies were found.")
    lines.extend(
        [
            "",
            "## Handoff",
            "",
            "- Confirm business context before escalation.",
            "- Keep raw logs restricted to approved reviewers.",
            "- Treat parser issues as data quality items.",
        ]
    )
    (output_dir / "auth-log-summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="auth-log-summarizer", suggest_on_error=True)
    parser.add_argument("--workspace", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--user-threshold", type=int, default=3)
    parser.add_argument("--source-threshold", type=int, default=3)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    result = analyze_workspace(Path(args.workspace), args.user_threshold, args.source_threshold)
    write_reports(build_report(result), Path(args.output_dir))
    return 1 if result.anomalies else 0


class AuthLogSummarizerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = Path(".verification-temp/cyber-month03-capstone")
        if self.base.exists():
            shutil.rmtree(self.base)
        self.workspace = self.base / "logs"
        self.output = self.base / "out"
        self.workspace.mkdir(parents=True)
        self.output.mkdir(parents=True)
        (self.workspace / "auth.log").write_text(
            "\n".join(
                [
                    "2026-05-05T08:00:00+00:00 event=login_failed user=ana source=203.0.113.10 reason=bad_password",
                    "2026-05-05T08:01:00+00:00 event=login_failed user=ana source=203.0.113.10 reason=bad_password",
                    "2026-05-05T08:02:00+00:00 event=login_failed user=ana source=203.0.113.10 reason=bad_password",
                    "2026-05-05T08:03:00+00:00 event=login_failed user=bruno source=203.0.113.10 reason=bad_password",
                    "2026-05-05T08:04:00+00:00 event=login_failed user=carla source=203.0.113.10 reason=bad_password",
                    "not a valid line token=secret",
                ]
            )
            + "\n",
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        if self.base.exists():
            shutil.rmtree(self.base)

    def test_analyzer_flags_user_and_source_thresholds(self) -> None:
        result = analyze_workspace(self.workspace, user_threshold=3, source_threshold=3)
        rules = {anomaly.rule for anomaly in result.anomalies}
        self.assertEqual(result.files_reviewed, 1)
        self.assertEqual(len(result.events), 5)
        self.assertEqual(len(result.parse_issues), 1)
        self.assertEqual(rules, {"user_failure_threshold", "source_many_users"})

    def test_redaction_applies_to_parse_issue_preview(self) -> None:
        result = analyze_workspace(self.workspace, user_threshold=10, source_threshold=10)
        self.assertIn("[REDACTED]", result.parse_issues[0].raw_preview)
        self.assertNotIn("secret", result.parse_issues[0].raw_preview)

    def test_report_files_are_written(self) -> None:
        exit_code = main([
            "--workspace",
            str(self.workspace),
            "--output-dir",
            str(self.output),
        ])
        self.assertEqual(exit_code, 1)
        self.assertTrue((self.output / "auth-log-summary.json").exists())
        self.assertTrue((self.output / "auth-log-summary.md").exists())

    def test_invalid_source_ip_is_parse_issue(self) -> None:
        line = "2026-05-05T08:00:00+00:00 event=login_failed user=ana source=999.999.999.999 reason=bad_password"
        events, issues = parse_auth_lines([line])
        self.assertEqual(events, [])
        self.assertEqual(len(issues), 1)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        unittest.main()
    else:
        raise SystemExit(main())
