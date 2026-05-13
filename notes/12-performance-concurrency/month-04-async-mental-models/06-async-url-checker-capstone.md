# 06 - Async URL Checker Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local async URL checker around fake transport responses.
- Validate URL shape before scheduling async work.
- Limit concurrent checks with `asyncio.Semaphore`.
- Apply per-URL timeouts and summarize outcomes.
- Include deterministic tests through a `--test` mode.

## 🧠 Layman Explanation

This capstone is a small monitoring-style tool. It receives a list of fictional URLs, checks each one through a fake async transport, and prints a summary. It does not contact the internet. The purpose is to practice the async shape that a real checker would need: validation, scheduling, timeouts, bounded concurrency, and testable results.

Think of it like a training simulator. The buttons and procedures are realistic, but the system is not pointed at real customer infrastructure.

> Mental model: a professional async checker controls how much work runs, how long each wait may last, and how every result is reported.

## 🌍 Why This Matters

URL checkers, uptime monitors, API health probes, and service-status dashboards are common beginner-friendly async projects. They also carry real risks if written carelessly: probing live systems without permission, leaking private URLs into logs, creating too many simultaneous requests, or hiding timeouts as generic failures.

This capstone keeps the work local and fictional while teaching the design boundaries that real systems need later.

## 📚 Concept Walkthrough

| Capstone Piece | Responsibility | Safety or Quality Habit |
|---|---|---|
| `validate_url()` | Accept only `http` and `https` URLs with hosts | Reject unclear input before scheduling |
| `FakeAsyncTransport` | Simulate async network responses | Keep examples deterministic and legal |
| `check_one_url()` | Apply timeout and classify result | Avoid unbounded waits |
| `run_url_checks()` | Limit concurrent checks with a semaphore | Avoid accidental request storms |
| `--test` mode | Run deterministic checks | Protect future refactors |

## 💻 Complete Capstone

Save this as `async_url_checker_capstone.py`. Run the demo with `python async_url_checker_capstone.py`. Run tests with `python async_url_checker_capstone.py --test`.

```python
from __future__ import annotations

import argparse
import asyncio
from dataclasses import dataclass
from urllib.parse import urlsplit


@dataclass(frozen=True)
class UrlRequest:
    url: str
    timeout_seconds: float = 0.2


@dataclass(frozen=True)
class FakeResponse:
    status_code: int
    body: str


@dataclass(frozen=True)
class UrlResult:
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


def validate_url(url: str) -> str:
    cleaned = url.strip()
    parts = urlsplit(cleaned)
    if parts.scheme not in {"http", "https"}:
        raise ValueError("URL must use http or https")
    if not parts.netloc:
        raise ValueError("URL must include a host")
    if parts.username or parts.password:
        raise ValueError("URL must not include credentials")
    return cleaned


def classify_status(status_code: int) -> str:
    if 200 <= status_code < 400:
        return "ok"
    if 400 <= status_code < 600:
        return "review"
    return "error"


async def check_one_url(request: UrlRequest, transport: FakeAsyncTransport) -> UrlResult:
    try:
        safe_url = validate_url(request.url)
    except ValueError as exc:
        return UrlResult(request.url, "invalid", str(exc))

    if request.timeout_seconds <= 0:
        return UrlResult(safe_url, "invalid", "timeout must be positive")

    try:
        async with asyncio.timeout(request.timeout_seconds):
            response = await transport.get(safe_url)
    except TimeoutError:
        return UrlResult(safe_url, "timeout", "fake request exceeded timeout")
    except LookupError as exc:
        return UrlResult(safe_url, "error", str(exc))

    status = classify_status(response.status_code)
    return UrlResult(safe_url, status, f"HTTP {response.status_code}")


async def run_url_checks(
    requests: list[UrlRequest],
    transport: FakeAsyncTransport,
    concurrency_limit: int,
) -> list[UrlResult]:
    if concurrency_limit <= 0:
        raise ValueError("concurrency_limit must be positive")

    semaphore = asyncio.Semaphore(concurrency_limit)
    tasks: list[asyncio.Task[UrlResult]] = []

    async def limited_check(request: UrlRequest) -> UrlResult:
        async with semaphore:
            return await check_one_url(request, transport)

    async with asyncio.TaskGroup() as group:
        for request in requests:
            task = group.create_task(limited_check(request), name=f"url-check:{request.url}")
            tasks.append(task)

    return [task.result() for task in tasks]


def summarize_results(results: list[UrlResult]) -> str:
    counts: dict[str, int] = {}
    for result in results:
        counts[result.status] = counts.get(result.status, 0) + 1

    lines = ["Async URL Checker Summary", "========================="]
    for status, count in sorted(counts.items()):
        lines.append(f"{status}: {count}")
    lines.append("")
    for result in results:
        lines.append(f"- {result.url}: {result.status} ({result.detail})")
    lines.append("")
    lines.append("Safety note: demo uses fake responses and does not contact live URLs.")
    return "\n".join(lines)


def build_demo_transport() -> FakeAsyncTransport:
    responses = {
        "https://billing.example.test/health": FakeResponse(200, "OK"),
        "https://search.example.test/health": FakeResponse(503, "Service unavailable"),
        "https://support.example.test/health": FakeResponse(204, ""),
    }
    delays = {
        "https://billing.example.test/health": 0.05,
        "https://search.example.test/health": 0.05,
        "https://support.example.test/health": 0.30,
    }
    return FakeAsyncTransport(responses, delays)


async def run_demo() -> int:
    requests = [
        UrlRequest("https://billing.example.test/health"),
        UrlRequest("https://search.example.test/health"),
        UrlRequest("https://support.example.test/health", timeout_seconds=0.1),
        UrlRequest("ftp://legacy.example.test/health"),
        UrlRequest("https://missing.example.test/health"),
    ]
    results = await run_url_checks(requests, build_demo_transport(), concurrency_limit=2)
    print(summarize_results(results))
    return 0


async def test_validate_url_rejects_unsafe_shapes() -> None:
    invalid_urls = [
        "ftp://example.test",
        "https://user:secret@example.test",
        "https:///missing-host",
    ]
    for url in invalid_urls:
        try:
            validate_url(url)
        except ValueError:
            continue
        raise AssertionError(f"expected invalid URL: {url}")


async def test_success_and_review_results() -> None:
    transport = FakeAsyncTransport(
        {
            "https://ok.example.test": FakeResponse(200, "OK"),
            "https://review.example.test": FakeResponse(500, "Oops"),
        }
    )
    results = await run_url_checks(
        [UrlRequest("https://ok.example.test"), UrlRequest("https://review.example.test")],
        transport,
        concurrency_limit=2,
    )
    assert [result.status for result in results] == ["ok", "review"]


async def test_timeout_result_is_reported() -> None:
    url = "https://slow.example.test"
    transport = FakeAsyncTransport({url: FakeResponse(200, "OK")}, delays={url: 0.2})
    result = await check_one_url(UrlRequest(url, timeout_seconds=0.01), transport)
    assert result.status == "timeout"


async def test_missing_fake_response_is_error() -> None:
    result = await check_one_url(UrlRequest("https://missing.example.test"), FakeAsyncTransport({}))
    assert result.status == "error"
    assert "no fake response" in result.detail


async def test_invalid_concurrency_limit_is_rejected() -> None:
    try:
        await run_url_checks([], FakeAsyncTransport({}), concurrency_limit=0)
    except ValueError as exc:
        assert "positive" in str(exc)
    else:
        raise AssertionError("expected ValueError")


async def test_summary_includes_safety_note() -> None:
    report = summarize_results([UrlResult("https://ok.example.test", "ok", "HTTP 200")])
    assert "fake responses" in report
    assert "ok: 1" in report


async def run_tests() -> int:
    await test_validate_url_rejects_unsafe_shapes()
    await test_success_and_review_results()
    await test_timeout_result_is_reported()
    await test_missing_fake_response_is_error()
    await test_invalid_concurrency_limit_is_rejected()
    await test_summary_includes_safety_note()
    print("6 async tests passed")
    return 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check fictional URLs with a fake async transport.")
    parser.add_argument("--test", action="store_true", help="run deterministic capstone tests")
    return parser.parse_args()


async def async_main() -> int:
    args = parse_args()
    if args.test:
        return await run_tests()
    return await run_demo()


if __name__ == "__main__":
    raise SystemExit(asyncio.run(async_main()))
```

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Probing real URLs during beginner tests | Legal, privacy, and reliability problems | Use fake transports first |
| No concurrency limit | Too many requests at once | Use a semaphore or client limit |
| Accepting URLs with credentials | Secrets can leak into logs | Reject credentials before scheduling |
| No per-check timeout | One wait can stall the checker | Apply timeout around each check |
| Mixing formatting with async worker logic | Harder tests and refactors | Return result objects, format later |

