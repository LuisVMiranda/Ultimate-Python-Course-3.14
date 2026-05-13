# CSRF Protection And Secure Form Workflows

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain cross-site request forgery in beginner-friendly language.
- Generate and verify CSRF tokens for state-changing forms.
- Connect CSRF protection to cookies and browser behavior.
- Keep token checks separate from business logic.
- Test missing, invalid, and valid token paths.

## 🧠 Layman Explanation

CSRF is like someone tricking your browser into mailing a signed form while you are still logged in. The attacker may not know your session cookie, but the browser automatically includes it on matching requests.

> Key mental model: a session cookie says "this browser is logged in"; a CSRF token helps prove "this form came from this app on purpose."

The app gives the browser a hard-to-guess token inside the real form. When the form comes back, the app checks that token against the server-side session.

## 🌍 Why This Matters

Any route that changes state can be risky: create note, update email, delete account, transfer money, change password, or add an admin. If the app relies only on cookies, another site may be able to cause a logged-in browser to send an unwanted request.

`SameSite=Lax` cookies reduce many CSRF risks, but professional systems still need explicit CSRF planning for browser form workflows, especially when using unsafe methods such as `POST`, `PUT`, `PATCH`, or `DELETE`.

## 📚 Concept Walkthrough

| Piece | Meaning | Safe Habit |
|---|---|---|
| State-changing request | A request that creates, updates, or deletes data | Require CSRF protection. |
| CSRF token | Random per-session or per-form value | Generate with `secrets`. |
| Hidden form field | Token sent back with form data | Treat it as untrusted input until verified. |
| Session token copy | Server-side expected value | Keep it in the session store. |
| SameSite cookie | Browser-level cross-site behavior control | Use it, but do not treat it as the whole plan. |

| Route | Needs CSRF? | Why |
|---|---|---|
| `GET /dashboard` | Usually no | Reads data only. |
| `POST /notes` | Yes | Creates private data. |
| `POST /logout` | Yes | Changes session state. |
| `POST /profile/email` | Yes | Changes account data. |

## 💻 Code Example

This helper stores one CSRF token per session. Real frameworks may rotate tokens more aggressively, but the boundary is the same: generate, render, submit, verify.

```python
from dataclasses import dataclass, field
import hmac
import secrets


@dataclass
class SessionData:
    user_id: int
    values: dict[str, str] = field(default_factory=dict)


def ensure_csrf_token(session: SessionData) -> str:
    token = session.values.get("csrf_token")
    if token is None:
        token = secrets.token_urlsafe(32)
        session.values["csrf_token"] = token
    return token


def verify_csrf_token(session: SessionData, submitted_token: str | None) -> bool:
    expected = session.values.get("csrf_token")
    if expected is None or submitted_token is None:
        return False
    return hmac.compare_digest(submitted_token, expected)


def render_note_form(session: SessionData) -> str:
    token = ensure_csrf_token(session)
    return f"""
    <form method="post" action="/notes">
      <input type="hidden" name="csrf_token" value="{token}">
      <label>Title <input name="title" maxlength="80"></label>
      <button type="submit">Save</button>
    </form>
    """


session = SessionData(user_id=10)
form_html = render_note_form(session)
print("csrf_token" in form_html)
print(verify_csrf_token(session, session.values["csrf_token"]))
print(verify_csrf_token(session, "attacker-token"))
```

The token in this example is safe to put in the form because its job is not to be a password. Its job is to be unpredictable and tied to the session.

## 🔒 Request Handling Shape

```python
from http import HTTPStatus
from urllib.parse import parse_qs


def handle_create_note(session: SessionData | None, body: str) -> tuple[HTTPStatus, str]:
    if session is None:
        return HTTPStatus.UNAUTHORIZED, "Please log in."

    form = parse_qs(body, keep_blank_values=True)
    submitted_token = form.get("csrf_token", [None])[0]
    if not verify_csrf_token(session, submitted_token):
        return HTTPStatus.FORBIDDEN, "Form expired. Please try again."

    title = form.get("title", [""])[0].strip()
    if not title:
        return HTTPStatus.UNPROCESSABLE_CONTENT, "Title is required."

    return HTTPStatus.CREATED, "Note created."
```

The CSRF check happens before the state change. The user-facing error stays generic and tells the learner to retry rather than exposing token details.

## ⚠️ Common Mistakes

- Protecting only delete routes and forgetting create/update routes.
- Storing CSRF tokens in a global variable shared by every user.
- Using predictable tokens such as email addresses or timestamps.
- Checking the token after changing data.
- Assuming `SameSite` cookies remove every CSRF concern.
- Logging submitted tokens.

## 💡 Reminder

For browser form workflows, a valid session proves who is logged in; a valid CSRF token helps prove the form submission was intentionally issued through your app.

## 🧼 Clean-Code Lens

- Keep CSRF helpers separate from note-creation logic.
- Generate tokens with `secrets`, not `random`.
- Compare submitted tokens with `hmac.compare_digest()`.
- Validate token presence before parsing business fields deeply.
- Test failure paths before trusting the form.

## 🧪 Practice Tasks

1. Add a `rotate_csrf_token()` helper for use after sensitive actions.
2. Add tests for missing token, wrong token, and correct token.
3. Update the form renderer so user-visible values are escaped before rendering.
4. List all routes in your private dashboard that should require CSRF protection.

## ✅ Knowledge Check

1. Why can CSRF happen even when an attacker cannot read the session cookie?
2. Which routes usually need CSRF protection?
3. Why should CSRF tokens be generated with `secrets`?
4. Why is token verification done before the state change?
5. How does `SameSite=Lax` help, and why is it not the whole design?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: token rotation, missing/wrong/correct tests, HTML escaping, route inventory
  WATCH: global token, predictable token, logs
END

KNOWLEDGE CHECK
BEGIN
  USE: automatic cookies, unsafe methods, randomness, precondition check
  ADD: SameSite helps browser behavior but explicit form tokens remain useful
END
```

## 🔗 Resources

- [Official Python `secrets` documentation](https://docs.python.org/3.14/library/secrets.html)
- [Official Python `hmac` documentation](https://docs.python.org/3.14/library/hmac.html)
- [Official Python `urllib.parse.parse_qs` documentation](https://docs.python.org/3.14/library/urllib.parse.html#urllib.parse.parse_qs)
- [OWASP CSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
- [MDN SameSite cookies](https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Set-Cookie/SameSite)

## 🧭 Takeaways

- CSRF abuses the browser's automatic cookie behavior.
- State-changing browser forms should include unpredictable CSRF tokens.
- Token verification should happen before data changes.
- Cookie attributes and CSRF tokens work together as layers.
