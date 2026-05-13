# 02 - Secure Randomness and Token Generation

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why security tokens need unpredictability.
- Generate URL-safe tokens with Python's `secrets` module.
- Attach purpose, owner, and expiration metadata without exposing the raw token.
- Avoid predictable token sources such as timestamps and usernames.
- Test token shape and metadata without weakening production randomness.

## 🧠 Layman Explanation

A reset token is like a temporary spare key. If someone can guess it, they can walk through the door. If the system keeps a copy of the key in a public place, losing the database becomes worse.

Secure randomness is how Python asks the operating system for values that attackers should not be able to predict. The `secrets` module exists for this job.

> Mental model: a security token should be easy for the right user to carry and painfully hard for everyone else to guess.

## 🌍 Why This Matters

Password reset links, email confirmation links, invitation links, API setup flows, CSRF defenses, and one-time approvals all depend on token quality. A predictable token can turn a normal account feature into an account takeover path.

In real work, token generation is only half the problem. Teams also need expiration rules, purpose binding, one-time-use tracking, careful storage, and log redaction.

## 📚 Concept Walkthrough

| Design Choice | Safer Practice | Reason |
|---|---|---|
| Random source | `secrets.token_urlsafe()` | Uses a security-focused randomness source |
| Token size | Enough bytes for the risk | Longer tokens are harder to guess |
| Purpose | Store `password_reset`, `invite`, or similar | Prevents one token type from being reused elsewhere |
| Storage | Store digest, not raw token | Database reads should not reveal usable tokens |
| Logging | Redact token value | Logs often travel to many systems |
| Testing | Check properties, not exact random values | Tests should not replace randomness with weak production code |

## 💻 Code Example

```python
from __future__ import annotations

import secrets
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta


@dataclass(frozen=True)
class IssuedToken:
    token: str
    purpose: str
    subject: str
    expires_at: datetime


def issue_token(subject: str, purpose: str, lifetime_minutes: int = 20) -> IssuedToken:
    if not subject.strip():
        raise ValueError("subject is required")
    if purpose not in {"password_reset", "email_confirm", "invite"}:
        raise ValueError("unsupported token purpose")
    if not 1 <= lifetime_minutes <= 60:
        raise ValueError("token lifetime must be between 1 and 60 minutes")

    token = secrets.token_urlsafe(32)
    return IssuedToken(
        token=token,
        purpose=purpose,
        subject=subject.strip().lower(),
        expires_at=datetime.now(UTC) + timedelta(minutes=lifetime_minutes),
    )


def redacted_token_preview(token: str) -> str:
    if len(token) <= 8:
        return "[REDACTED]"
    return f"{token[:4]}...[REDACTED]...{token[-4:]}"


if __name__ == "__main__":
    issued = issue_token("learner@example.com", "password_reset")
    print(f"Send this token through the approved private channel: {issued.token}")
    print(f"Safe log preview: {redacted_token_preview(issued.token)}")
    print(f"Purpose: {issued.purpose}; expires: {issued.expires_at.isoformat()}")
```

The raw token appears only where the program would hand it to the approved delivery path. Logs and reports should use the redacted preview.

## ⚠️ Common Mistakes

- Using `random.random()`, `uuid.uuid4()`, timestamps, or usernames as reset tokens.
- Making tokens short because long links look less tidy.
- Letting one token work for multiple purposes.
- Writing raw tokens to logs, analytics, bug reports, or screenshots.
- Writing tests that expect one exact token value from a random generator.

## 💡 Reminder

Use `secrets` for security-sensitive randomness. Use `random` for simulations, games, and non-security choices.

## 🧼 Clean-Code Lens

- Validate purpose and lifetime before issuing a token.
- Keep the token object small and explicit.
- Keep raw-token output close to the delivery boundary.
- Use UTC timestamps for expiration metadata.
- Make redaction a helper so reports and logs stay consistent.

## 🧪 Practice Tasks

1. Add a `team_invite` purpose with a 7-day maximum lifetime.
2. Add a function that returns safe audit metadata without the raw token.
3. Write a test that checks token length is above a minimum without expecting exact text.
4. Explain why a reset token should expire.
5. List two places where raw tokens should never be copied.

## ✅ Knowledge Check

1. Why does Python provide `secrets` when `random` already exists?
2. Why should a token have a purpose?
3. Why should token tests avoid exact expected random values?
4. Why is a redacted preview safer than logging the whole token?
5. What does expiration reduce after a token is issued?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: security randomness, unpredictability, operating system
END

CHECK 2
BEGIN
  CONSIDER: scope, misuse prevention, one token one job
END

CHECK 3
BEGIN
  CONSIDER: nondeterminism, properties, no weak production hook
END

CHECK 4
BEGIN
  CONSIDER: logs, support systems, incident exposure
END

CHECK 5
BEGIN
  CONSIDER: replay window, stolen link, stale access
END
```

## 🔗 Resources

- [Python 3.14 `secrets`](https://docs.python.org/3.14/library/secrets.html)
- [Python 3.14 `datetime`](https://docs.python.org/3.14/library/datetime.html)
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)

## 🧭 Takeaways

- Security tokens need secure randomness, purpose, lifetime, and careful handling.
- `secrets.token_urlsafe()` is the standard-library default for URL-safe tokens.
- Token values are sensitive even when they expire quickly.
