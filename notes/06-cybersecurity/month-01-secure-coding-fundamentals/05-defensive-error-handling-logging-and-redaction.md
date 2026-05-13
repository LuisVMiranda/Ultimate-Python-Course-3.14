# 05 - Defensive Error Handling, Logging, and Redaction

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why error handling is part of security.
- Redact sensitive-looking data before logging or reporting.
- Return safe user-facing messages.
- Keep detailed evidence useful without leaking secrets.
- Test redaction rules with realistic examples.

## 🧠 Layman Explanation

When something goes wrong, you want a useful receipt, not a public diary. A receipt says enough to solve the problem. A diary may reveal private details, secrets, or internal paths that other people should not see.

Logs and error reports are receipts for software. They help developers debug, but they must not expose passwords, tokens, private file paths, or unnecessary personal data.

> Mental model: logs are shared evidence, so write them as if a teammate, auditor, or support system may read them later.

## 🌍 Why This Matters

Many incidents are made worse by logs. A failed login may print an authorization header. A config error may reveal a secret. A crash report may include a full local path. Defensive Python programs separate what the user sees, what the developer records, and what must be redacted everywhere.

## 📚 Concept Walkthrough

| Concern | Risk | Defensive Habit |
|---|---|---|
| Raw exception text | Internal details leak | Map to safe messages |
| Tokens in logs | Credential exposure | Redact known patterns |
| Full local paths | Privacy and environment leaks | Report path category or filename |
| Silent failure | No evidence for review | Record safe structured findings |
| Overbroad catching | Real bugs disappear | Catch expected exceptions narrowly |

Redaction means replacing sensitive data with a placeholder such as `[REDACTED]`.

## 💻 Code Example

```python
import re
import unittest


SECRET_PATTERNS = [
    re.compile(r"(?i)(token=)[A-Za-z0-9._-]+"),
    re.compile(r"(?i)(password=)[^&\s]+"),
    re.compile(r"(?i)(authorization:\s*bearer\s+)[A-Za-z0-9._-]+"),
]


def redact_message(message: str) -> str:
    redacted = message
    for pattern in SECRET_PATTERNS:
        redacted = pattern.sub(lambda match: match.group(1) + "[REDACTED]", redacted)
    return redacted


def safe_error_summary(operation: str, error: Exception) -> dict[str, str]:
    return {
        "operation": operation,
        "status": "failed",
        "safe_message": "The operation failed validation or processing.",
        "debug_hint": redact_message(type(error).__name__),
    }


def parse_positive_limit(raw_value: str) -> int:
    try:
        value = int(raw_value)
    except ValueError as exc:
        raise ValueError("Limit must be a whole number.") from exc

    if not 1 <= value <= 100:
        raise ValueError("Limit must be between 1 and 100.")
    return value


class RedactionTests(unittest.TestCase):
    def test_redacts_token_and_password(self) -> None:
        message = "token=abc123 password=hunter2"
        self.assertEqual(redact_message(message), "token=[REDACTED] password=[REDACTED]")

    def test_redacts_bearer_token(self) -> None:
        message = "Authorization: Bearer abc.def.ghi"
        self.assertIn("[REDACTED]", redact_message(message))

    def test_limit_validation(self) -> None:
        self.assertEqual(parse_positive_limit("25"), 25)
        with self.assertRaises(ValueError):
            parse_positive_limit("1000")


if __name__ == "__main__":
    unittest.main()
```

The code returns safe summaries and tests redaction. It does not pretend regex is perfect; it makes the beginner habit visible and testable.

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Approach |
|---|---|---|
| Printing raw exceptions to users | Reveals implementation details | Use safe user-facing messages |
| Logging full request payloads | Secrets and private data leak | Log selected fields |
| Redacting only lowercase names | Case variants escape | Use case-insensitive patterns |
| Catching `Exception` everywhere | Hides bugs | Catch expected errors near the boundary |
| No redaction tests | Rules drift | Test realistic secret patterns |

## 💡 Reminder

Good logs answer "what happened?" without exposing "what should remain private?"

## 🧼 Clean-Code Lens

- Keep redaction in one reusable function.
- Test redaction with realistic fake secrets.
- Separate safe user messages from developer evidence.
- Keep exceptions specific and intentional.
- Prefer structured summaries over long raw strings.

## 🧪 Practice Tasks

1. Add a redaction rule for `api_key=...`.
2. Add a test that proves mixed-case `Password=` is redacted.
3. Write a safe user message for an invalid CSV upload.
4. Explain why logs should avoid full raw payloads.

## ✅ Knowledge Check

1. Why can error messages become a security risk?
2. What is redaction?
3. Why should redaction rules be tested?
4. What is the problem with logging full payloads?
5. Why should user-facing errors differ from developer evidence?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: regex pattern, case-insensitive match, fake secret, safe wording
  WATCH: raw payload, stack trace exposure, overbroad exception handling
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: information leak, placeholder, regression, private data, audience separation
END
```

## 🔗 Resources

- [Python 3.14 `logging`](https://docs.python.org/3.14/library/logging.html)
- [Python 3.14 `re`](https://docs.python.org/3.14/library/re.html)
- [Python 3.14 Tutorial: Errors and Exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

## 🧭 Takeaways

- Logs are security-sensitive output.
- Redaction should happen before shared evidence is written.
- Safe user messages should not expose internals.
- Tests protect redaction rules from accidental weakening.
- Defensive error handling is part of reliable engineering.
