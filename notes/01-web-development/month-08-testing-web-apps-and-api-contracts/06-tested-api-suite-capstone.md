# Tested API Suite Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Plan a tested API suite for a small web project.
- Organize contract, validation, security, and workflow tests.
- Use `unittest` discovery to run a focused suite.
- Review code examples for safe input handling and testability.
- Turn tests into portfolio evidence.

## 🧠 Layman Explanation

The capstone is a safety checklist that runs itself. Instead of saying "the issue tracker should work," you write tests that prove creating, listing, validating, rejecting, and protecting issues still work every time the code changes.

> Key mental model: a professional test suite is executable documentation for the promises your app makes.

This capstone is not about writing the biggest possible app. It is about making a small app trustworthy.

## 🌍 Why This Matters

Employers and clients care about more than features. They care whether a developer can protect behavior, reason about failure, keep data private, and change code without breaking clients.

A tested API suite gives visible evidence of those skills. It shows that you can think like a backend engineer, not only write route code.

## 📚 Concept Walkthrough

| Capstone Area | Required Evidence |
|---|---|
| API contract | Tests for status codes, JSON fields, headers, and error codes. |
| Validation | Tests for blank, malformed, and oversized input. |
| Security | Tests for anonymous, wrong-user, and private-data cases. |
| Persistence | Tests with temporary SQLite state. |
| Regression | At least two tests named after bugs that must not return. |
| Test running | A documented `python -m unittest discover` command. |

Keep the project structure simple:

| File | Responsibility |
|---|---|
| `app/models.py` | Small dataclasses for requests, responses, and issues. |
| `app/repository.py` | SQLite access with parameterized queries. |
| `app/handlers.py` | Route-like functions that return response objects. |
| `tests/test_contracts.py` | Status, headers, and JSON shape tests. |
| `tests/test_security.py` | Validation, privacy, and authorization tests. |
| `tests/test_workflows.py` | Temporary database workflow tests. |

## 💻 Code Example

This compact capstone slice shows a handler and tests that can grow into a full suite.

```python
from dataclasses import dataclass
from http import HTTPStatus
import json
import unittest


@dataclass(frozen=True)
class Response:
    status: HTTPStatus
    payload: dict[str, object]
    headers: dict[str, str]


@dataclass(frozen=True)
class Issue:
    id: int
    owner_id: int
    title: str


def api_response(status: HTTPStatus, payload: dict[str, object]) -> Response:
    return Response(status, payload, {"Content-Type": "application/json"})


def parse_json_body(body: str) -> tuple[dict[str, object], str]:
    try:
        value = json.loads(body)
    except json.JSONDecodeError:
        return {}, "invalid_json"
    if not isinstance(value, dict):
        return {}, "invalid_json"
    return value, ""


def create_issue_handler(body: str, session: dict[str, int], next_id: int) -> Response:
    user_id = session.get("user_id")
    if user_id is None:
        return api_response(HTTPStatus.UNAUTHORIZED, {"error": {"code": "login_required"}})

    data, error_code = parse_json_body(body)
    if error_code:
        return api_response(HTTPStatus.BAD_REQUEST, {"error": {"code": error_code}})

    title = str(data.get("title", "")).strip()
    if not title:
        return api_response(HTTPStatus.UNPROCESSABLE_CONTENT, {"error": {"code": "validation_error"}})
    if len(title) > 80:
        return api_response(HTTPStatus.UNPROCESSABLE_CONTENT, {"error": {"code": "title_too_long"}})

    issue = Issue(next_id, user_id, title)
    return api_response(HTTPStatus.CREATED, {"data": {"id": issue.id, "title": issue.title}})


class TestedApiSuiteCapstone(unittest.TestCase):
    def assert_json_contract(self, response: Response) -> None:
        self.assertEqual(response.headers["Content-Type"], "application/json")
        self.assertIsInstance(response.payload, dict)

    def test_create_issue_success_contract(self) -> None:
        response = create_issue_handler('{"title": "Add health endpoint"}', {"user_id": 1}, next_id=42)

        self.assert_json_contract(response)
        self.assertEqual(response.status, HTTPStatus.CREATED)
        self.assertEqual(response.payload["data"], {"id": 42, "title": "Add health endpoint"})

    def test_regression_anonymous_user_cannot_create_issue(self) -> None:
        response = create_issue_handler('{"title": "Hidden issue"}', {}, next_id=43)

        self.assert_json_contract(response)
        self.assertEqual(response.status, HTTPStatus.UNAUTHORIZED)
        self.assertEqual(response.payload["error"]["code"], "login_required")

    def test_invalid_json_returns_stable_error_code(self) -> None:
        response = create_issue_handler("{bad json", {"user_id": 1}, next_id=44)

        self.assert_json_contract(response)
        self.assertEqual(response.status, HTTPStatus.BAD_REQUEST)
        self.assertEqual(response.payload["error"]["code"], "invalid_json")


if __name__ == "__main__":
    unittest.main()
```

A full capstone should move application code and test code into separate files. The lesson keeps them together only so the behavior is easy to study.

## ⚠️ Common Mistakes

- Building many routes before testing the first contract.
- Treating coverage percentage as more important than meaningful cases.
- Forgetting anonymous and wrong-user tests.
- Using a real database path in tests.
- Writing answer-key code instead of learning from the test design.

## 💡 Reminder

Tests are not decoration. In this capstone, the tests are part of the product.

## 🧼 Clean-Code Lens

- Keep handlers thin and deterministic.
- Move database work behind repository methods.
- Use helper assertions for repeated contract checks.
- Name regression tests after the behavior that must not break.
- Document the exact command used to run the suite.

## 🧪 Practice Tasks

1. Create the capstone folder structure with `app/` and `tests/`.
2. Implement `GET /issues` and `POST /issues` as testable handler functions.
3. Add contract tests for `Content-Type`, status codes, and `data` or `error` fields.
4. Add security tests for anonymous access and wrong-user access.
5. Add workflow tests with a temporary SQLite database.
6. Write a short README section showing how to run `python -m unittest discover`.

## ✅ Knowledge Check

1. Why is a tested API suite good portfolio evidence?
2. What should contract tests check besides status code?
3. Why should capstone database tests use temporary state?
4. What is one useful regression test name?
5. How should a learner decide whether to add another test?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: app package, tests package, handlers, contracts, validation, security, temporary database
  RUN: python -m unittest discover
  WATCH: real secrets, production database, giant untested handler
END

KNOWLEDGE CHECK
BEGIN
  USE: executable proof, headers and JSON shape, disposable state, named past bug, meaningful risk
END
```

## 🔗 Resources

- [Official Python `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python `sqlite3` documentation](https://docs.python.org/3.14/library/sqlite3.html)
- [Official Python `http.HTTPStatus` documentation](https://docs.python.org/3.14/library/http.html)
- [OWASP API Security Top 10](https://owasp.org/API-Security/)

## 🧭 Takeaways

- A tested API suite is executable documentation.
- Contract tests protect callers from accidental breakage.
- Security and regression tests protect trust.
- Temporary state keeps workflow tests safe and repeatable.
