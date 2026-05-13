# Validation, Security, and Regression Tests

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Write tests for unsafe or malformed input.
- Protect authorization and privacy behavior with tests.
- Add regression tests for fixed bugs.
- Check that validation fails safely.
- Avoid examples that normalize insecure shortcuts.

## 🧠 Layman Explanation

Validation and security tests are like checking every door and window before opening a shop. You do not only test that friendly customers can enter. You also test that locked rooms stay locked, broken forms are rejected, and private papers are not left on the counter.

> Key mental model: a security test proves what must never happen.

In web apps, "must never happen" often means no private data in public responses, no unauthorized changes, no unbounded input, and no internal details in error messages.

## 🌍 Why This Matters

Many real web bugs are boundary bugs. A valid user changes someone else's record. A search endpoint returns private rows. A validation error exposes a filesystem path. A long input creates a slow or oversized response.

Tests cannot replace security review, but they can lock in important protections and catch regressions during everyday development.

## 📚 Concept Walkthrough

| Risk | Test To Write | Expected Safe Result |
|---|---|---|
| Missing field | Submit blank or missing input. | `422` with field error. |
| Oversized input | Submit a very long title. | Rejected or clamped. |
| Unauthorized update | User edits someone else's issue. | `403` or `404`. |
| Private data leak | Public list contains private record. | Private record absent. |
| Internal error leak | Force a repository failure. | Generic error code only. |

Security-focused tests should be readable. Future maintainers need to understand the promise being protected.

## 💻 Code Example

This example tests validation, ownership, and private-data protection.

```python
from dataclasses import dataclass
from http import HTTPStatus
import unittest


@dataclass(frozen=True)
class Issue:
    id: int
    owner_id: int
    title: str
    is_private: bool


def public_issue_titles(issues: list[Issue]) -> list[str]:
    return [issue.title for issue in issues if not issue.is_private]


def update_issue_title(issue: Issue, current_user_id: int, new_title: str) -> tuple[HTTPStatus, dict[str, object]]:
    title = new_title.strip()
    if issue.owner_id != current_user_id:
        return HTTPStatus.FORBIDDEN, {"error": {"code": "forbidden"}}
    if not title:
        return HTTPStatus.UNPROCESSABLE_CONTENT, {"error": {"code": "validation_error"}}
    if len(title) > 80:
        return HTTPStatus.UNPROCESSABLE_CONTENT, {"error": {"code": "title_too_long"}}
    return HTTPStatus.OK, {"data": {"id": issue.id, "title": title}}


class SecurityRegressionTests(unittest.TestCase):
    def test_public_list_excludes_private_issues(self) -> None:
        issues = [
            Issue(1, 10, "Public release checklist", False),
            Issue(2, 10, "Private payroll bug", True),
        ]

        titles = public_issue_titles(issues)

        self.assertEqual(titles, ["Public release checklist"])
        self.assertNotIn("Private payroll bug", titles)

    def test_user_cannot_update_another_users_issue(self) -> None:
        issue = Issue(3, owner_id=10, title="Original", is_private=True)

        status, payload = update_issue_title(issue, current_user_id=99, new_title="Changed")

        self.assertEqual(status, HTTPStatus.FORBIDDEN)
        self.assertEqual(payload["error"]["code"], "forbidden")

    def test_oversized_title_is_rejected(self) -> None:
        issue = Issue(4, owner_id=10, title="Original", is_private=False)

        status, payload = update_issue_title(issue, current_user_id=10, new_title="x" * 200)

        self.assertEqual(status, HTTPStatus.UNPROCESSABLE_CONTENT)
        self.assertEqual(payload["error"]["code"], "title_too_long")


if __name__ == "__main__":
    unittest.main()
```

Each test names a protection. That makes the suite useful during future refactors.

## ⚠️ Common Mistakes

- Testing only valid input because invalid input feels negative.
- Returning `200 OK` with an error-looking payload.
- Using `403` and `404` inconsistently without a policy.
- Logging secrets or private payloads inside failing tests.
- Treating one fixed bug as fixed forever without a regression test.

## 💡 Reminder

When a bug could expose private data or allow unauthorized action, add a regression test before or during the fix.

## 🧼 Clean-Code Lens

- Keep validation rules in named functions.
- Test authorization separately from validation when possible.
- Use realistic private records in test data.
- Make unsafe behavior impossible to miss in test names.
- Avoid printing request bodies, cookies, tokens, or passwords during tests.

## 🧪 Practice Tasks

1. Add a test that a blank title returns `validation_error`.
2. Add a test that a private issue is absent from search results.
3. Add a test that a deleted issue cannot be updated.
4. Add a test that a repository exception returns a generic `server_error`.
5. Write one regression test name for a bug where another user's data was visible.

## ✅ Knowledge Check

1. What does a regression test protect?
2. Why should authorization tests use different user IDs?
3. Why is oversized input a security and reliability concern?
4. What should public error messages avoid?
5. Why should private-data tests include realistic record names?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: blank title, private search, deleted state, generic error, cross-user leak
  WATCH: logging secrets, success status with error body, missing owner check
END

KNOWLEDGE CHECK
BEGIN
  USE: past bug safeguard, ownership boundary, resource abuse, no internals, visible privacy promise
END
```

## 🔗 Resources

- [Official Python `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python `http.HTTPStatus` documentation](https://docs.python.org/3.14/library/http.html)
- [OWASP Web Security Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)
- [OWASP API Security Top 10](https://owasp.org/API-Security/)

## 🧭 Takeaways

- Security tests should prove forbidden behavior stays forbidden.
- Validation tests protect both user experience and system reliability.
- Regression tests preserve fixes that matter.
- Privacy expectations belong in automated tests, not only documentation.
