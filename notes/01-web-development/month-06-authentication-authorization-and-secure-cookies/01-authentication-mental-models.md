# Authentication Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain authentication, authorization, credentials, sessions, and identity in plain English.
- Describe the difference between proving who a user is and deciding what the user may access.
- Identify sensitive data that should not be stored in browser cookies.
- Sketch a small login workflow with safe boundaries.
- Recognize why authentication examples need extra caution before production use.

## 🧠 Layman Explanation

Authentication is the front desk checking your badge. Authorization is the building map deciding which rooms your badge opens. A session is the temporary visitor pass that lets the front desk remember you after the first check.

> Key mental model: authentication answers "Who are you?", authorization answers "What are you allowed to do?", and a session helps the app remember the answer for later requests.

Web apps need this split because HTTP does not remember people on its own. Every request is a fresh envelope. If the browser wants the app to remember a logged-in user, it must send a careful reminder, usually a cookie containing a random session identifier.

## 🌍 Why This Matters

Most backend jobs include private data somewhere: account pages, admin screens, invoices, messages, internal tools, or personal dashboards. A developer who confuses authentication with authorization can accidentally let one user view another user's data.

This month stays standard-library-first so you understand the mechanics. Production applications usually use a mature framework or authentication service because real authentication involves account recovery, rate limiting, audit logs, secure deployment, password reset, session rotation, multi-factor authentication, and abuse monitoring.

## 📚 Concept Walkthrough

| Concept | Plain Meaning | Professional Habit |
|---|---|---|
| Identity | The user record the app recognizes | Use a stable internal user ID. |
| Credential | Evidence the user provides, such as a password | Never log or store raw passwords. |
| Authentication | Verifying the credential | Compare against a salted password hash. |
| Authorization | Deciding what the verified user can access | Check role and ownership on every protected action. |
| Session | Server-side memory for a logged-in browser | Store sensitive state on the server. |
| Cookie | Browser-carried value sent with requests | Keep it minimal and tamper-evident. |

| Request | Authentication Question | Authorization Question |
|---|---|---|
| `POST /login` | Does this password match this account? | Usually none yet. |
| `GET /dashboard` | Which session is this? | Can this user view a dashboard? |
| `GET /notes/42` | Which user is logged in? | Does note `42` belong to this user? |
| `POST /admin/users` | Which user is logged in? | Is this user an admin? |

## 💻 Code Example

This example models the decision flow without running an HTTP server yet. It keeps route checks explicit so the security boundary is easy to see.

```python
from dataclasses import dataclass
from enum import StrEnum


class Role(StrEnum):
    MEMBER = "member"
    ADMIN = "admin"


@dataclass(frozen=True)
class User:
    user_id: int
    email: str
    role: Role


@dataclass(frozen=True)
class RequestContext:
    path: str
    user: User | None


def require_login(context: RequestContext) -> str:
    if context.user is None:
        return "401 Unauthorized: please log in"
    return f"200 OK: welcome {context.user.email}"


def require_admin(context: RequestContext) -> str:
    if context.user is None:
        return "401 Unauthorized: please log in"
    if context.user.role != Role.ADMIN:
        return "403 Forbidden: admin access required"
    return "200 OK: admin panel"


anonymous = RequestContext(path="/dashboard", user=None)
member = RequestContext(path="/dashboard", user=User(1, "ada@example.com", Role.MEMBER))
admin = RequestContext(path="/admin", user=User(2, "grace@example.com", Role.ADMIN))

print(require_login(anonymous))
print(require_login(member))
print(require_admin(member))
print(require_admin(admin))
```

Notice the difference between `401 Unauthorized` and `403 Forbidden`. In everyday language, those names sound odd. In HTTP practice, `401` means the request needs valid authentication, while `403` means the app understands the user but refuses the action.

## ⚠️ Common Mistakes

- Treating "logged in" as permission to access every record.
- Storing email, role, or private data directly in a cookie without server verification.
- Returning different detailed login errors such as "email exists" and "password wrong" in ways that help account guessing.
- Forgetting to protect state-changing routes, not just pages.
- Calling a learning implementation production-ready.

## 💡 Reminder

Login proves identity once; authorization must still be checked at each protected action.

## 🧼 Clean-Code Lens

- Keep identity lookup separate from route rendering.
- Use `User | None` or a similar explicit shape for anonymous requests.
- Make guard functions small enough to test.
- Return generic authentication errors to users, but record safe internal events for maintainers later.
- Avoid hidden global "current user" state in beginner examples.

## 🧪 Practice Tasks

1. Add a `require_member()` function that allows both members and admins.
2. Add a route table that marks `/dashboard` as member-only and `/admin` as admin-only.
3. Write three examples: anonymous dashboard request, member dashboard request, and member admin request.
4. Explain why checking only the route path is not enough for record ownership.

## ✅ Knowledge Check

1. What question does authentication answer?
2. What question does authorization answer?
3. Why should a cookie not contain sensitive profile data?
4. Why can `401` and `403` both appear in a private dashboard?
5. What production concerns are intentionally outside this first mental-model lesson?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: guard functions, Role enum, route metadata, ownership later
  WATCH: admin-only route, anonymous user, member user
END

KNOWLEDGE CHECK
BEGIN
  USE: identity, permission, minimal cookie, unauthenticated, forbidden
  WATCH: production gaps, account recovery, rate limits, HTTPS
END
```

## 🔗 Resources

- [Official Python `enum` documentation](https://docs.python.org/3.14/library/enum.html)
- [Official Python `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python `http.HTTPStatus` documentation](https://docs.python.org/3.14/library/http.html#http.HTTPStatus)
- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [MDN HTTP authentication status codes](https://developer.mozilla.org/en-US/docs/Web/HTTP/Status)

## 🧭 Takeaways

- Authentication and authorization are related but different security decisions.
- Sessions let a web app remember a verified browser across requests.
- Cookies should carry minimal, carefully protected values.
- Every private route needs an explicit guard.