## 💡 Reminder

Real async monitoring must be permission-aware, timeout-aware, and rate-aware before it touches live systems.

## 🧼 Clean-Code Lens

- Validate input before scheduling async work.
- Keep fake transport behavior explicit and deterministic.
- Use `TaskGroup` for related task ownership.
- Use `Semaphore` for a clear concurrency limit.
- Keep report output privacy-aware and avoid logging credentials or private paths.
- Preserve result ordering when that makes reports easier to compare.

## 🧪 Practice Tasks

1. Add a `label` field to `UrlRequest` so reports can show a friendly service name.
2. Add a maximum URL count check before scheduling tasks.
3. Add a test for a negative timeout.
4. Change `summarize_results()` to list non-`ok` results before healthy results.
5. Write a short note explaining what extra permission checks would be needed before using real URLs.

## ✅ Knowledge Check

1. Why does the capstone use a fake async transport?
2. What does the semaphore protect against?
3. Why does `validate_url()` reject credentials in URLs?
4. Why does each URL request have its own timeout?
5. What makes the `--test` mode useful before future refactoring?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: service label, maximum batch size, timeout validation, report ordering, permission note
  WATCH: keep demo local-only and do not add live probing
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: deterministic legal testing, concurrency cap, secret leakage, bounded wait, regression safety
END
```

## 🔗 Resources

- [Python 3.14 Standard Library: `asyncio`](https://docs.python.org/3.14/library/asyncio.html)
- [Python 3.14 Standard Library: Task Groups](https://docs.python.org/3.14/library/asyncio-task.html#task-groups)
- [Python 3.14 Standard Library: `asyncio.Semaphore`](https://docs.python.org/3.14/library/asyncio-sync.html#asyncio.Semaphore)
- [Python 3.14 Standard Library: `urllib.parse`](https://docs.python.org/3.14/library/urllib.parse.html)
- [Python 3.14 Standard Library: `argparse`](https://docs.python.org/3.14/library/argparse.html)

## 🧭 Takeaways

- Async URL checkers need validation, timeout, ownership, and concurrency limits.
- Fake transports teach the shape without touching real systems.
- Semaphores protect external services and your own process.
- Result objects make async behavior easier to test and explain.
- A safe capstone is local, fictional, deterministic, and permission-aware.

