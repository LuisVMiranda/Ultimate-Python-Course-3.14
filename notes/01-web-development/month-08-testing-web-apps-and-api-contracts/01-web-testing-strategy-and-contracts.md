# Web Testing Strategy and Contracts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain web testing in plain language.
- Separate unit, integration, contract, regression, and end-to-end tests.
- Decide what API behavior must stay stable for callers.
- Avoid over-testing private implementation details.
- Design small handlers that are easy to test.

## 🧠 Layman Explanation

A web app is like a service desk. People arrive with requests, the desk checks the rules, writes or reads records, and returns a response. Testing is how you prove the desk still follows the rules after you change the building behind it.

> Key mental model: a web contract is the promise a caller can rely on, even when the internal code changes.

For an API, the contract includes route, method, status code, headers, JSON fields, validation errors, and privacy behavior.

## 🌍 Why This Matters

Web apps are changed often. A developer may rename a field, loosen validation, expose private data, or return a different error shape without noticing. The server still starts, but clients break.

Professional teams use tests to protect stable behavior. They do not test every private helper equally. They decide which promises matter, then write tests at the right level.

## 📚 Concept Walkthrough

| Test Type | What It Proves | Example |
|---|---|---|
| Unit test | One small function behaves correctly. | `validate_issue_payload()` rejects blank titles. |
| Handler test | A route handler maps input to response. | `POST /issues` returns `201` with `data.id`. |
| Contract test | Caller-visible behavior stays stable. | Error responses always include `error.code`. |
| Integration test | Several parts work together. | Handler writes to a temporary SQLite database. |
| Regression test | A past bug stays fixed. | Private issues never appear in public lists. |
| End-to-end test | The whole running app works from outside. | A real HTTP client creates and fetches an issue. |

The lower levels are fast and precise. The higher levels give confidence that wiring works. A healthy suite uses both, but most beginner web logic should become testable before a live server is involved.

## 💻 Code Example

This example names a small API contract and tests it directly.

```python
from dataclasses import dataclass
from http import HTTPStatus
import unittest


@dataclass(frozen=True)
class Response:
    status: HTTPStatus
    body: dict[str, object]
    headers: dict[str, str]


def health_handler() -> Response:
    return Response(
        status=HTTPStatus.OK,
        body={"data": {"status": "ok"}},
        headers={"Content-Type": "application/json"},
    )


class HealthContractTests(unittest.TestCase):
    def test_health_response_contract(self) -> None:
        response = health_handler()

        self.assertEqual(response.status, HTTPStatus.OK)
        self.assertEqual(response.headers["Content-Type"], "application/json")
        self.assertIn("data", response.body)
        self.assertEqual(response.body["data"], {"status": "ok"})


if __name__ == "__main__":
    unittest.main()
```

The test does not care how `health_handler()` is organized internally. It protects the promise that clients depend on.

## ⚠️ Common Mistakes

- Testing only that a server starts.
- Testing private helper calls instead of response behavior.
- Treating every test as an end-to-end test.
- Ignoring error responses because success paths feel easier.
- Letting tests share global state that changes between runs.

## 💡 Reminder

The best first web tests are small, deterministic, and focused on caller-visible behavior.

## 🧼 Clean-Code Lens

- Keep request parsing separate from business rules.
- Return simple response objects from handlers.
- Make validation helpers pure when possible.
- Test public contracts before private helper structure.
- Name tests after behavior, not implementation details.

## 🧪 Practice Tasks

1. Write a contract list for `GET /issues`.
2. Identify which parts of that contract belong to status, headers, and JSON body.
3. Write one unit test for a title validator.
4. Write one handler test for a successful `GET /health`.
5. Describe one end-to-end test that should exist later, but not first.

## ✅ Knowledge Check

1. What is an API contract?
2. Why should handler tests avoid private implementation details?
3. What is one difference between a unit test and an integration test?
4. Why are regression tests useful after fixing a privacy bug?
5. What makes a test deterministic?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: route, method, status, JSON fields, headers, validation, privacy
  WATCH: testing private calls, shared global state, live server too early
END

KNOWLEDGE CHECK
BEGIN
  USE: caller-visible promise, behavior over internals, isolated function, connected parts, fixed input and output
END
```

## 🔗 Resources

- [Official Python `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python `http.HTTPStatus` documentation](https://docs.python.org/3.14/library/http.html)
- [Official Python tutorial: errors and exceptions](https://docs.python.org/3.14/tutorial/errors.html)

## 🧭 Takeaways

- Web tests protect contracts, not just code paths.
- Handler tests can be fast when handlers accept simple objects.
- Contract tests should cover success, failure, headers, and payload shape.
- Regression tests turn past bugs into permanent safeguards.
