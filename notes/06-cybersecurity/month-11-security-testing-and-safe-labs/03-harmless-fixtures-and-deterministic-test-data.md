# 03 - Harmless Fixtures and Deterministic Test Data

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why security tests should use fictional deterministic data.
- Build small fixtures for logs, accounts, and tokens without exposing real secrets.
- Redact sensitive-looking values before report output.
- Keep fixture setup repeatable across Windows, macOS, and Linux.

## 🧠 Layman Explanation

A fixture is a practice prop. A medical student might practice on a model before helping a real patient. A developer can practice security testing with fake logs, fake users, and fake tokens before touching real systems.

Deterministic means the fixture behaves the same way each time. If the same input causes the same result, failures are easier to understand.

> Mental model: fake data should be realistic enough to teach, but harmless enough to share.

## 🌍 Why This Matters

Security teams often deal with private logs, account names, IP addresses, and tokens. Training material must not normalize copying real production data into tests. Professional tests use carefully designed fixtures that represent the risk without exposing people or secrets.

Good fixtures also make automation stable. A flaky security test is easy to ignore.

## 📚 Concept Walkthrough

| Fixture Type | Safe Example | Unsafe Shortcut |
|---|---|---|
| User record | `learner@example.test` | Real employee email |
| Token | `demo-token-000000` | Real API token |
| IP address | Documentation ranges or placeholders | Real customer IP |
| Log line | Fictional auth event | Copied production log |
| File path | Workspace-local training folder | User home directory scan |

## 💻 Code Example

```python
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path


TOKEN_RE = re.compile(r"(?i)(token|api[_-]?key)\s*[:=]\s*([a-z0-9._-]{8,})")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


@dataclass(frozen=True)
class AuthFixture:
    username: str
    email: str
    event: str
    source_ip: str
    note: str


def make_auth_fixtures() -> list[AuthFixture]:
    return [
        AuthFixture("learner", "learner@example.test", "login_failed", "203.0.113.10", "token=demo-token-000000"),
        AuthFixture("analyst", "analyst@example.test", "login_ok", "203.0.113.11", "routine lab event"),
    ]


def redact_text(text: str) -> str:
    redacted = TOKEN_RE.sub(lambda match: f"{match.group(1)}=[TOKEN]", text)
    return EMAIL_RE.sub("[EMAIL]", redacted)


def write_fixture_file(path: Path) -> None:
    rows = [asdict(item) for item in make_auth_fixtures()]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rows, indent=2), encoding="utf-8")


if __name__ == "__main__":
    output = Path.cwd() / ".verification-temp" / "month11-fixtures" / "auth-events.json"
    write_fixture_file(output)
    preview = redact_text(output.read_text(encoding="utf-8"))
    print(preview)
```

The email domain `example.test` and documentation-style IP addresses keep the fixture fictional. The redactor still treats them as sensitive-looking values because reports should model privacy hygiene.

## ⚠️ Common Mistakes

- Copying real logs into a course exercise.
- Using live tokens and assuming redaction will catch everything.
- Making fixtures random when the test does not need randomness.
- Placing generated test files in unpredictable system locations.
- Forgetting that screenshots and reports can leak fixture values too.

## 💡 Reminder

Realistic does not mean real. A fixture should represent the shape of a risk, not expose an actual person or system.

## 🧼 Clean-Code Lens

- Create fixtures with named factory functions.
- Keep generated files inside a known workspace-local folder.
- Use reserved or fictional values where possible.
- Redact before previews, reports, or assertion messages.
- Keep fixture data small enough for review.

## 🧪 Practice Tasks

1. Add a third fixture for a locked account event.
2. Add a `risk_label` field with values such as `low` or `review`.
3. Write a test that confirms raw emails do not appear in a redacted preview.
4. Add a fixture note that looks like an API key and confirm it is redacted.
5. Explain why random user names would make this lesson harder to debug.

## ✅ Knowledge Check

1. What makes a fixture harmless?
2. Why is deterministic data useful in security tests?
3. Why should fake-looking secrets still be redacted in reports?
4. What is risky about copying production logs into tests?
5. Why should generated fixture files stay in a known workspace folder?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: fictional, local, no real accounts, no real secrets
END

QUESTION 2
BEGIN
  CONSIDER: repeatable failure, easier review, stable reports
END

QUESTION 3
BEGIN
  CONSIDER: habit, report safety, same workflow for real data later
END

QUESTION 4
BEGIN
  CONSIDER: privacy, authorization, accidental disclosure
END

QUESTION 5
BEGIN
  CONSIDER: cleanup, boundary checks, reproducible paths
END
```

## 🔗 Resources

- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `re`](https://docs.python.org/3.14/library/re.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

## 🧭 Takeaways

- Fixtures should be fictional, small, and repeatable.
- Redaction is useful even when the data is fake.
- Workspace-local generated files are easier to clean and review.
- Safe labs teach professional habits without exposing real systems.

