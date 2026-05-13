# Session Cookies And Flash Messages

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the difference between a cookie and server-side session data.
- Create a random session identifier with `secrets`.
- Sign a session cookie value with `hmac`.
- Use a flash message to show one confirmation after a redirect.

## 🧠 Layman Explanation

HTTP forgets. Each request arrives like a new conversation unless the browser sends a small reminder. A cookie is that reminder. A session is the server-side notebook that uses the reminder to find temporary state.

> Key mental model: store the secret or sensitive state on the server; let the cookie carry only a careful reference.

## 🌍 Why This Matters

Real web apps use sessions for login state, CSRF protection, shopping carts, multi-step forms, and one-time messages. This lesson does not build production authentication. It teaches the shape: random identifiers, signed cookie values, server-side storage, expiration thinking, and careful limits.

Cookies are security-sensitive. A local learning implementation is useful for understanding, but mature frameworks provide hardened session systems for production.

## 📚 Concept Walkthrough

| Concept | Meaning | Safer Habit |
|---|---|---|
| Cookie | Small browser-stored value sent with requests | Keep it minimal. |
| Session ID | Random lookup key | Generate with `secrets.token_urlsafe()`. |
| Signature | Tamper-evidence for cookie content | Use HMAC with a server secret. |
| Session store | Server-side data map | Store sensitive state here, not in the cookie. |
| Flash message | One-time message after redirect | Read once, then delete. |
| Expiration | Time limit for trust | Keep learning sessions short-lived. |

## 💻 Code Example

This small session helper signs a session ID and verifies it later. It is for learning, not a replacement for a framework session library.

```python
import hmac
import secrets
from dataclasses import dataclass, field
from hashlib import sha256


SERVER_SECRET = b"local-learning-secret-change-me"


@dataclass
class SessionStore:
    data: dict[str, dict[str, str]] = field(default_factory=dict)

    def create(self) -> str:
        session_id = secrets.token_urlsafe(32)
        self.data[session_id] = {}
        return session_id

    def flash(self, session_id: str, message: str) -> None:
        self.data.setdefault(session_id, {})["flash"] = message

    def pop_flash(self, session_id: str) -> str:
        return self.data.setdefault(session_id, {}).pop("flash", "")


def sign_value(value: str, secret: bytes = SERVER_SECRET) -> str:
    signature = hmac.new(secret, value.encode("utf-8"), sha256).hexdigest()
    return f"{value}.{signature}"


def verify_signed_value(signed_value: str, secret: bytes = SERVER_SECRET) -> str | None:
    try:
        value, signature = signed_value.rsplit(".", 1)
    except ValueError:
        return None

    expected = hmac.new(secret, value.encode("utf-8"), sha256).hexdigest()
    if not hmac.compare_digest(signature, expected):
        return None
    return value


store = SessionStore()
session_id = store.create()
cookie_value = sign_value(session_id)
verified_session_id = verify_signed_value(cookie_value)

if verified_session_id is not None:
    store.flash(verified_session_id, "Application saved.")
    print(store.pop_flash(verified_session_id))
    print(store.pop_flash(verified_session_id))
```

The second `pop_flash()` prints an empty string because a flash message is meant to be shown once.

## ⚠️ Common Mistakes

- Storing private data directly in cookies.
- Generating session IDs with predictable values like `1`, `2`, `3`.
- Comparing signatures with normal string equality instead of `hmac.compare_digest()`.
- Keeping sessions forever without expiration planning.
- Treating this teaching helper as production authentication.

## 💡 Reminder

Cookies travel through the browser; sensitive session state should stay on the server.

## 🧼 Clean-Code Lens

- Keep session helpers separate from route handlers.
- Generate identifiers with `secrets`, not `random`.
- Sign cookie values so tampering is detectable.
- Use `HttpOnly`, `SameSite`, and `Secure` attributes when setting real cookies over HTTPS.
- Keep flash messages short and generic.

## 🧪 Practice Tasks

1. Add a `delete()` method that removes a session from `SessionStore`.
2. Modify `flash()` so it rejects messages longer than 120 characters.
3. Tamper with one character in `cookie_value` and confirm verification fails.
4. Explain which cookie attributes matter in production and why local HTTP cannot fully model them.

## ✅ Knowledge Check

1. What should a session cookie contain in this lesson?
2. Why is `secrets` a better fit than `random` for session IDs?
3. What problem does an HMAC signature solve?
4. Why does a flash message disappear after it is read?
5. Why is this not a complete production authentication system?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  USE: signed random session identifier, not private user data
END

QUESTION 2
BEGIN
  CONSIDER: cryptographic randomness, unpredictability
END

QUESTION 3
BEGIN
  WATCH: tamper detection, server secret, compare_digest
END

QUESTION 4
BEGIN
  LOOK_AT: one-time confirmation, redirect workflow
END

QUESTION 5
BEGIN
  CONSIDER: expiration, rotation, HTTPS, CSRF, framework hardening
END
```

## 🔗 Resources

- [Python 3.14 `http.cookies` documentation](https://docs.python.org/3.14/library/http.cookies.html)
- [Python 3.14 `secrets` documentation](https://docs.python.org/3.14/library/secrets.html)
- [Python 3.14 `hmac` documentation](https://docs.python.org/3.14/library/hmac.html)
- [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

## 🧭 Takeaways

- Cookies are client-side reminders, not safe private storage.
- Session identifiers must be unpredictable.
- HMAC signatures help detect cookie tampering.
- Flash messages are a useful way to show one-time feedback after redirects.
