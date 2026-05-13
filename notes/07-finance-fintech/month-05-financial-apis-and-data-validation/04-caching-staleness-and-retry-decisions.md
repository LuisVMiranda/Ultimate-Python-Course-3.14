# 04 - Caching, Staleness, And Retry Decisions

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why financial API caches need freshness rules.
- Store a minimized local cache record.
- Decide when cache fallback is acceptable.
- Avoid retry logic that hides permanent data problems.

## 🧠 Layman Explanation

A cache is like keeping yesterday's printed price sheet on your desk. It can help when the desk clerk is temporarily unavailable, but it must be clearly labeled as yesterday's sheet.

> Key mental model: cache fallback is useful only when the report admits it used cached evidence.

Financial cache code must be more honest than clever.

## 🌍 Why This Matters

APIs fail. Networks time out. Providers rate-limit. A cache can make educational tools more stable, but stale market data can mislead readers if it is not labeled and bounded.

| Situation | Cache Decision | Reason |
|---|---|---|
| Provider timeout | Use fresh-enough cache | Temporary boundary failure |
| Invalid symbol | Do not use cache | Permanent input problem |
| Malformed provider JSON | Do not silently use cache | Provider contract may have changed |
| Rate limit | Use cache if allowed | Respect provider rules |
| Cache too old | Fail clearly | Avoid pretending stale data is current |

## 📚 Concept Walkthrough

A cache record should include enough metadata to judge it later.

| Cache Field | Purpose |
|---|---|
| `symbol` | Ensures the cache matches the request |
| `payload` | Stores minimized provider data |
| `stored_at` | Allows freshness calculation |
| `source` | Labels whether report used fresh or cached data |

## 💻 Code Example

```python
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
```

## ⚠️ Common Mistakes

| Mistake | Why It Is Risky | Better Habit |
|---|---|---|
| Cache without timestamp | Freshness cannot be judged | Store UTC `stored_at` |
| Cache raw secrets | Sensitive data leaks to disk | Store only minimized payloads |
| Fallback on validation errors | Bad data remains hidden | Fallback only on temporary failures |
| Reporting cached data as fresh | Misleads readers | Label the source |
| Infinite retries | Hammers providers | Bound attempts and respect limits |

## 💡 Reminder

A cache is not a truth machine; it is a labeled fallback with an expiration date.

## 🧼 Clean-Code Lens

- Keep cache read/write functions separate from provider fetching.
- Store only the fields the program needs.
- Use UTC timestamps for cache age checks.
- Return a source label such as `fresh` or `cache`.
- Keep retry decisions explicit and small.

## 🧪 Practice Tasks

1. Add a `max_cache_entries` cleanup function.
2. Add a test that stale cache records are rejected.
3. Store the provider name in the cache record.
4. Add a source label to a report dictionary.
5. Write a table explaining which errors may use cache fallback.

## ✅ Knowledge Check

1. Why must cached market data include a timestamp?
2. Why should validation errors not automatically use cache fallback?
3. What does a `source` label communicate to the report reader?
4. Why should cached payloads be minimized?
5. What failure type is safe to treat as temporary in this lesson?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: staleness, temporary timeout, source label, minimized cache
  WATCH: invalid data must fail clearly
END

PRACTICE
BEGIN
  ADD: stale-cache test, provider field, report source label
  LIMIT: cache size and fallback conditions
END
```

## 🔗 Resources

- [Official Python `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)
- [Official Python `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [SEC EDGAR fair access guidance](https://www.sec.gov/os/accessing-edgar-data)

## 🧭 Takeaways

- Cache fallback can improve reliability only when freshness is bounded.
- Financial reports must label cached evidence honestly.
- Permanent validation failures should stay visible.
