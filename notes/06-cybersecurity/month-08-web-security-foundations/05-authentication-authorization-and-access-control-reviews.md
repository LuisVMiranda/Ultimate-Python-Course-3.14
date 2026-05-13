# 05 - Authentication, Authorization, and Access-Control Reviews

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the difference between authentication and authorization.
- Review object-ownership checks in a small Python example.
- Identify insecure direct object reference patterns.
- Explain least privilege for beginner web applications.
- Write neutral findings for access-control review.

## 🧠 Layman Explanation

Authentication asks, "Who are you?" Authorization asks, "Are you allowed to do this specific thing?" A building badge may prove an employee works for the company, but it does not mean the employee can enter every room.

Web apps need both checks. Logging in is not enough. The server must still check whether the current user owns the record, has the right role, and is allowed to perform the requested action.

> Mental model: login opens the front door; authorization checks every protected room.

## 🌍 Why This Matters

Access-control bugs are common because they often look like normal app logic. A route loads `/notes/123`, the current user is logged in, and the page renders. The missing question is whether note `123` belongs to that user or to someone else.

Professional Python developers build authorization into query design, service functions, tests, and code reviews. They do not rely on hidden form fields, browser-side checks, or route names as permission controls.

## 📚 Concept Walkthrough

| Concept | Plain Meaning | Review Signal |
|---|---|---|
| Authentication | Proving identity | Login, session, MFA, token verification |
| Authorization | Checking permission | Role, owner, policy, action check |
| Object ownership | Record belongs to a user or team | Query includes current user or policy scope |
| Least privilege | Only enough access for the job | Default role cannot administer everything |
| IDOR | Access by changing an object ID | Route loads by ID without ownership check |
| Server-side control | App enforces permission | Browser controls are convenience only |

Access control should be easy to test. A reviewer should be able to ask, "What happens when another valid user requests this record?"

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    user_id: int
    role: str
    active: bool = True


@dataclass(frozen=True)
class Note:
    note_id: int
    owner_id: int
    title: str
    archived: bool = False


def can_view_note(user: User, note: Note) -> bool:
    if not user.active:
        return False
    if user.role == "admin":
        return True
    return user.user_id == note.owner_id and not note.archived


def authorize_note_view(user: User, note: Note) -> str:
    if can_view_note(user, note):
        return "allow"
    return "deny: user is not allowed to view this note"


if __name__ == "__main__":
    owner = User(user_id=10, role="member")
    stranger = User(user_id=20, role="member")
    note = Note(note_id=7, owner_id=10, title="deployment checklist")
    print(authorize_note_view(owner, note))
    print(authorize_note_view(stranger, note))
```

The example is small, but the habit is professional: centralize the permission check, test both allowed and denied paths, and make denial normal rather than exceptional.

## ⚠️ Common Mistakes

- Checking only whether the user is logged in.
- Trusting hidden fields, disabled buttons, or client-side route guards.
- Loading a record by ID before applying owner or tenant scope.
- Giving admin roles to scripts or support tools by default.
- Returning different public error details that reveal whether a private record exists.
- Forgetting tests for "valid user, wrong resource."

## 💡 Reminder

Every protected action needs a server-side permission decision for the current user, resource, and action.

## 🧼 Clean-Code Lens

- Put authorization logic in named functions or policy objects.
- Keep role names and permission decisions explicit.
- Test owner, non-owner, inactive user, and admin cases.
- Return generic public denials while logging safe internal evidence.
- Prefer least privilege for default accounts and service tokens.

## 🧪 Practice Tasks

1. Add an `editor` role that can view non-archived notes for a team.
2. Add a test case for an inactive admin account.
3. Explain why hiding a button is not authorization.
4. Write a review note for `/invoice/42` loading without owner scope.
5. Add an audit message that avoids exposing the note title.

## ✅ Knowledge Check

1. What is the difference between authentication and authorization?
2. Why is "logged in" not enough for viewing a private record?
3. What is an insecure direct object reference in plain language?
4. Why should server-side code enforce access control?
5. Which denied-path tests should a beginner include?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: identity proof versus permission decision
END

CHECK 2
BEGIN
  CONSIDER: resource owner, role, action, current user
END

CHECK 3
BEGIN
  CONSIDER: changing object ID, another user's record, missing ownership check
END

CHECK 4
BEGIN
  CONSIDER: browser can be changed, server owns final decision
END

CHECK 5
BEGIN
  CONSIDER: owner, stranger, inactive account, admin, archived resource
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
- [OWASP Insecure Direct Object Reference Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html)

## 🧭 Takeaways

- Authentication identifies a user; authorization decides what that user may do.
- Access control must happen on the server.
- Test the valid-user-wrong-resource case early.
