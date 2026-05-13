from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import re
import secrets
import shutil
import sys
import unittest
from dataclasses import asdict, dataclass, replace
from datetime import UTC, datetime, timedelta
from pathlib import Path


ALLOWED_PURPOSES = {"password_reset", "email_confirm", "invite"}
TOKEN_BYTES = 32
DEFAULT_KEY_ID = "training-key-v1"
DEFAULT_DEMO_KEY = b"training-demo-key-that-is-at-least-32-bytes"


@dataclass(frozen=True)
class TokenRecord:
    token_id: str
    subject: str
    purpose: str
    key_id: str
    digest: str
    issued_at: str
    expires_at: str
    used_at: str | None = None
    revoked: bool = False


@dataclass(frozen=True)
class VerificationResult:
    accepted: bool
    token_id: str
    internal_reason: str
    public_message: str = "token is invalid or expired"


def utc_now() -> datetime:
    return datetime.now(UTC)


def parse_time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        raise ValueError("timestamp must include timezone")
    return parsed.astimezone(UTC)


def create_digest(token: str, key: bytes) -> str:
    if len(key) < 32:
        raise ValueError("HMAC key must be at least 32 bytes")
    return hmac.new(key, token.encode("utf-8"), hashlib.sha256).hexdigest()


def issue_token(subject: str, purpose: str, key: bytes = DEFAULT_DEMO_KEY, now: datetime | None = None) -> tuple[str, TokenRecord]:
    if not subject.strip() or "@" not in subject:
        raise ValueError("subject must be a training email address")
    if purpose not in ALLOWED_PURPOSES:
        raise ValueError("unsupported token purpose")
    issued_at = now or utc_now()
    token = secrets.token_urlsafe(TOKEN_BYTES)
    record = TokenRecord(
        token_id=secrets.token_hex(8),
        subject=subject.strip().lower(),
        purpose=purpose,
        key_id=DEFAULT_KEY_ID,
        digest=create_digest(token, key),
        issued_at=issued_at.isoformat(),
        expires_at=(issued_at + timedelta(minutes=20)).isoformat(),
    )
    return token, record


def verify_token(
    submitted_token: str,
    record: TokenRecord,
    expected_purpose: str,
    key: bytes = DEFAULT_DEMO_KEY,
    now: datetime | None = None,
) -> tuple[VerificationResult, TokenRecord]:
    current_time = now or utc_now()
    if expected_purpose not in ALLOWED_PURPOSES:
        raise ValueError("unsupported expected purpose")
    if record.purpose != expected_purpose:
        return VerificationResult(False, record.token_id, "purpose_mismatch"), record
    if record.revoked:
        return VerificationResult(False, record.token_id, "revoked"), record
    if record.used_at is not None:
        return VerificationResult(False, record.token_id, "already_used"), record
    if current_time >= parse_time(record.expires_at):
        return VerificationResult(False, record.token_id, "expired"), record

    candidate_digest = create_digest(submitted_token, key)
    if not hmac.compare_digest(candidate_digest, record.digest):
        return VerificationResult(False, record.token_id, "digest_mismatch"), record

    used_record = replace(record, used_at=current_time.isoformat())
    return VerificationResult(True, record.token_id, "accepted", "token accepted"), used_record


def load_records(path: Path) -> list[TokenRecord]:
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("token store must contain a list")
    return [TokenRecord(**item) for item in data]


