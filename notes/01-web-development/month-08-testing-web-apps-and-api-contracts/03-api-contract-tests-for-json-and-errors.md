# API Contract Tests for JSON and Errors

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test stable JSON response shapes.
- Assert status codes and error codes together.
- Check required headers for API responses.
- Avoid brittle string comparisons.
- Design error payloads that help clients recover.

## 🧠 Layman Explanation

An API response is a receipt. The exact paper texture does not matter, but the receipt must include the total, date, item list, and receipt number in places the customer can understand.

> Key mental model: test the fields clients depend on, not the incidental formatting around them.

For JSON APIs, this usually means parsing JSON into a dictionary and checking required keys, value types, status codes, and error codes.

## 🌍 Why This Matters

Client applications depend on stable response shapes. If `error.code` disappears, a mobile app may no longer know whether to show a validation message, ask the user to log in, or retry later.

Contract tests prevent accidental breakage. They also make API design clearer because you must decide which fields are stable promises.

## 📚 Concept Walkthrough

| Contract Piece | Success Example | Error Example |
|---|---|---|
| Status | `200 OK` | `422 Unprocessable Content` |
| Header | `Content-Type: application/json` | `Content-Type: application/json` |
| Top-level field | `data` | `error` |
| Stable code | Optional on success | `validation_error` |
| Details | `meta.count` | `details.title` |

Error payloads should be useful without leaking private internals. A database exception name, SQL query, filesystem path, or secret value should not appear in a public API response.

## 💻 Code Example

This example tests parsed JSON and structured error contracts.

```python
from dataclasses import dataclass
from http import HTTPStatus
import json
import unittest


@dataclass(frozen=True)
class RawResponse:
    status: HTTPStatus
    body: str
    headers: dict[str, str]


def json_response(status: HTTPStatus, payload: dict[str, object]) -> RawResponse:
    return RawResponse(
        status=status,
        body=json.dumps(payload, sort_keys=True),
        headers={"Content-Type": "application/json"},
    )


def create_issue(payload: dict[str, object]) -> RawResponse:
    title = str(payload.get("title", "")).strip()
    if not title:
        return json_response(
            HTTPStatus.UNPROCESSABLE_CONTENT,
            {
                "error": {
                    "code": "validation_error",
                    "message": "Request body failed validation.",
                    "details": {"title": "Title is required."},
                }
            },
        )

    return json_response(HTTPStatus.CREATED, {"data": {"id": 1, "title": title}})


class ApiContractTests(unittest.TestCase):
    def assert_json_response(self, response: RawResponse) -> dict[str, object]:
        self.assertEqual(response.headers["Content-Type"], "application/json")
        return json.loads(response.body)

    def test_created_issue_contract(self) -> None:
        response = create_issue({"title": "Fix billing export"})
        payload = self.assert_json_response(response)

        self.assertEqual(response.status, HTTPStatus.CREATED)
        self.assertEqual(payload["data"], {"id": 1, "title": "Fix billing export"})

    def test_validation_error_contract(self) -> None:
        response = create_issue({"title": "   "})
        payload = self.assert_json_response(response)

        self.assertEqual(response.status, HTTPStatus.UNPROCESSABLE_CONTENT)
        self.assertEqual(payload["error"]["code"], "validation_error")
        self.assertIn("title", payload["error"]["details"])
        self.assertNotIn("sqlite", response.body.lower())


if __name__ == "__main__":
    unittest.main()
```

The test checks stable behavior and also guards against leaking implementation details in an error response.

## ⚠️ Common Mistakes

- Comparing raw JSON strings when field order does not matter.
- Testing status codes without checking payload shape.
- Returning different error shapes for every handler.
- Leaking stack traces, SQL, file paths, or secrets in API errors.
- Making clients infer errors from English messages instead of stable codes.

## 💡 Reminder

Human-readable messages help people, but stable machine-readable codes help client software.

## 🧼 Clean-Code Lens

- Build one helper for success JSON and one helper for error JSON.
- Keep error codes stable and documented.
- Assert that security-sensitive internals are absent from public errors.
- Prefer parsed JSON assertions over string formatting assertions.
- Keep response helpers boring and predictable.

## 🧪 Practice Tasks

1. Add a `not_found` error contract for `GET /issues/999`.
2. Add a test that all API responses include `Content-Type`.
3. Add a test that validation errors include a stable `details` dictionary.
4. Add a test that public error bodies do not include local file paths.
5. Write a short contract table for one endpoint.

## ✅ Knowledge Check

1. Why should clients rely on `error.code` instead of English error text?
2. Why is parsed JSON testing better than raw string testing?
3. What should a validation error response include?
4. What information should public API errors avoid leaking?
5. Why should status code and payload shape be tested together?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: not_found, Content-Type, details, no paths, endpoint table
  WATCH: brittle JSON strings, unstable English-only errors, internal leaks
END

KNOWLEDGE CHECK
BEGIN
  USE: stable machine code, decoded structure, field details, no stack or secrets, full contract
END
```

## 🔗 Resources

- [Official Python `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python `http.HTTPStatus` documentation](https://docs.python.org/3.14/library/http.html)
- [Official Python `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- API contract tests protect the shape callers depend on.
- Error codes should be stable and machine-readable.
- Tests should parse JSON before asserting fields.
- Error tests should include privacy and information-leak checks.
