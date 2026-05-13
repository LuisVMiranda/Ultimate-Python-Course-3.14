from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, UTC, timedelta
import json
from pathlib import Path
import shutil
import unittest


@dataclass(frozen=True)
class CacheRecord:
    symbol: str
    payload: dict[str, object]
    stored_at: datetime


def utc_now_text(now: datetime) -> str:
    if now.tzinfo != UTC:
        raise ValueError("cache timestamps must use UTC")
    return now.isoformat().replace("+00:00", "Z")


def cache_path(cache_dir: Path, symbol: str) -> Path:
    safe_symbol = symbol.upper()
    if not safe_symbol.isalpha() or len(safe_symbol) > 10:
        raise ValueError("symbol must be 1-10 letters")
    return cache_dir / f"{safe_symbol}.json"


def write_cache(cache_dir: Path, symbol: str, payload: dict[str, object], now: datetime) -> Path:
    cache_dir.mkdir(parents=True, exist_ok=True)
    record = {
        "symbol": symbol.upper(),
        "payload": payload,
        "stored_at": utc_now_text(now),
    }
    path = cache_path(cache_dir, symbol)
    path.write_text(json.dumps(record, indent=2), encoding="utf-8")
    return path


def read_cache(cache_dir: Path, symbol: str, now: datetime, max_age: timedelta) -> CacheRecord:
    path = cache_path(cache_dir, symbol)
    if not path.exists():
        raise FileNotFoundError("no cache entry for symbol")
    decoded = json.loads(path.read_text(encoding="utf-8"))
    if decoded.get("symbol") != symbol.upper():
        raise ValueError("cache symbol mismatch")
    stored_at_raw = decoded.get("stored_at")
    payload = decoded.get("payload")
    if not isinstance(stored_at_raw, str) or not isinstance(payload, dict):
        raise ValueError("cache record has invalid shape")
    stored_at = datetime.fromisoformat(stored_at_raw.replace("Z", "+00:00"))
    if stored_at.tzinfo != UTC:
        raise ValueError("cache timestamp must be UTC")
    if now - stored_at > max_age:
        raise ValueError("cache entry is stale")
    return CacheRecord(symbol=symbol.upper(), payload=payload, stored_at=stored_at)


def choose_payload(
    symbol: str,
    cache_dir: Path,
    now: datetime,
    max_age: timedelta,
    fresh_fetch,
) -> tuple[dict[str, object], str]:
    try:
        payload = fresh_fetch(symbol)
    except TimeoutError:
        cached = read_cache(cache_dir, symbol, now, max_age)
        return cached.payload, "cache"
    write_cache(cache_dir, symbol, payload, now)
    return payload, "fresh"


class CacheDecisionTests(unittest.TestCase):
    def test_timeout_uses_fresh_enough_cache(self) -> None:
        workspace = Path(".verification-temp") / "market-cache-test"
        if workspace.exists():
            shutil.rmtree(workspace)
        now = datetime(2026, 5, 5, 12, 0, tzinfo=UTC)
        write_cache(workspace, "PYBK", {"symbol": "PYBK", "price": "100.00"}, now - timedelta(minutes=5))

        def failing_fetch(symbol: str) -> dict[str, object]:
            raise TimeoutError("temporary timeout")

        payload, source = choose_payload("PYBK", workspace, now, timedelta(minutes=10), failing_fetch)

        self.assertEqual(payload["price"], "100.00")
        self.assertEqual(source, "cache")

    def test_successful_fetch_refreshes_cache(self) -> None:
        workspace = Path(".verification-temp") / "market-cache-refresh-test"
        if workspace.exists():
            shutil.rmtree(workspace)
        now = datetime(2026, 5, 5, 12, 0, tzinfo=UTC)

        payload, source = choose_payload(
            "PYBK",
            workspace,
            now,
            timedelta(minutes=10),
            lambda symbol: {"symbol": symbol, "price": "101.00"},
        )

        self.assertEqual(source, "fresh")
        self.assertEqual(payload["price"], "101.00")
        self.assertTrue(cache_path(workspace, "PYBK").exists())


if __name__ == "__main__":
    unittest.main()