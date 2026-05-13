# Redaction Privacy And Bundle Manifests

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Redact common sensitive values from incident evidence.
- Track redaction counts without preserving the original secret.
- Build a manifest that describes collected files and checksums.
- Explain why evidence bundles need privacy review.

## 🧠 Layman Explanation

Redaction is like using a black marker before sharing a document. You keep enough context for the reader to understand the problem, but you remove details that could harm users, systems, or the company if copied too widely.

In an incident bundle, redaction should happen before files are packaged or shared.

> Key mental model: evidence is useful only when it is both informative and safe to handle.

## 🌍 Why This Matters

Incident evidence often contains authorization headers, API keys, private URLs, usernames, customer IDs, database names, and internal hostnames. A responder may need patterns and timestamps, but not raw credentials.

A manifest helps reviewers see what was collected, how large it was, how many redactions happened, and whether files changed after collection.

## 📚 Concept Walkthrough

| Item | Purpose | Safe Detail |
|---|---|---|
| Redacted content | Removes sensitive values | `Authorization: <redacted>` |
| Redaction count | Shows privacy work happened | `3` replacements |
| Checksum | Detects accidental file changes | SHA-256 of redacted bytes |
| Manifest | Bundle table of contents | File names, sizes, hashes |
| Review note | Human-readable caution | "Do not attach unredacted logs" |

## 💻 Code Example

```python
from __future__ import annotations

import hashlib
import re
import unittest
from dataclasses import dataclass


PATTERNS = [
    re.compile(r"Authorization:\s*Bearer\s+[A-Za-z0-9._-]+", re.IGNORECASE),
    re.compile(r"password=([^\s&]+)", re.IGNORECASE),
    re.compile(r"token=([^\s&]+)", re.IGNORECASE),
    re.compile(r"[a-z0-9.-]+\.internal\.example\.com", re.IGNORECASE),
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
```

This code does not claim to catch every possible secret. It teaches the habit: redact before packaging, count what changed, and hash the safe version.

## ⚠️ Common Mistakes

- Saving unredacted files and redacted files in the same shareable folder.
- Logging the original secret while reporting that it was redacted.
- Treating regex redaction as perfect security.
- Hashing unredacted content and then sharing that digest with too many people.
- Omitting manifest details, which makes the bundle hard to audit.

## 💡 Reminder

Redaction is a risk-reduction step, not a guarantee. Sensitive incidents still need human privacy and security review.

## 🧼 Clean-Code Lens

- Keep redaction patterns centralized and testable.
- Return counts so tests can verify expected replacements.
- Hash the redacted bytes that will actually be shared.
- Keep file names boring and predictable.
- Avoid printing evidence content by default.

## 🧪 Practice Tasks

1. Add a redaction pattern for `api_key=...`.
2. Add a pattern for email addresses and discuss when that may remove useful context.
3. Add `source_bytes` to `ManifestEntry` without storing original content.
4. Add a test that proves internal hostnames are removed case-insensitively.
5. Write a short review checklist for sharing a bundle with another team.

## ✅ Knowledge Check

1. Why should redaction happen before packaging evidence?
2. Why is a redaction count useful?
3. Why should the manifest hash the redacted content?
4. What is dangerous about saving unredacted and redacted files together?
5. Why is regex redaction not a complete privacy program?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: before sharing, reviewability, checksum of shared bytes
  CONSIDER: counts without originals, folder separation, human security review
  WATCH: redaction reduces risk but does not prove all secrets are gone
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: re](https://docs.python.org/3.14/library/re.html)
- [Official Python 3.14 documentation: hashlib](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

## 🧭 Takeaways

- Incident bundles must protect people and systems, not only explain failures.
- Redaction should be tested with realistic sensitive strings.
- Manifests make evidence bundles easier to review and trust.
