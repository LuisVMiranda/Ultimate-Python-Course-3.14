# Auth, Session, and Authorization Hardening

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Separate authentication, sessions, and authorization.
- Review signed session cookies for tampering and expiration behavior.
- Use constant-time comparison for signatures.
- Enforce ownership and role checks in route-level workflows.
- Explain why educational auth examples still need production warnings.

## 🧠 Layman Explanation

Authentication answers "Who are you?" Sessions remember that answer between requests. Authorization answers "Are you allowed to do this specific thing?"

Mixing those ideas is dangerous. A person can be logged in and still not be allowed to read another person's note, delete an admin-only record, or export a private report.

> Key mental model: login proves identity; authorization proves permission for one action.

Hardening means checking that each layer has a clear job and fails closed when something looks wrong.

## 🌍 Why This Matters

Many real incidents are not caused by exotic cryptography attacks. They happen because an app trusts a user id from a request body, forgets an ownership check, accepts an expired session, leaks whether an email exists, or stores session secrets carelessly.

Backend developers must be disciplined around identity boundaries because mistakes here usually affect privacy, money, compliance, and user trust.

## 📚 Concept Walkthrough

| Concern | Question To Ask | Safer Habit |
|---|---|---|
| Authentication | Did the user prove identity? | Verify credentials with generic failures |
| Session integrity | Was the session changed by the client? | Sign session data and verify signatures |
| Session lifetime | Is the session too old? | Store issued/expiry times and reject expired data |
| Authorization | Can this user perform this action? | Check role and ownership for each action |
| Error handling | What does the public response reveal? | Avoid account-enumeration clues |
| Logging | What sensitive values appear in logs? | Log event type, not passwords or raw cookies |

Educational examples should teach the shape of these controls. Production systems should use mature frameworks, secure deployment settings, secret rotation, audit logs, and expert review.

## 💻 Code Example

This compact example signs simple session data and checks ownership before returning private content.

```python
from dataclasses import dataclass
from hashlib import sha256
import hmac
import time


SECRET_KEY = b"replace-with-environment-secret-in-real-deployments"


@dataclass(frozen=True)
class Session:
    user_id: int
    expires_at: int


@dataclass(frozen=True)
class Note:
    note_id: int
    owner_id: int
    body: str


def sign_payload(payload: str, secret_key: bytes = SECRET_KEY) -> str:
    signature = hmac.new(secret_key, payload.encode("utf-8"), sha256).hexdigest()
    return f"{payload}.{signature}"


def verify_signed_payload(token: str, secret_key: bytes = SECRET_KEY) -> str | None:
    try:
        payload, signature = token.rsplit(".", 1)
    except ValueError:
        return None

    expected = hmac.new(secret_key, payload.encode("utf-8"), sha256).hexdigest()
    if not hmac.compare_digest(signature, expected):
        return None
    return payload


def parse_session(token: str, now: int | None = None) -> Session | None:
    payload = verify_signed_payload(token)
    if payload is None:
        return None

    try:
        user_text, expiry_text = payload.split(":", 1)
        session = Session(user_id=int(user_text), expires_at=int(expiry_text))
    except ValueError:
        return None

    current_time = int(time.time()) if now is None else now
    if session.expires_at <= current_time:
        return None
    return session


def can_read_note(session: Session, note: Note) -> bool:
    return session.user_id == note.owner_id


def read_private_note(token: str, note: Note, now: int | None = None) -> str:
    session = parse_session(token, now=now)
    if session is None:
        return "Please sign in."
    if not can_read_note(session, note):
        return "Not found."
    return note.body


if __name__ == "__main__":
    expires = int(time.time()) + 900
    cookie_value = sign_payload(f"42:{expires}")
    note = Note(note_id=7, owner_id=42, body="Quarterly planning notes")
    print(read_private_note(cookie_value, note))
```

The hardcoded secret is only for a compact lesson example. Real apps must load secrets from protected environment or secret-management systems and rotate them carefully.

## ⚠️ Common Mistakes

- Trusting `user_id` from a form or query string.
- Checking only whether a user is logged in, not whether they own the object.
- Returning "email not found" and "wrong password" as separate public messages.
- Comparing signatures with normal equality instead of constant-time comparison.
- Keeping sessions valid forever.
- Logging raw cookies, passwords, reset tokens, or password hashes.

## 💡 Reminder

Every private action needs its own permission check.

## 🧼 Clean-Code Lens

- Give session parsing one clear function that returns `None` on failure.
- Keep ownership checks close to the route or service action.
- Use generic public failure messages and precise internal review notes.
- Keep secrets out of source code in real deployments.
- Add tests for tampered, expired, missing, and unauthorized sessions.

## 🧪 Practice Tasks

1. Write tests for `verify_signed_payload()` with a tampered token.
2. Write tests for `parse_session()` with an expired timestamp.
3. Add an `admin` role to a small action and keep ownership checks separate.
4. Change a route that reads a note so it accepts the current session user, not a submitted `user_id`.
5. Review an earlier login example for account-enumeration messages.
6. Write a residual-risk note about relying on framework session middleware in production.

## ✅ Knowledge Check

1. What is the difference between authentication and authorization?
2. Why does the example use `hmac.compare_digest()`?
3. Why should a route not trust `user_id` from a form body?
4. Why might an unauthorized private note return "Not found"?
5. What is wrong with sessions that never expire?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: identity versus permission
  CONSIDER: constant-time signature comparison
  CONSIDER: request body is user-controlled
  CONSIDER: avoid leaking record existence
  WATCH: stale sessions increase account-risk window
END
```

## 🔗 Resources

- [Official Python documentation: hmac](https://docs.python.org/3.14/library/hmac.html)
- [Official Python documentation: hashlib](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python documentation: time](https://docs.python.org/3.14/library/time.html)
- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

## 🧭 Takeaways

- Authentication, sessions, and authorization are related but different jobs.
- Signed session data must be verified and time-limited.
- Logged-in users still need per-action permission checks.
