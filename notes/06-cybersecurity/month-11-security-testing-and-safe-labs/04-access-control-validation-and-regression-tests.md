# 04 - Access Control, Validation, and Regression Tests

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain deny-by-default access control in everyday language.
- Write tests for owner, role, and status checks.
- Add regression tests for previously fixed security bugs.
- Keep authorization logic separate from display or storage code.

## 🧠 Layman Explanation

Access control is a locked filing cabinet rule. A person should see only the folders they are allowed to see. If the rule is unclear, the safe answer is "no" until permission is proven.

A regression test is a memory aid for code. Once a team fixes an access-control bug, the test keeps that bug from quietly returning later.

> Mental model: deny first, then allow only when the rule is explicit.

## 🌍 Why This Matters

Many real security incidents happen because an app checks that a user is logged in but forgets to check whether that user owns the record or has the right role. Defensive Python tests can catch these mistakes early, especially in web apps, internal tools, data dashboards, and automation scripts.

This lesson uses a small local policy function rather than a full web framework. The logic is the lesson.

## 📚 Concept Walkthrough

| Check | Question | Safe Default |
|---|---|---|
| Authentication | Do we know who the user is? | No user means no access |
| Ownership | Does the record belong to this user? | Other owner means no access |
| Role | Does a trusted role grant review access? | Unknown role means no access |
| Status | Is the record allowed to be viewed? | Restricted status means no access |
| Regression | Did an old bug stay fixed? | Keep a test for the bug |

## 💻 Code Example

```python
from __future__ import annotations

import unittest
from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    username: str
    roles: tuple[str, ...]


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    owner: str
    status: str


def can_view_ticket(user: User | None, ticket: Ticket) -> bool:
    if user is None:
        return False
    if ticket.status == "restricted" and "security-reviewer" not in user.roles:
        return False
    if ticket.owner == user.username:
        return True
    if "security-reviewer" in user.roles:
        return True
    return False


class AccessControlTests(unittest.TestCase):
    def test_owner_can_view_open_ticket(self) -> None:
        user = User("maya", ("employee",))
        ticket = Ticket("TCK-1001", "maya", "open")
        self.assertTrue(can_view_ticket(user, ticket))

    def test_other_employee_cannot_view_ticket(self) -> None:
        user = User("noah", ("employee",))
        ticket = Ticket("TCK-1001", "maya", "open")
        self.assertFalse(can_view_ticket(user, ticket))

    def test_restricted_ticket_requires_security_reviewer(self) -> None:
        user = User("maya", ("employee",))
        ticket = Ticket("TCK-1002", "maya", "restricted")
        self.assertFalse(can_view_ticket(user, ticket))

    def test_security_reviewer_can_view_restricted_ticket(self) -> None:
        user = User("ira", ("employee", "security-reviewer"))
        ticket = Ticket("TCK-1002", "maya", "restricted")
        self.assertTrue(can_view_ticket(user, ticket))


if __name__ == "__main__":
    unittest.main()
```

The test suite protects the intended policy. If a future change accidentally lets every employee see every ticket, the second test should fail.

## ⚠️ Common Mistakes

- Checking only whether a user exists.
- Hiding a button in the interface but forgetting to protect the underlying action.
- Treating administrator-like roles as informal strings scattered across the code.
- Allowing unknown statuses because they were not expected.
- Deleting regression tests after the bug seems fixed.

## 💡 Reminder

Access control tests should include the person who should be allowed and the person who should be denied.

## 🧼 Clean-Code Lens

- Keep authorization decisions in named functions.
- Use simple data objects for policy inputs.
- Test both owner and non-owner cases.
- Treat unknown roles and statuses carefully.
- Keep regression tests near the behavior they protect.

## 🧪 Practice Tasks

1. Add a `closed` status and decide who may view closed tickets.
2. Add a test for `user is None`.
3. Add a `can_edit_ticket` function with stricter rules than viewing.
4. Write a regression test for a bug where any employee could view restricted tickets.
5. Refactor role names into constants and update the tests.

## ✅ Knowledge Check

1. What does deny-by-default mean?
2. Why is "user is logged in" not enough for authorization?
3. Which test protects against another employee viewing a ticket?
4. Why are regression tests important after a security bug fix?
5. Why should authorization logic not be hidden inside display code?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: reject unless explicit permission is proven
END

QUESTION 2
BEGIN
  CONSIDER: ownership, role, record status, action
END

QUESTION 3
BEGIN
  CONSIDER: other employee, assertFalse, same ticket different owner
END

QUESTION 4
BEGIN
  CONSIDER: bug memory, future changes, release confidence
END

QUESTION 5
BEGIN
  CONSIDER: server-side decision, testability, reused policy
END
```

## 🔗 Resources

- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
- [OWASP Application Security Verification Standard](https://owasp.org/www-project-application-security-verification-standard/)

## 🧭 Takeaways

- Access control needs positive and negative tests.
- Deny-by-default behavior is easier to trust when it is explicit.
- Regression tests preserve security fixes.
- Local policy tests teach the same thinking used in larger applications.

