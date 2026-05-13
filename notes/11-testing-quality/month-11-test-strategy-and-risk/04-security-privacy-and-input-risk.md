# Security, Privacy, And Input Risk

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Include security and privacy risk in a test strategy.
- Identify sensitive boundaries around input, files, secrets, and logs.
- Write safe local checks using fictional data.
- Avoid test plans that accidentally encourage harmful behavior.

## 🧠 Layman Explanation

Some bugs are embarrassing. Some bugs are dangerous. A typo in a public help page is not the same as exposing a private note, accepting unsafe input, or printing a secret into logs.

Security-aware testing asks, "Could this behavior help the wrong person or expose the wrong data?"

> Key mental model: quality is incomplete if it ignores who can access data and what input can do.

## 🌍 Why This Matters

Modern Python apps often handle user input, files, tokens, API responses, environment variables, exports, and logs. Tests should protect those boundaries without using real secrets or attacking live systems.

This lesson stays defensive:

- No network probing.
- No credential testing against real services.
- No malware, exploit payloads, or bypass instructions.
- No private customer data.
- No real user-folder scanning.

The goal is to plan and test safe behavior locally.

## 📚 Concept Walkthrough

| Boundary | Risk Question | Safe Test Strategy |
|---|---|---|
| User input | Can bad input crash or confuse the app? | Local validation examples |
| File paths | Can input escape the intended workspace? | Boundary checks with fake paths |
| Secrets | Can tokens appear in output? | Redaction tests with fake tokens |
| Permissions | Can the wrong role do the action? | Role matrix tests |
| Logs | Can private details leak? | Public-message assertions |

Security tests should be authorized, local, and proportionate. A beginner course should build habits that transfer to professional review without crossing legal or ethical lines.

## 💻 Code Example

This example creates a safe local role-and-redaction test plan for a fictional ticket export.

```python
from __future__ import annotations

from dataclasses import dataclass


SENSITIVE_WORDS = ("password", "token", "secret")
ALLOWED_ROLES = {"agent", "manager", "auditor"}


@dataclass(frozen=True)
class ExportScenario:
    role: str
    includes_private_notes: bool
    message: str


def can_export_private_notes(role: str) -> bool:
    if role not in ALLOWED_ROLES:
        raise ValueError("unknown role")
    return role == "manager"


def redact_message(message: str) -> str:
    words = message.split()
    safe_words = [
        "[redacted]" if any(marker in word.lower() for marker in SENSITIVE_WORDS) else word
        for word in words
    ]
    return " ".join(safe_words)


def evaluate_export_scenario(scenario: ExportScenario) -> list[str]:
    checks: list[str] = []
    allowed_private_export = can_export_private_notes(scenario.role)

    if scenario.includes_private_notes and not allowed_private_export:
        checks.append("reject private-note export for this role")
    else:
        checks.append("allow export shape check")

    redacted = redact_message(scenario.message)
    if redacted != scenario.message:
        checks.append("assert sensitive words are redacted")
    return checks


def demo() -> None:
    scenario = ExportScenario(
        role="agent",
        includes_private_notes=True,
        message="Fictional note mentions password reset but no real secret.",
    )
    for check in evaluate_export_scenario(scenario):
        print(check)


if __name__ == "__main__":
    demo()
```

## ⚠️ Common Mistakes

- Using real tokens or real private records in tests.
- Testing only successful paths and skipping permission denials.
- Letting assertion messages reveal private paths or values.
- Calling live services while trying to test defensive behavior.
- Treating security as a separate activity that happens after quality work.

## 💡 Reminder

Security and privacy tests should use fake data, local checks, and clear permission expectations.

## 🧼 Clean-Code Lens

- Keep role rules in small functions that tests can inspect.
- Use fake secrets that are obviously fake.
- Assert public error messages rather than raw exception internals.
- Keep file and export tests inside controlled workspace fixtures.
- Prefer allowlists for roles, extensions, and destinations.

## 🧪 Practice Tasks

1. Add a `"viewer"` role that cannot export private notes.
2. Add `"api-key"` as a sensitive marker.
3. Write a role matrix with expected export permissions.
4. Add a scenario where a manager exports only public notes.
5. Explain why this lesson does not test a live production service.

## ✅ Knowledge Check

1. Why should tests avoid real secrets?
2. What role can export private notes in the example?
3. Why are permission-denial tests important?
4. What does `redact_message()` protect?
5. What makes a security test unauthorized or unsafe?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: leakage, logs, repository, repeatability
END

CHECK 2
BEGIN
  KEYWORDS: manager, explicit permission
END

CHECK 3
BEGIN
  KEYWORDS: least privilege, wrong role, sensitive data
END

CHECK 4
BEGIN
  KEYWORDS: public output, fake secrets, sensitive words
END

CHECK 5
BEGIN
  KEYWORDS: no authorization, live target, harmful probing
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [Official Python 3.14 documentation: string methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)
- [OWASP Web Security Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)

## 🧭 Takeaways

- Security and privacy are quality concerns.
- Safe tests use fictional data and controlled local boundaries.
- Permission denial deserves explicit test coverage.
- Test reports should not leak the private data they are meant to protect.
