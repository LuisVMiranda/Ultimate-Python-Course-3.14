# Signed Session Cookies And Lifecycle

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Create a random session identifier with `secrets`.
- Sign and verify a cookie value with `hmac`.
- Set security-focused cookie attributes with `http.cookies`.
- Explain login, session refresh, and logout as a lifecycle.
- Test tampered and expired session behavior.

## 🧠 Layman Explanation

A session cookie is a claim ticket. The browser keeps the ticket, and the server keeps the coat. If someone changes the ticket number, the server should notice before handing over anything private.

> Key mental model: the cookie should identify a server-side session; it should not become the session database.

Signing a cookie does not hide its value. It makes tampering detectable. If you need secrecy, keep the sensitive data on the server side.

## 🌍 Why This Matters

Login is not a single moment. It is a lifecycle: create a session after successful login, send a cookie, verify the cookie on later requests, expire old sessions, rotate risky sessions, and delete the session on logout. Many security bugs come from forgetting one step.

Python's `http.cookies` module can build cookie headers and supports important attributes such as `HttpOnly`, `SameSite`, `Secure`, and in Python 3.14, `Partitioned`. This lesson uses attributes learners can understand locally while explaining where HTTPS changes behavior.

## 📚 Concept Walkthrough

| Step | Server Action | Risk To Control |
|---|---|---|
| Login success | Create random session ID | Predictable session IDs |
| Cookie creation | Sign the ID and set attributes | Tampering and script access |
| Later request | Verify signature and session store | Forged or stale cookies |
| Expiration | Reject old sessions | Long-lived stolen tickets |
| Logout | Delete session and clear cookie | Reuse after sign-out |

| Cookie Attribute | Purpose |
|---|---|
| `HttpOnly` | Reduces JavaScript access to the cookie. |
| `SameSite=Lax` | Reduces many cross-site request risks while preserving normal navigation. |
| `Secure` | Sends cookie only over HTTPS in real browsers. |
| `Path=/` | Makes the cookie available to the intended app paths. |
| `Max-Age` | Gives the browser an expiration hint. |

## 💻 Code Example

This learning helper signs session IDs, verifies them, and creates cookie headers. It keeps a simple in-memory store so the browser cookie contains only a session ID plus signature.

```python
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from http import cookies
import hmac
import secrets


SESSION_COOKIE_NAME = "session"
SESSION_SECONDS = 1_800


@dataclass(frozen=True)
class Session:
    session_id: str
    user_id: int
    expires_at: datetime


@dataclass
class SessionStore:
    sessions: dict[str, Session] = field(default_factory=dict)

    def create(self, user_id: int) -> Session:
        session = Session(
            session_id=secrets.token_urlsafe(32),
            user_id=user_id,
            expires_at=datetime.now(UTC) + timedelta(seconds=SESSION_SECONDS),
        )
        self.sessions[session.session_id] = session
        return session

    def get_active(self, session_id: str) -> Session | None:
        session = self.sessions.get(session_id)
        if session is None:
            return None
        if session.expires_at <= datetime.now(UTC):
            self.sessions.pop(session_id, None)
            return None
        return session

    def delete(self, session_id: str) -> None:
        self.sessions.pop(session_id, None)


def sign_session_id(session_id: str, secret: bytes) -> str:
    signature = hmac.new(secret, session_id.encode("utf-8"), sha256).hexdigest()
    return f"{session_id}.{signature}"


def verify_session_cookie(cookie_value: str, secret: bytes) -> str | None:
    try:
        session_id, signature = cookie_value.rsplit(".", 1)
    except ValueError:
        return None

    expected = hmac.new(secret, session_id.encode("utf-8"), sha256).hexdigest()
    if not hmac.compare_digest(signature, expected):
        return None
    return session_id


def build_session_cookie(session: Session, secret: bytes, *, secure: bool) -> str:
    jar = cookies.SimpleCookie()
    jar[SESSION_COOKIE_NAME] = sign_session_id(session.session_id, secret)
    jar[SESSION_COOKIE_NAME]["httponly"] = True
    jar[SESSION_COOKIE_NAME]["samesite"] = "Lax"
    jar[SESSION_COOKIE_NAME]["path"] = "/"
    jar[SESSION_COOKIE_NAME]["max-age"] = str(SESSION_SECONDS)
    if secure:
        jar[SESSION_COOKIE_NAME]["secure"] = True
    return jar.output(header="").strip()


store = SessionStore()
secret = b"replace-with-a-secret-from-configuration"
session = store.create(user_id=42)
header_value = build_session_cookie(session, secret, secure=False)
print(header_value)
```

Local HTTP examples often set `secure=False` so learners can see cookies during development. A deployed HTTPS app should set `Secure`.

## 🧪 Verifying A Request Cookie

```python
def load_session_from_cookie(
    raw_cookie_header: str,
    store: SessionStore,
    secret: bytes,
) -> Session | None:
    jar = cookies.SimpleCookie()
    try:
        jar.load(raw_cookie_header)
    except cookies.CookieError:
        return None

    morsel = jar.get(SESSION_COOKIE_NAME)
    if morsel is None:
        return None

    session_id = verify_session_cookie(morsel.value, secret)
    if session_id is None:
        return None
    return store.get_active(session_id)
```

Invalid cookie input is treated like no session. That keeps ordinary request handling calm while still preventing access.

## ⚠️ Common Mistakes

- Believing a signed cookie is encrypted.
- Storing roles, emails, or private notes directly in the cookie.
- Forgetting to delete the server-side session during logout.
- Setting `SameSite=None` without `Secure`.
- Using a hard-coded secret in a real deployment.
- Letting sessions live forever.

## 💡 Reminder

A signed cookie proves "the server created this value"; it does not prove "this value is secret."

## 🧼 Clean-Code Lens

- Keep signing helpers pure and easy to test.
- Keep session storage behind a small interface so it can move from memory to a database later.
- Treat cookie parsing as untrusted input.
- Use `hmac.compare_digest()` for signatures.
- Make expiration checks part of session loading, not an optional route detail.

## 🧪 Practice Tasks

1. Add `build_expired_session_cookie()` for logout responses.
2. Tamper with the final character of a signed cookie and confirm verification returns `None`.
3. Create a session with an old `expires_at` and confirm `get_active()` deletes it.
4. Explain which cookie attributes are visible in local development and which require HTTPS to matter.

## ✅ Knowledge Check

1. What data should the session cookie contain in this lesson?
2. What does cookie signing detect?
3. Why does logout need to remove the server-side session?
4. Why should cookie parsing handle `CookieError`?
5. Why does `Secure` belong on production HTTPS cookies?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: Max-Age zero, tampered signature, expired datetime, HTTPS behavior
  WATCH: signed is not encrypted, stale session store
END

KNOWLEDGE CHECK
BEGIN
  USE: signed session ID, tamper detection, delete server state, untrusted cookie
  ADD: Secure over HTTPS, HttpOnly, SameSite
END
```

## 🔗 Resources

- [Official Python `http.cookies` documentation](https://docs.python.org/3.14/library/http.cookies.html)
- [Official Python `hmac` documentation](https://docs.python.org/3.14/library/hmac.html)
- [Official Python `secrets` documentation](https://docs.python.org/3.14/library/secrets.html)
- [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
- [MDN Set-Cookie reference](https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Set-Cookie)

## 🧭 Takeaways

- Session cookies should be minimal references to server-side state.
- HMAC signatures make tampering visible.
- Cookie attributes are part of the security design.
- Session expiration and logout are required lifecycle steps.
