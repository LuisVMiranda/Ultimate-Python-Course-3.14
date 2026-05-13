# 04 - Secrets Lifecycle, Storage, and Redaction

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the lifecycle of a secret from creation to revocation.
- Read a demo HMAC key from the environment instead of source code.
- Redact token-like values before writing logs or reports.
- Describe storage boundaries for secrets, digests, and metadata.
- Avoid examples that normalize secret leaks.

## 🧠 Layman Explanation

A secret is not just a string. It has a life. Someone creates it, stores it, uses it, rotates it, limits who can read it, and eventually retires it.

If code treats secrets like ordinary settings, they spread. They end up in source control, screenshots, support tickets, logs, crash reports, and chat messages.

> Mental model: a secret has a lifecycle; every copy increases the number of places you must protect.

## 🌍 Why This Matters

Professional teams handle secrets through password managers, cloud secret stores, environment injection, deployment policy, and access review. Beginner examples should not pretend that a `.py` file with `SECRET_KEY = "abc"` is a safe pattern.

For this course, the safe training boundary is: fake demo keys, local environment variables, redacted output, and no real credentials.

## 📚 Concept Walkthrough

| Secret Stage | Professional Question | Training Habit |
|---|---|---|
| Creation | Was it generated with enough randomness? | Use fake but realistic length for demos |
| Storage | Who can read it at rest? | Do not commit secrets to source files |
| Use | Is it exposed to logs or errors? | Pass only where needed |
| Rotation | Can old keys be retired safely? | Track `key_id` in records |
| Revocation | Can access be stopped quickly? | Expire or disable dependent tokens |
| Evidence | Can reviewers see what happened safely? | Redact raw values in reports |

## 💻 Code Example

```python
from __future__ import annotations

import os
import re
from dataclasses import dataclass


TOKEN_PATTERN = re.compile(r"(?i)(token|api_key|secret|password)=([A-Za-z0-9._~+/=-]+)")


@dataclass(frozen=True)
class DemoKey:
    key_id: str
    value: bytes


def load_demo_hmac_key() -> DemoKey:
    key_id = os.environ.get("TRAINING_HMAC_KEY_ID", "training-key-v1")
    raw_key = os.environ.get("TRAINING_HMAC_KEY")
    if raw_key is None:
        raw_key = "training-demo-key-that-is-not-for-real-systems-0001"
    if len(raw_key.encode("utf-8")) < 32:
        raise ValueError("TRAINING_HMAC_KEY must be at least 32 bytes for this demo")
    return DemoKey(key_id=key_id, value=raw_key.encode("utf-8"))


def redact_secret_text(text: str) -> str:
    redacted = TOKEN_PATTERN.sub(lambda match: f"{match.group(1)}=[REDACTED]", text)
    if len(redacted) > 300:
        return redacted[:300] + "...[TRUNCATED]"
    return redacted


def audit_line(action: str, key: DemoKey, detail: str) -> str:
    allowed_actions = {"issued", "verified", "expired", "revoked"}
    if action not in allowed_actions:
        raise ValueError("unsupported audit action")
    safe_detail = redact_secret_text(detail)
    return f"action={action} key_id={key.key_id} detail={safe_detail}"


if __name__ == "__main__":
    demo_key = load_demo_hmac_key()
    print(audit_line("issued", demo_key, "token=abc123 email=learner@example.com"))
```

The environment fallback is a fake training key, not a production recommendation. Real systems should use an approved secret manager or deployment system.

## ⚠️ Common Mistakes

- Committing real keys to source code, Markdown, issue trackers, or screenshots.
- Logging environment variables for debugging.
- Rotating a key without knowing which records used the old key.
- Redacting only exact variable names and missing `api_key`, `secret`, or `password`.
- Treating token digests as public data.
- Keeping every historical secret forever because rotation is inconvenient.

## 💡 Reminder

The safest secret is the one your code never receives. When your code must receive a secret, minimize where it travels.

## 🧼 Clean-Code Lens

- Centralize secret loading and validation.
- Keep key identifiers separate from key values.
- Redact before report writing, not after report publishing.
- Truncate long suspicious text in audit output.
- Use fake keys in examples and say so plainly.

## 🧪 Practice Tasks

1. Add support for `TRAINING_HMAC_KEY_PREVIOUS_ID` metadata without loading another key.
2. Extend `redact_secret_text` to redact `Authorization: Bearer ...`.
3. Write a short policy for where demo reports may be stored.
4. Explain why `key_id` is useful during rotation.
5. Review a fake log line and mark which parts should be redacted.

## ✅ Knowledge Check

1. Why is a secret lifecycle more than just storing a value?
2. Why should keys not be hard-coded in source files?
3. What is the difference between a key ID and a key value?
4. Why should redaction happen before writing reports?
5. Why are fake training keys still useful in examples?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: create, store, use, rotate, revoke, audit
END

CHECK 2
BEGIN
  CONSIDER: source control, review access, accidental sharing
END

CHECK 3
BEGIN
  CONSIDER: label, lookup, sensitive bytes, rotation
END

CHECK 4
BEGIN
  CONSIDER: copied files, logs, tickets, irreversible exposure
END

CHECK 5
BEGIN
  CONSIDER: safe practice, realistic shape, no real credential
END
```

## 🔗 Resources

- [Python 3.14 `os`](https://docs.python.org/3.14/library/os.html)
- [Python 3.14 `re`](https://docs.python.org/3.14/library/re.html)
- [Python 3.14 `getpass`](https://docs.python.org/3.14/library/getpass.html)
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

## 🧭 Takeaways

- Secrets need lifecycle thinking, not casual string handling.
- Key IDs can be shareable metadata; key values are sensitive.
- Redaction, truncation, and fake fixtures protect learners from unsafe habits.
