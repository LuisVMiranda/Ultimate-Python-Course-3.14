# Building a Safe HTTP Client with urllib

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a small HTTP client is responsible for.
- Use `urllib.request.Request` and an injected opener to fetch JSON-like bytes.
- Set an explicit timeout for blocking network work.
- Convert HTTP and URL failures into clear automation results.

## 🧠 Layman Explanation

An HTTP client is the part of your script that knows how to ask a web service for data. Think of it as the courier: it prepares the request, carries it to the service, waits only a reasonable amount of time, and brings back the response. It should not also decide business rules, write reports, or print secrets.

> Key mental model: put network behavior behind a small doorway so the rest of your program can stay testable.

## 🌍 Why This Matters

Real automation often runs unattended. If a script hangs forever because a server is slow, a scheduled job may pile up, block reports, or hide a production issue. If the same script prints a token while debugging, it can create an incident. A safe client keeps the risky part small and predictable.

| Responsibility | Good Client Behavior | Why It Helps |
|---|---|---|
| Request setup | Uses explicit method and headers | Reviewers can see intent. |
| Timeout | Always sets a limit | Jobs do not hang forever. |
| Errors | Returns clear failure messages | Operators know what happened. |
| Testing | Accepts an injected opener | Unit tests avoid live network calls. |

## 📚 Concept Walkthrough

The standard library's `urllib.request.urlopen()` can open URLs and accepts a timeout. For teaching and testing, it is better to wrap network access in a function or class and inject the opener. That lets you use a fake opener in tests and examples.

In production, you may later use a higher-level package such as `requests` or `httpx`, but the same core habits remain: explicit timeout, careful headers, clear error handling, and response validation.

## 💻 Code Example

```python
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.request import Request


@dataclass(frozen=True)
class FetchResult:
    ok: bool
    status: int | None
    body: bytes
    error: str = ""


class FakeResponse:
    def __init__(self, body: bytes, status: int = 200) -> None:
        self.body = body
        self.status = status

    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        return None

    def read(self) -> bytes:
        return self.body


class FakeOpener:
    def open(self, request: Request, timeout: float) -> FakeResponse:
        if timeout <= 0:
            raise TimeoutError("timeout must be positive")
        return FakeResponse(b'{"records": []}', status=200)


def fetch_bytes(url: str, opener: FakeOpener, timeout_seconds: float = 5.0) -> FetchResult:
    request = Request(
        url,
        headers={"Accept": "application/json", "User-Agent": "PythonCourseSync/1.0"},
        method="GET",
    )

    try:
        with opener.open(request, timeout=timeout_seconds) as response:
            return FetchResult(ok=True, status=response.status, body=response.read())
    except TimeoutError as exc:
        return FetchResult(ok=False, status=None, body=b"", error=f"Timed out: {exc}")
    except HTTPError as exc:
        return FetchResult(ok=False, status=exc.code, body=b"", error=f"HTTP error: {exc.code}")
    except URLError as exc:
        return FetchResult(ok=False, status=None, body=b"", error=f"URL error: {exc.reason}")


if __name__ == "__main__":
    result = fetch_bytes("https://api.example.test/v1/tickets", FakeOpener())
    print(result)
```

The fake opener uses the same shape your real client expects, but it does not contact the internet. This keeps the example reliable and makes tests fast.

## ⚠️ Common Mistakes

- Calling the network directly from every business function.
- Leaving the timeout at the global default.
- Printing headers that may include authentication tokens.
- Handling all exceptions with `except Exception` and losing useful detail.
- Making tests depend on a real third-party service.

## 💡 Reminder

Network code should be easy to replace with a fake during tests.

## 🧼 Clean-Code Lens

- Use a result object instead of returning unrelated tuples.
- Keep the client focused on fetching bytes, not interpreting business meaning.
- Pass timeout as configuration rather than burying a magic number.
- Catch specific network exceptions.
- Keep user-agent text clear and professional.

## 🧪 Practice Tasks

1. Add a `timeout_seconds` validation that rejects values above 30.
2. Change `FakeOpener` so it can simulate a timeout.
3. Add a `request_id` field to `FetchResult` without exposing headers.
4. Write a short test plan for status `404`, timeout, and success.

## ✅ Knowledge Check

1. Why is an explicit timeout important for automation?
2. Why does the example inject an opener instead of calling `urlopen()` directly everywhere?
3. Which exception type represents an HTTP status failure?
4. Why should authentication headers stay out of logs?
5. What part of the program should parse the JSON body?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: blocking calls, dependency injection, HTTPError, token secrecy
  WATCH: separate fetching bytes from interpreting records
END

PRACTICE
BEGIN
  CONSIDER: timeout bounds, fake opener modes, safe metadata, status branches
  WATCH: do not print Authorization values
END
```

## 🔗 Resources

- [Official Python 3.14 `urllib.request` documentation](https://docs.python.org/3.14/library/urllib.request.html)
- [Official Python 3.14 `urllib.error` documentation](https://docs.python.org/3.14/library/urllib.error.html)
- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- A safe HTTP client has a small job: prepare, fetch, timeout, and report failures.
- Injecting network access makes examples and tests reliable.
- Clear error branches are part of professional automation design.

