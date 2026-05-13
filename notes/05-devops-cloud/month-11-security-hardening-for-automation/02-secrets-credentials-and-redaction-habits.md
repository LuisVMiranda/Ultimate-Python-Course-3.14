# Secrets, Credentials, and Redaction Habits

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Identify common places where automation sees secrets.
- Redact sensitive values before logging or reporting.
- Compare secret-like values without leaking them.
- Write tests that prove redaction works.

## 🧠 Layman Explanation

A secret is like a building key. You may need to use it to open a door, but you should not tape a photo of the key to the outside of the building.

Automation often receives keys through environment variables, config files, CI secrets, cloud profiles, or API tokens. Hardening means using the secret only where needed and keeping it out of reports, logs, exceptions, and screenshots.

> Key mental model: automation may need secrets to work, but reports should show evidence without showing the secret itself.

## 🌍 Why This Matters

Many real incidents start with exposed credentials: a token in a log, a `.env` file committed to a repository, a support bundle with raw headers, or a CI job that prints too much environment data.

Professional automation should assume reports will travel. Redaction belongs in code, not only in a manual review checklist.

## 📚 Concept Walkthrough

| Secret Surface | Example | Safer Habit |
|---|---|---|
| Environment variable | `DEPLOY_TOKEN` | Print key name and redacted value only |
| Config file | `.env`, JSON config | Keep out of Git and mask in reports |
| Header | `Authorization: Bearer ...` | Replace token portion before saving |
| CLI flag | `--token value` | Prefer environment or secret store |
| Comparison | submitted token vs expected token | Use constant-time comparison for equality checks |

## 💻 Code Example

```python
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
```

The example stores a fingerprint so reviewers can tell whether the same secret-like value appeared twice without seeing the value itself. This is useful for evidence, but fingerprints are not a replacement for a secret manager.

## ⚠️ Common Mistakes

- Redacting only `PASSWORD` and forgetting tokens, API keys, private keys, and authorization headers.
- Logging a full environment dictionary during CI debugging.
- Treating a hash as harmless in every context.
- Passing secrets as command-line arguments that may appear in shell history or process listings.
- Writing tests that check redaction happened but still leave the real secret in the expected test output.

## 💡 Reminder

If a value can grant access, treat every copy of it as sensitive: logs, exceptions, reports, screenshots, artifacts, and support bundles.

## 🧼 Clean-Code Lens

- Keep redaction rules centralized and tested.
- Use descriptive finding objects instead of free-form strings.
- Separate secret detection from text redaction.
- Use deterministic fingerprints only for review evidence.
- Keep test secrets fake and obviously invalid.

## 🧪 Practice Tasks

1. Add detection for keys ending in `_CREDENTIAL`.
2. Add a redaction rule for `client_secret=...`.
3. Add a report function that lists secret names and fingerprints.
4. Add a test proving a short secret is fully hidden.
5. Add a warning when a secret-like value is empty.

## ✅ Knowledge Check

1. Why should an automation report avoid printing raw environment values?
2. What is the purpose of a fingerprint in the example?
3. Why is redaction implemented before report generation?
4. What kind of comparison does `hmac.compare_digest()` support?
5. Why should test secrets be fake values?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: access risk, report sharing, fingerprint evidence, redaction layer
  CONSIDER: constant-time equality helper, fake fixtures, avoid real credentials
  WATCH: do not store or display production tokens in examples
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: secrets](https://docs.python.org/3.14/library/secrets.html)
- [Official Python 3.14 documentation: hmac](https://docs.python.org/3.14/library/hmac.html)
- [Official Python 3.14 documentation: hashlib](https://docs.python.org/3.14/library/hashlib.html)
- [OWASP Cheat Sheet Series: Secrets Management](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

## 🧭 Takeaways

- Secrets can leak through logs and reports, not only source code.
- Redaction should be automatic and tested.
- Review evidence can be useful without exposing the value itself.
