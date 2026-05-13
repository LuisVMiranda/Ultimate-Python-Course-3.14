# 05 - Token Policy, Validation, and Expiration

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Define a token policy with allowed purposes, lifetimes, and replay rules.
- Validate token records before accepting a submitted token.
- Explain expiration, revocation, and one-time-use behavior.
- Separate token verification from user-facing error messages.
- Build policy checks that are easy to test.

## 🧠 Layman Explanation

A secure token is not only the random text in a link. It also needs rules. What is it for? How long does it work? Can it be used twice? What happens if someone asks for a new one?

Without policy, a strong token can still be dangerous because it may last too long, work in the wrong place, or keep working after it should be retired.

> Mental model: randomness makes a token hard to guess; policy decides when the token is allowed to matter.

## 🌍 Why This Matters

Account recovery, invitations, device approvals, and email confirmations all need different rules. A password reset token may last 15 minutes and work once. An invite might last several days. A CSRF token might be tied to a session.

Real systems should also avoid telling attackers whether a token ID, user, or purpose exists. Internal audit records can be specific; external messages should stay generic.

## 📚 Concept Walkthrough

| Policy Rule | What It Prevents | Example |
|---|---|---|
| Purpose binding | Token reuse across workflows | Password reset token cannot confirm email |
| Expiration | Old link replay | Reject after `expires_at` |
| Revocation | Manual shutdown | Disable tokens after account risk |
| One-time use | Replay after success | Mark used after successful verification |
| Generic errors | Token enumeration | Show "invalid or expired token" |
| Audit reason | Reviewable evidence | Store `expired`, `used`, or `purpose_mismatch` internally |

Policy checks should run before any state-changing action.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta


@dataclass(frozen=True)
class TokenRecord:
    token_id: str
    subject: str
    purpose: str
    expires_at: datetime
    used_at: datetime | None = None
    revoked: bool = False


@dataclass(frozen=True)
class PolicyDecision:
    allowed: bool
    internal_reason: str
    public_message: str = "token is invalid or expired"


ALLOWED_PURPOSES = {"password_reset", "email_confirm", "invite"}


def validate_token_policy(record: TokenRecord, expected_purpose: str, now: datetime) -> PolicyDecision:
    if expected_purpose not in ALLOWED_PURPOSES:
        raise ValueError("expected purpose is not supported")
    if record.purpose != expected_purpose:
        return PolicyDecision(False, "purpose_mismatch")
    if record.revoked:
        return PolicyDecision(False, "revoked")
    if record.used_at is not None:
        return PolicyDecision(False, "already_used")
    if now >= record.expires_at:
        return PolicyDecision(False, "expired")
    return PolicyDecision(True, "accepted", "token accepted")


def mark_token_used(record: TokenRecord, now: datetime) -> TokenRecord:
    if record.used_at is not None:
        raise ValueError("token is already used")
    return replace(record, used_at=now)


if __name__ == "__main__":
    current_time = datetime.now(UTC)
    token = TokenRecord(
        token_id="tok_001",
        subject="learner@example.com",
        purpose="password_reset",
        expires_at=current_time + timedelta(minutes=15),
    )
    decision = validate_token_policy(token, "password_reset", current_time)
    print(decision.public_message)
    print(mark_token_used(token, current_time).used_at is not None)
```

This policy code does not check the token digest. It decides whether a record is allowed to be considered usable after cryptographic verification succeeds.

## ⚠️ Common Mistakes

- Checking the digest but ignoring expiration.
- Letting password reset tokens work more than once.
- Returning detailed public errors such as "token exists but purpose is wrong."
- Deleting all evidence immediately and losing auditability.
- Mixing policy decisions, database writes, and user messages in one large function.
- Forgetting to test boundary times exactly at expiration.

## 💡 Reminder

Use detailed internal reasons for engineering evidence and generic public messages for user-facing security boundaries.

## 🧼 Clean-Code Lens

- Keep policy checks pure where possible.
- Pass `now` as a parameter so tests can control time.
- Store `used_at` instead of only a boolean when audit evidence matters.
- Use explicit purpose names.
- Separate verification, policy, state update, and reporting.

## 🧪 Practice Tasks

1. Add a `max_attempts` field and policy check.
2. Write a test for a token that expires exactly at `now`.
3. Add an `invite` policy with a longer maximum lifetime.
4. Draft a generic public error message for token failures.
5. List which policy reasons should be visible only to maintainers.

## ✅ Knowledge Check

1. Why is secure randomness not enough without token policy?
2. Why should a token have one intended purpose?
3. Why pass `now` into policy functions during tests?
4. Why should public token errors be generic?
5. What does one-time use prevent?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: expiration, purpose, replay, revocation
END

CHECK 2
BEGIN
  CONSIDER: boundary, workflow, cross-use prevention
END

CHECK 3
BEGIN
  CONSIDER: deterministic test, edge time, no sleeping
END

CHECK 4
BEGIN
  CONSIDER: enumeration, leakage, attacker feedback
END

CHECK 5
BEGIN
  CONSIDER: stolen link, reuse after success, audit
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `datetime`](https://docs.python.org/3.14/library/datetime.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)

## 🧭 Takeaways

- Token safety combines randomness, cryptographic verification, and policy.
- Generic public messages reduce attacker feedback.
- Pure policy functions are easier to test and review.
