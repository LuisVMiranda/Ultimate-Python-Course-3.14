# 05 - Testing Async Code with Fake Transports

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why async code should be tested without live services first.
- Use a fake async transport to make tests deterministic.
- Write async tests with `unittest.IsolatedAsyncioTestCase`.
- Verify success, failure, and timeout behavior.

## 🧠 Layman Explanation

Testing async code against the live internet is like practicing fire drills during a real emergency. Too many outside things can change: network speed, service behavior, credentials, rate limits, or outages. A fake transport gives you a small training room where the same scenario happens every time.

A transport is the part of the code that talks to the outside world. If you design it as a small replaceable object, tests can use a fake version while production code later uses a real client.

> Mental model: fake the boundary, not the business rule.

## 🌍 Why This Matters

Async bugs often involve timing, cancellation, partial failure, and resource cleanup. Live services make those bugs harder to reproduce. Professional teams usually test core async logic with fake clients and local fixtures before adding integration tests against real systems.

This lesson uses only standard-library tools. `unittest.IsolatedAsyncioTestCase` gives each async test an event loop and cancels remaining tasks at the end of the test run.

## 📚 Concept Walkthrough

| Testing Piece | Purpose | Professional Habit |
|---|---|---|
| Fake transport | Simulate external I/O | Keep tests deterministic |
| Async test method | Await the coroutine under test | Test behavior as it actually runs |
| Timeout test | Prove overdue work is handled | Avoid unbounded test hangs |
| Result object | Make assertions clear | Avoid parsing printed output |
| Isolated loop | Keep tests from leaking tasks | Improve reliability |

## 💻 Code Example

```python
from __future__ import annotations

import asyncio
import unittest
from dataclasses import dataclass


@dataclass(frozen=True)
class FakeResponse:
    status_code: int
    body: str


@dataclass(frozen=True)
class StatusResult:
    url: str
    status: str
    detail: str


class FakeAsyncTransport:
    def __init__(self, responses: dict[str, FakeResponse], delays: dict[str, float] | None = None) -> None:
        self._responses = responses
        self._delays = delays or {}
        self.requested_urls: list[str] = []

    async def get(self, url: str) -> FakeResponse:
        self.requested_urls.append(url)
        await asyncio.sleep(self._delays.get(url, 0.0))
        if url not in self._responses:
            raise LookupError("no fake response configured")
        return self._responses[url]


async def check_url(url: str, transport: FakeAsyncTransport, timeout_seconds: float) -> StatusResult:
    try:
        async with asyncio.timeout(timeout_seconds):
            response = await transport.get(url)
    except TimeoutError:
        return StatusResult(url, "timeout", "request exceeded timeout")
    except LookupError as exc:
        return StatusResult(url, "error", str(exc))

    if 200 <= response.status_code < 400:
        return StatusResult(url, "ok", f"HTTP {response.status_code}")
    return StatusResult(url, "review", f"HTTP {response.status_code}")


class UrlCheckTests(unittest.IsolatedAsyncioTestCase):
    async def test_success_result_uses_fake_response(self) -> None:
        transport = FakeAsyncTransport({"https://example.test": FakeResponse(200, "OK")})
        result = await check_url("https://example.test", transport, timeout_seconds=0.1)
        self.assertEqual(result.status, "ok")
        self.assertEqual(transport.requested_urls, ["https://example.test"])

    async def test_missing_fake_response_becomes_error(self) -> None:
        transport = FakeAsyncTransport({})
        result = await check_url("https://missing.test", transport, timeout_seconds=0.1)
        self.assertEqual(result.status, "error")
        self.assertIn("no fake response", result.detail)

    async def test_slow_fake_response_times_out(self) -> None:
        url = "https://slow.example.test"
        transport = FakeAsyncTransport({url: FakeResponse(200, "OK")}, delays={url: 0.2})
        result = await check_url(url, transport, timeout_seconds=0.01)
        self.assertEqual(result.status, "timeout")


if __name__ == "__main__":
    unittest.main(verbosity=2)
```

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Testing beginner async code against real URLs | Flaky, slow, privacy-risky tests | Use fake transports first |
| Asserting only printed text | Hard to diagnose failures | Assert result objects |
| No timeout test | Stuck awaits go unnoticed | Test the timeout path |
| Reusing event loops manually | Leaky test state | Use standard test helpers |

## 💡 Reminder

If a test needs the public internet to pass, it is not a reliable first-line unit test.

## 🧼 Clean-Code Lens

- Put external I/O behind a small transport object.
- Keep fake responses explicit in each test.
- Make timeout values tiny but deterministic in tests.
- Assert state and result objects before checking formatted output.
- Keep test data fictional and free of real service names or private URLs.

## 🧪 Practice Tasks

1. Add a test for an HTTP `503` fake response.
2. Add a `body_contains` field and test whether the body includes `"OK"`.
3. Record the number of fake requests and assert it in each test.
4. Explain which tests should remain fake even after a real HTTP client is added.

## ✅ Knowledge Check

1. Why is a fake transport useful for async tests?
2. What does `IsolatedAsyncioTestCase` let a test method do?
3. Why should timeout behavior have its own test?
4. What is the difference between testing the boundary and testing the business rule?
5. Why are result objects easier to test than printed summaries?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: 503 review result, body rule, request count, unit versus integration boundary
  WATCH: keep tests local and deterministic
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: deterministic boundary, await in test, overdue path, fake I/O not fake logic, structured assertions
END
```

## 🔗 Resources

- [Python 3.14 Standard Library: `unittest.IsolatedAsyncioTestCase`](https://docs.python.org/3.14/library/unittest.html#unittest.IsolatedAsyncioTestCase)
- [Python 3.14 Standard Library: `asyncio.timeout()`](https://docs.python.org/3.14/library/asyncio-task.html#timeouts)
- [Python 3.14 Standard Library: `unittest`](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Fake transports make async tests repeatable.
- Async test methods should await the coroutine under test.
- Timeout paths need direct coverage.
- Replaceable boundaries make future real-client work safer.

