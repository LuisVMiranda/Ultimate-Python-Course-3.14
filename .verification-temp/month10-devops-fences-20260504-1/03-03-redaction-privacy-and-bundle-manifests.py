from __future__ import annotations

import hashlib
import re
import unittest
from dataclasses import dataclass


PATTERNS = [
    re.compile(r"Authorization:\s*Bearer\s+[A-Za-z0-9._-]+", re.IGNORECASE),
    re.compile(r"password=([^\\s&]+)", re.IGNORECASE),
    re.compile(r"token=([^\\s&]+)", re.IGNORECASE),
    re.compile(r"[a-z0-9.-]+\\.internal\\.example\\.com", re.IGNORECASE),
]


@dataclass(frozen=True)
class RedactionResult:
    content: str
    replacements: int


@dataclass(frozen=True)
class ManifestEntry:
    name: str
    bytes_written: int
    sha256: str
    redactions: int


def redact_text(text: str) -> RedactionResult:
    replacements = 0
    redacted = text
    for pattern in PATTERNS:
        redacted, count = pattern.subn("<redacted>", redacted)
        replacements += count
    return RedactionResult(content=redacted, replacements=replacements)


def build_manifest_entry(name: str, redacted: RedactionResult) -> ManifestEntry:
    encoded = redacted.content.encode("utf-8")
    digest = hashlib.sha256(encoded).hexdigest()
    return ManifestEntry(
        name=name,
        bytes_written=len(encoded),
        sha256=digest,
        redactions=redacted.replacements,
    )


class RedactionTests(unittest.TestCase):
    def test_redacts_multiple_sensitive_values(self) -> None:
        text = (
            "Authorization: Bearer abc.def.ghi\n"
            "url=https://api.internal.example.com/payments?token=secret\n"
            "password=hunter2\n"
        )
        result = redact_text(text)
        self.assertNotIn("abc.def.ghi", result.content)
        self.assertNotIn("hunter2", result.content)
        self.assertEqual(result.replacements, 4)

    def test_manifest_uses_redacted_content_hash(self) -> None:
        result = redact_text("token=secret\n")
        entry = build_manifest_entry("service.log", result)
        self.assertEqual(entry.redactions, 1)
        self.assertEqual(len(entry.sha256), 64)
        self.assertGreater(entry.bytes_written, 0)


if __name__ == "__main__":
    unittest.main()
