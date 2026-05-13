# Request and Response Fixtures

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build simple request and response objects for tests.
- Use fixtures to remove repetitive setup.
- Test route handlers without sockets.
- Keep test data small and explicit.
- Avoid leaking state between tests.

## 🧠 Layman Explanation

A fixture is like a prepared practice field. Instead of rebuilding the field for every drill, you prepare a clean version with the same lines and equipment. Each test gets what it needs without depending on the mess left by another test.

> Key mental model: a fixture creates a known starting point for a test.

For web apps, useful fixtures include fake requests, in-memory repositories, temporary databases, fake sessions, and sample JSON payloads.

## 🌍 Why This Matters

Web handlers often need repeated setup: method, path, query parameters, headers, body, current user, and storage. If every test builds that by hand, the suite becomes noisy and inconsistent.

Good fixtures keep tests readable while still showing the important input. They also reduce security mistakes because tests can consistently include unauthenticated, unauthorized, and malformed cases.

## 📚 Concept Walkthrough

| Fixture | Purpose | Safety Habit |
|---|---|---|
| Fake request | Represents method, path, headers, and body. | Keep body size and type explicit. |
| Response object | Captures status, headers, and payload. | Assert stable fields, not formatting noise. |
| Sample data | Gives realistic records. | Include private and public examples. |
| Temporary repository | Avoids production state. | Reset it for each test. |
| Fake user/session | Tests authentication boundaries. | Include missing and invalid identities. |

Fixtures should make tests shorter, not mysterious. If a fixture hides the behavior being tested, simplify it.

## 💻 Code Example

This handler uses a fake request fixture and returns a response object.

```python
from dataclasses import dataclass, field
from http import HTTPStatus
import json
import unittest


@dataclass(frozen=True)
class Request:
    method: str
    path: str
    headers: dict[str, str] = field(default_factory=dict)
    body: str = ""


@dataclass(frozen=True)
class Response:
    status: HTTPStatus
    payload: dict[str, object]
    headers: dict[str, str] = field(default_factory=lambda: {"Content-Type": "application/json"})


def make_json_request(method: str, path: str, payload: dict[str, object]) -> Request:
    return Request(
        method=method,
        path=path,
        headers={"Content-Type": "application/json"},
        body=json.dumps(payload),
    )


def echo_title_handler(request: Request) -> Response:
    if request.method != "POST":
        return Response(HTTPStatus.METHOD_NOT_ALLOWED, {"error": {"code": "method_not_allowed"}})
    if request.headers.get("Content-Type") != "application/json":
        return Response(HTTPStatus.UNSUPPORTED_MEDIA_TYPE, {"error": {"code": "unsupported_media_type"}})

    data = json.loads(request.body)
    title = str(data.get("title", "")).strip()
    if not title:
        return Response(HTTPStatus.UNPROCESSABLE_CONTENT, {"error": {"code": "validation_error"}})

    return Response(HTTPStatus.CREATED, {"data": {"title": title}})


class RequestFixtureTests(unittest.TestCase):
    def test_json_request_fixture_reduces_noise(self) -> None:
        request = make_json_request("POST", "/issues", {"title": "Fix account export"})

        response = echo_title_handler(request)

        self.assertEqual(response.status, HTTPStatus.CREATED)
        self.assertEqual(response.payload["data"], {"title": "Fix account export"})

    def test_wrong_content_type_is_rejected(self) -> None:
        request = Request("POST", "/issues", headers={"Content-Type": "text/plain"}, body="title=bad")

        response = echo_title_handler(request)

        self.assertEqual(response.status, HTTPStatus.UNSUPPORTED_MEDIA_TYPE)
        self.assertEqual(response.payload["error"]["code"], "unsupported_media_type")


if __name__ == "__main__":
    unittest.main()
```

The fixture keeps the successful case readable. The failure case stays explicit because the wrong content type is the point of the test.

## ⚠️ Common Mistakes

- Creating huge shared fixtures that hide the important input.
- Reusing mutable fixture data across tests.
- Making every fake request valid, so invalid cases never get tested.
- Forgetting headers when testing JSON APIs.
- Testing encoded JSON strings instead of parsed payloads.

## 💡 Reminder

A fixture should make the test easier to read. It should not make the test harder to understand.

## 🧼 Clean-Code Lens

- Use small dataclasses for request and response shapes.
- Prefer helper functions for common valid requests.
- Keep invalid requests explicit in the test body.
- Reset repositories, sessions, and temporary files for every test.
- Avoid global mutable test data.

## 🧪 Practice Tasks

1. Add a request fixture for `GET /issues?status=open`.
2. Add a response assertion helper that checks JSON content type.
3. Write a test for missing `Content-Type`.
4. Write a test for malformed JSON.
5. Refactor repeated handler setup into a fixture without hiding the route being tested.

## ✅ Knowledge Check

1. What is a fixture?
2. Why should invalid test inputs often stay explicit?
3. What state should be reset between tests?
4. Why is a fake request useful before using a live server?
5. What can go wrong with shared mutable fixture data?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: fake request, response helper, header, malformed JSON, small setup helper
  WATCH: hidden invalid input, global list mutation, production database
END

KNOWLEDGE CHECK
BEGIN
  USE: known starting point, visible edge case, isolated state, no socket, cross-test leak
END
```

## 🔗 Resources

- [Official Python `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python `http.HTTPStatus` documentation](https://docs.python.org/3.14/library/http.html)

## 🧭 Takeaways

- Request and response fixtures make handler tests clear.
- Good fixtures reduce repetition without hiding behavior.
- Invalid cases need direct, readable test inputs.
- Isolated state keeps web tests trustworthy.
