# 06 - Secure Token Handling Demo Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local secure token handling demo with Python standard-library tools.
- Generate URL-safe tokens and store only HMAC digests.
- Verify submitted tokens with purpose, expiration, revocation, and one-time-use checks.
- Write redacted JSON and Markdown audit reports.
- Test cryptographic boundaries without replacing secure randomness.
- Explain the limits of a training demo versus a production identity system.

## 🧠 Layman Explanation

This capstone is a tiny reset-token desk clerk. It can create a temporary secret link, keep a locked record of what it issued, check a returned token later, and write a safe report for a maintainer.

It is not a full login system. It does not send email. It does not store real users. It teaches the parts of token handling that professional teams review carefully.

> Mental model: store proof that a token is valid, not the token itself.

## 🌍 Why This Matters

Secure token handling appears in password resets, invitations, email confirmations, approval links, and internal support workflows. A portfolio project that shows secure randomness, digest storage, safe comparison, expiration, replay prevention, and redacted reporting is stronger than a flashy project that leaks secrets.

This capstone also teaches restraint. It uses local JSON files and fake identities so learners can practice safely without touching production accounts or real credentials.

## 📚 Concept Walkthrough

| Component | Responsibility | Security Boundary |
|---|---|---|
| Issuer | Generate raw token once | Uses `secrets`, validates purpose and lifetime |
| Store | Save verifier records | Stores digest, key ID, metadata, and status only |
| Verifier | Check submitted token | Uses HMAC and constant-time comparison |
| Policy | Decide if record can be used | Enforces expiration, revocation, purpose, replay |
| Reporter | Write audit evidence | Redacts sensitive details |
| Tests | Prove behavior | Uses deterministic times and local fixtures |

The raw token should appear only at the delivery boundary. The store should contain enough evidence to verify future submissions without exposing usable links.

## 💻 Code Example

```python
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
```

Run this as a normal script. With no arguments, it runs the embedded tests. With CLI arguments, it writes a local store and redacted audit reports.

## ⚠️ Common Mistakes

- Saving the raw token in the JSON store.
- Returning different public messages for expired, unknown, and wrong-purpose tokens.
- Forgetting to mark accepted tokens as used.
- Replacing `secrets` with predictable test values in production code.
- Treating this training demo as a complete authentication product.
- Writing token values into audit reports while trying to debug.

## 💡 Reminder

The capstone is successful when a maintainer can verify what happened without seeing reusable secrets.

## 🧼 Clean-Code Lens

- Keep token issuing, digesting, policy checks, persistence, reporting, and CLI parsing separate.
- Pass `now` into verification during tests instead of sleeping.
- Keep reports useful but redacted.
- Store the algorithm context through digest length, key ID, and code ownership.
- Use local JSON only as a training fixture, not as production credential storage.

## 🧪 Practice Tasks

1. Add a `revoke` CLI command that marks a token record revoked.
2. Add a `key_id` argument and reject unknown key IDs.
3. Add a maximum store-file size check before loading JSON.
4. Add an audit summary that counts accepted and rejected results.
5. Write a README warning that this demo does not replace a production identity provider.

## ✅ Knowledge Check

1. Why does the store contain a digest instead of the raw token?
2. Why does the verifier check purpose before accepting the token?
3. Why is replay prevention part of secure token handling?
4. Why are internal reasons more detailed than public messages?
5. What makes this capstone useful but not production-complete?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: database leak, proof only, raw token delivery boundary
END

CHECK 2
BEGIN
  CONSIDER: workflow boundary, reset versus invite, misuse prevention
END

CHECK 3
BEGIN
  CONSIDER: one-time use, stolen link, second submission
END

CHECK 4
BEGIN
  CONSIDER: audit evidence, enumeration risk, attacker feedback
END

CHECK 5
BEGIN
  CONSIDER: local fixture, no email, no real users, no managed key store
END
```

## 🔗 Resources

- [Python 3.14 `secrets`](https://docs.python.org/3.14/library/secrets.html)
- [Python 3.14 `hmac`](https://docs.python.org/3.14/library/hmac.html)
- [Python 3.14 `hashlib`](https://docs.python.org/3.14/library/hashlib.html)
- [Python 3.14 `argparse`](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

## 🧭 Takeaways

- Secure token handling combines randomness, digest storage, safe comparison, policy, and redaction.
- Tests can control time without weakening random token generation.
- Training demos should be clear about their limits before learners copy them into real systems.
