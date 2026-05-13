from __future__ import annotations

import hashlib
import hmac
import re
import unittest
from dataclasses import dataclass


SECRET_KEYWORDS = ("TOKEN", "SECRET", "PASSWORD", "API_KEY", "PRIVATE_KEY")
SECRET_PATTERNS = [
    re.compile(r"(Authorization:\s*Bearer\s+)[A-Za-z0-9._-]+", re.IGNORECASE),
    re.compile(r"(token=)[^\s&]+", re.IGNORECASE),
    re.compile(r"(password=)[^\s&]+", re.IGNORECASE),
]


@dataclass(frozen=True)
class SecretFinding:
    name: str
    fingerprint: str
    redacted: str


def looks_secret_name(name: str) -> bool:
    upper_name = name.upper()
    return any(keyword in upper_name for keyword in SECRET_KEYWORDS)


def fingerprint(value: str) -> str:
    digest = hashlib.sha256(value.encode("utf-8")).hexdigest()
    return digest[:12]


def redact_value(value: str) -> str:
    if len(value) <= 4:
        return "<redacted>"
    return f"{value[:2]}...<redacted>...{value[-2:]}"


def inspect_environment(env: dict[str, str]) -> list[SecretFinding]:
    findings: list[SecretFinding] = []
    for name, value in sorted(env.items()):
        if looks_secret_name(name):
            findings.append(
                SecretFinding(
                    name=name,
                    fingerprint=fingerprint(value),
                    redacted=redact_value(value),
                )
            )
    return findings


def redact_text(text: str) -> str:
    redacted = text
    for pattern in SECRET_PATTERNS:
        redacted = pattern.sub(r"\1<redacted>", redacted)
    return redacted


def tokens_match(submitted: str, expected: str) -> bool:
    return hmac.compare_digest(submitted, expected)


class SecretReviewTests(unittest.TestCase):
    def test_environment_findings_hide_value(self) -> None:
        findings = inspect_environment({"DEPLOY_TOKEN": "abc123secret", "REGION": "us-east-1"})
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0].name, "DEPLOY_TOKEN")
        self.assertNotIn("abc123secret", findings[0].redacted)

    def test_text_redaction_masks_headers_and_query_values(self) -> None:
        text = "Authorization: Bearer abc.def token=plain password=hunter2"
        redacted = redact_text(text)
        self.assertNotIn("abc.def", redacted)
        self.assertNotIn("hunter2", redacted)
        self.assertEqual(redacted.count("<redacted>"), 3)

    def test_compare_digest_checks_equality(self) -> None:
        self.assertTrue(tokens_match("same-token", "same-token"))
        self.assertFalse(tokens_match("same-token", "other-token"))


if __name__ == "__main__":
    unittest.main()