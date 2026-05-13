# 04 - CSRF, Session Cookies, and State-Changing Requests

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain CSRF in everyday language.
- Identify state-changing requests that need intent checks.
- Generate and verify a simple anti-CSRF token.
- Describe secure cookie attributes at a beginner level.
- Review session-handling patterns without touching live accounts.

## 🧠 Layman Explanation

Cross-site request forgery, or CSRF, tricks a browser into sending a request the user did not mean to send. The browser may include the user's cookies automatically, so the server might think the action is legitimate unless the app checks for a fresh proof of intent.

It is like someone slipping a signed form into a stack of paperwork. The signature is real, but the person did not knowingly approve that specific form.

> Mental model: a session cookie says who the browser is; a CSRF token helps prove the user meant this action.

## 🌍 Why This Matters

Profile updates, password changes, email changes, billing changes, deletes, admin actions, and webhook configuration changes are all state-changing operations. If a server relies only on cookies, another site may be able to cause the browser to send an unwanted request.

Professional teams combine anti-CSRF tokens, SameSite cookies, secure cookie attributes, authentication checks, authorization checks, and careful method design.

## 📚 Concept Walkthrough

| Item | Plain Meaning | Defensive Review Question |
|---|---|---|
| Session cookie | Browser-held identifier for server-side login state | Is it `HttpOnly`, `Secure`, and scoped carefully? |
| CSRF token | Unpredictable value tied to a form or session | Is it checked on state-changing requests? |
| SameSite | Cookie rule for cross-site sending | Is the mode intentional for the workflow? |
| State-changing route | Request that changes data or permissions | Does it require POST-like methods and intent proof? |
| Safe method | Request expected not to change server state | Does `GET` avoid destructive actions? |
| Token comparison | Checking submitted token against expected token | Is constant-time comparison used for secrets? |

CSRF defenses do not replace authentication or authorization. They answer a different question: "Did this browser intentionally submit this action through our app?"

## 💻 Code Example

```python
from __future__ import annotations

import hmac
import secrets
from http.cookies import SimpleCookie


def new_csrf_token() -> str:
    return secrets.token_urlsafe(32)


def verify_csrf_token(expected: str, submitted: str) -> bool:
    if not expected or not submitted:
        return False
    return hmac.compare_digest(expected, submitted)


def build_session_cookie(session_id: str) -> str:
    if len(session_id) < 24:
        raise ValueError("session identifiers must be unpredictable and long")
    cookie = SimpleCookie()
    cookie["session_id"] = session_id
    cookie["session_id"]["httponly"] = True
    cookie["session_id"]["secure"] = True
    cookie["session_id"]["samesite"] = "Lax"
    cookie["session_id"]["path"] = "/"
    return cookie.output(header="").strip()


if __name__ == "__main__":
    stored_token = new_csrf_token()
    submitted_token = stored_token
    print("csrf ok:", verify_csrf_token(stored_token, submitted_token))
    print(build_session_cookie(secrets.token_urlsafe(32)))
```

This example is not a full session system. It isolates two reviewable habits: generate unpredictable tokens with `secrets`, and compare submitted token values with `hmac.compare_digest()`.

## ⚠️ Common Mistakes

- Allowing `GET` requests to delete, update, or approve records.
- Assuming `SameSite` means CSRF no longer matters anywhere.
- Storing CSRF tokens in predictable values such as usernames or timestamps.
- Comparing secret tokens after trimming, lowercasing, or logging them.
- Forgetting that APIs used by browsers may still need CSRF thinking.
- Treating `HttpOnly` as XSS prevention instead of cookie theft mitigation.

## 💡 Reminder

Cookies can identify a browser; state-changing actions still need proof of user intent and server-side permission.

## 🧼 Clean-Code Lens

- Keep token generation and token verification in small functions.
- Never log raw session IDs or CSRF tokens.
- Make destructive routes require explicit methods and authorization checks.
- Document cookie attribute choices.
- Test missing, mismatched, and valid token cases.

## 🧪 Practice Tasks

1. Add a test for an empty submitted CSRF token.
2. Write a route review note for a `GET /account/delete` endpoint.
3. Explain why token values should not be based on timestamps.
4. Add an `expires` or `max-age` policy note to the cookie review.
5. List three actions in a web app that should require CSRF review.

## ✅ Knowledge Check

1. What does CSRF try to trick the browser into doing?
2. Why is a session cookie not enough proof of intent?
3. Why should destructive actions avoid `GET`?
4. What does `HttpOnly` help protect?
5. Why should secret token comparison avoid ordinary string habits?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: unwanted state-changing request, browser sends cookies
END

CHECK 2
BEGIN
  CONSIDER: identity versus intent, form token, server verification
END

CHECK 3
BEGIN
  CONSIDER: links, crawlers, previews, safe method expectations
END

CHECK 4
BEGIN
  CONSIDER: script access to cookie, theft mitigation, not full XSS fix
END

CHECK 5
BEGIN
  CONSIDER: timing behavior, exact secret value, compare_digest
END
```

## 🔗 Resources

- [Python 3.14 `secrets`](https://docs.python.org/3.14/library/secrets.html)
- [Python 3.14 `hmac`](https://docs.python.org/3.14/library/hmac.html)
- [Python 3.14 `http.cookies`](https://docs.python.org/3.14/library/http.cookies.html)
- [OWASP Cross-Site Request Forgery Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
- [OWASP Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

## 🧭 Takeaways

- CSRF is about unintended browser-submitted actions.
- Session cookies, CSRF tokens, and authorization checks solve different problems.
- Cookie attributes are important, but they do not replace server-side checks.
