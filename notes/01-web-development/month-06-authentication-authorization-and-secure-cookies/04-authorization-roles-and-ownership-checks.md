# Authorization Roles And Ownership Checks

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain role-based and ownership-based authorization.
- Return `401`, `403`, and `404` intentionally for private resources.
- Write guard functions that are small enough to test.
- Prevent one user from reading or changing another user's records.
- Design authorization checks that do not depend on hidden global state.

## 🧠 Layman Explanation

Authentication gets you into the building. Authorization checks the locked doors inside. Ownership checks ask one more question: "Is this actually your locker?"

> Key mental model: a logged-in user is not automatically allowed to access every private record.

Roles are broad permissions such as `member`, `staff`, or `admin`. Ownership is about a specific record belonging to a specific user. Many apps need both.

## 🌍 Why This Matters

Broken access control is one of the most serious web security categories. A route can look private because it requires login, yet still leak data if it accepts any record ID without checking the owner.

Professional backend developers learn to place authorization near the data operation or service boundary, not only in the navigation menu. Hiding a button in HTML is not a security control; the server must reject forbidden requests.

## 📚 Concept Walkthrough

| Authorization Type | Example | Check |
|---|---|---|
| Role-based | Admin can view account list | `user.role == "admin"` |
| Ownership-based | Member can edit own note | `note.owner_id == user.user_id` |
| Capability-based | User can export reports | `permission in user.permissions` |
| Public access | Anyone can view health page | No user required |

| Status | Use When | Example |
|---|---|---|
| `401 Unauthorized` | No valid login/session | Anonymous request to dashboard |
| `403 Forbidden` | Logged in but not allowed | Member tries admin page |
| `404 Not Found` | Resource missing or intentionally hidden | Private note ID not visible to this user |

## 💻 Code Example

This example protects notes with ownership checks. It intentionally returns `404` for a note that exists but belongs to someone else, which avoids confirming private resource IDs to other users.

```python
from dataclasses import dataclass
from enum import StrEnum
from http import HTTPStatus


class Role(StrEnum):
    MEMBER = "member"
    ADMIN = "admin"


@dataclass(frozen=True)
class User:
    user_id: int
    email: str
    role: Role


@dataclass(frozen=True)
class Note:
    note_id: int
    owner_id: int
    title: str
    body: str


@dataclass(frozen=True)
class Response:
    status: HTTPStatus
    message: str


def require_user(user: User | None) -> Response | None:
    if user is None:
        return Response(HTTPStatus.UNAUTHORIZED, "Please log in.")
    return None


def view_note(user: User | None, note_id: int, notes: dict[int, Note]) -> Response:
    login_error = require_user(user)
    if login_error is not None:
        return login_error

    note = notes.get(note_id)
    if note is None:
        return Response(HTTPStatus.NOT_FOUND, "Note was not found.")

    assert user is not None
    if user.role != Role.ADMIN and note.owner_id != user.user_id:
        return Response(HTTPStatus.NOT_FOUND, "Note was not found.")

    return Response(HTTPStatus.OK, f"{note.title}: {note.body}")


notes = {
    1: Note(1, owner_id=10, title="Plan", body="Review dashboard routes."),
    2: Note(2, owner_id=20, title="Private", body="Do not leak this."),
}
ada = User(10, "ada@example.com", Role.MEMBER)
grace = User(99, "grace@example.com", Role.ADMIN)

print(view_note(None, 1, notes).status)
print(view_note(ada, 2, notes).status)
print(view_note(grace, 2, notes).status)
```

The `assert user is not None` is used after the guard has already returned for anonymous users. It makes the type narrowing clear in a compact example.

## 🧪 Guard Tests To Think About

| Scenario | Expected |
|---|---|
| Anonymous views note | `401` |
| Owner views own note | `200` |
| Member views another user's note | `404` or carefully chosen `403` |
| Admin views any note | `200` |
| Logged-in user views missing note | `404` |

The exact `403` versus `404` choice depends on the app. For private user-owned resources, hiding existence is often the safer default.

## ⚠️ Common Mistakes

- Checking login but not ownership.
- Trusting a hidden form field such as `owner_id`.
- Letting the client choose its role.
- Performing authorization only in the UI.
- Returning private record existence details in error messages.
- Duplicating complex authorization logic across many handlers.

## 💡 Reminder

Authorization belongs on the server side, close to the action that reads or changes private data.

## 🧼 Clean-Code Lens

- Make guard functions return clear outcomes.
- Keep roles as explicit values, not magic strings scattered across handlers.
- Pass the current user as an argument instead of reading hidden global state.
- Test both allowed and denied paths.
- Prefer repository or service functions that require `user_id` when querying user-owned records.

## 🧪 Practice Tasks

1. Add an `edit_note()` function that checks ownership before changing a note title.
2. Add a `require_admin()` guard and test member rejection.
3. Rewrite `view_note()` so the repository function receives both `note_id` and `user_id`.
4. Decide whether your app should return `403` or `404` for forbidden notes, then explain the tradeoff.

## ✅ Knowledge Check

1. Why is login alone not enough to protect a private note?
2. What is the difference between a role check and an ownership check?
3. Why might an app return `404` for a note that exists?
4. Why should the server ignore client-submitted `owner_id` values?
5. What tests prove that authorization is working?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: owner_id comparison, admin guard, repository filter, error policy
  WATCH: hidden fields, duplicated authorization, private ID leaks
END

KNOWLEDGE CHECK
BEGIN
  USE: access control, role, ownership, resource hiding, server-side trust
  TEST: anonymous, owner, non-owner, admin, missing record
END
```

## 🔗 Resources

- [Official Python `enum` documentation](https://docs.python.org/3.14/library/enum.html)
- [Official Python `http.HTTPStatus` documentation](https://docs.python.org/3.14/library/http.html#http.HTTPStatus)
- [Official Python `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
- [OWASP Top 10: Broken Access Control](https://owasp.org/Top10/A01_2021-Broken_Access_Control/)

## 🧭 Takeaways

- Authentication identifies a user; authorization limits actions.
- User-owned records need ownership checks.
- The server must enforce authorization even when the UI hides controls.
- Tests should cover denied paths as carefully as successful paths.
