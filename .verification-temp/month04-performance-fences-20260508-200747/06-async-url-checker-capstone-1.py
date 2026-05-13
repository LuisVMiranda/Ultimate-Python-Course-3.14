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