def save_records(path: Path, records: list[TokenRecord]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = [asdict(record) for record in records]
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def redact(text: str) -> str:
    redacted = re.sub(r"(?i)(token|secret|password|api_key)=\S+", r"\1=[REDACTED]", text)
    return redacted[:400] + ("...[TRUNCATED]" if len(redacted) > 400 else "")


def write_audit_report(path: Path, results: list[VerificationResult]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    json_path = path.with_suffix(".json")
    md_path = path.with_suffix(".md")
    json_path.write_text(json.dumps([asdict(result) for result in results], indent=2, sort_keys=True), encoding="utf-8")
    lines = ["# Secure Token Handling Audit", "", "Findings are training evidence, not production identity logs.", "", "## Results", ""]
    for result in results:
        lines.append(f"- `{result.token_id}` `{result.internal_reason}` public=`{redact(result.public_message)}`")
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="secure-token-demo", suggest_on_error=True)
    parser.add_argument("--store", required=True)
    parser.add_argument("--report", required=True)
    subparsers = parser.add_subparsers(dest="command", required=True)

    issue = subparsers.add_parser("issue")
    issue.add_argument("--subject", required=True)
    issue.add_argument("--purpose", required=True, choices=sorted(ALLOWED_PURPOSES))

    verify = subparsers.add_parser("verify")
    verify.add_argument("--token-id", required=True)
    verify.add_argument("--token", required=True)
    verify.add_argument("--purpose", required=True, choices=sorted(ALLOWED_PURPOSES))
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    store = Path(args.store)
    report = Path(args.report)
    records = load_records(store)
    results: list[VerificationResult] = []

    if args.command == "issue":
        raw_token, record = issue_token(args.subject, args.purpose)
        records.append(record)
        save_records(store, records)
        results.append(VerificationResult(True, record.token_id, "issued", "token issued"))
        write_audit_report(report, results)
        print(f"token_id={record.token_id}")
        print(f"deliver_token_once={raw_token}")
        return 0

    if args.command == "verify":
        matches = [record for record in records if record.token_id == args.token_id]
        if not matches:
            results.append(VerificationResult(False, args.token_id, "unknown_token"))
            write_audit_report(report, results)
            return 1
        result, updated_record = verify_token(args.token, matches[0], args.purpose)
        records = [updated_record if record.token_id == updated_record.token_id else record for record in records]
        save_records(store, records)
        results.append(result)
        write_audit_report(report, results)
        return 0 if result.accepted else 1

    raise ValueError("unsupported command")


class SecureTokenDemoTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = Path(".verification-temp/cyber-month06-capstone")
        if self.base.exists():
            shutil.rmtree(self.base)
        self.base.mkdir(parents=True)
        self.now = datetime(2026, 5, 5, 12, 0, tzinfo=UTC)

    def tearDown(self) -> None:
        if self.base.exists():
            shutil.rmtree(self.base)

    def test_issue_stores_digest_not_raw_token(self) -> None:
        raw, record = issue_token("learner@example.com", "password_reset", now=self.now)
        self.assertNotIn(raw, json.dumps(asdict(record)))
        self.assertEqual(record.purpose, "password_reset")
        self.assertEqual(len(record.digest), 64)

    def test_verify_accepts_once_then_rejects_replay(self) -> None:
        raw, record = issue_token("learner@example.com", "password_reset", now=self.now)
        accepted, used_record = verify_token(raw, record, "password_reset", now=self.now + timedelta(minutes=1))
        replay, _ = verify_token(raw, used_record, "password_reset", now=self.now + timedelta(minutes=2))
        self.assertTrue(accepted.accepted)
        self.assertFalse(replay.accepted)
        self.assertEqual(replay.internal_reason, "already_used")

    def test_wrong_token_and_wrong_purpose_fail(self) -> None:
        raw, record = issue_token("learner@example.com", "password_reset", now=self.now)
        wrong_token, _ = verify_token(raw + "x", record, "password_reset", now=self.now)
        wrong_purpose, _ = verify_token(raw, record, "invite", now=self.now)
        self.assertEqual(wrong_token.internal_reason, "digest_mismatch")
        self.assertEqual(wrong_purpose.internal_reason, "purpose_mismatch")

    def test_expired_token_fails(self) -> None:
        raw, record = issue_token("learner@example.com", "password_reset", now=self.now)
        result, _ = verify_token(raw, record, "password_reset", now=self.now + timedelta(minutes=21))
        self.assertFalse(result.accepted)
        self.assertEqual(result.internal_reason, "expired")

    def test_reports_are_redacted_and_written(self) -> None:
        report = self.base / "audit" / "token-report"
        write_audit_report(report, [VerificationResult(False, "tok1", "digest_mismatch", "token=abc123")])
        text = report.with_suffix(".md").read_text(encoding="utf-8")
        self.assertIn("[REDACTED]", text)
        self.assertTrue(report.with_suffix(".json").exists())


if __name__ == "__main__":
    if len(sys.argv) == 1:
        unittest.main()
    else:
        raise SystemExit(main())
