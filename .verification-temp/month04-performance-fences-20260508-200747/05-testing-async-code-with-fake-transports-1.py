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
