# Testing Performance, Caching, and Rate Limits

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test cache hit and miss behavior.
- Test TTL expiration without real sleeping.
- Test rate-limit windows with a fake clock.
- Write performance assertions carefully.
- Separate deterministic correctness tests from noisy timing checks.

## 🧠 Layman Explanation

Testing performance features is like testing a thermostat. You do not wait all winter to see whether the heat turns on. You control the conditions, move the temperature in a predictable way, and check that the system reacts.

> Key mental model: time-based behavior should be tested with controllable time whenever possible.

Real clocks and real sleep make tests slow and flaky. A fake clock lets you prove cache expiration and rate-limit reset behavior immediately.

## 🌍 Why This Matters

Caching and rate limits are easy to test badly. A cache test that only checks the returned value may miss whether the expensive function ran once or ten times. A rate-limit test that uses `sleep()` may pass locally and fail in CI. A performance test with a hard millisecond threshold may fail because another process on the machine was busy.

Professional tests focus on contracts: hit/miss count, expiration, invalidation, response status, headers, and whether expensive work was avoided.

## 📚 Concept Walkthrough

| Test Target | Useful Assertion | Risky Assertion |
|---|---|---|
| Cache hit | Factory called once for repeated key. | Exact nanosecond speedup. |
| Cache expiration | Value refreshes after fake time advances. | `sleep(31)` in every test. |
| Invalidation | Removed prefix forces rebuild. | Manual inspection of private dict only. |
| Rate limit | Third request returns `429`. | Real traffic burst against a live server. |
| Performance budget | Local smoke threshold for obvious regressions. | Treating local timing as production capacity. |

You can still measure elapsed time, but correctness tests should not depend on exact timing.

## 💻 Code Example

This example uses an injectable fake clock so cache and rate-limit behavior can be tested instantly.

```python
from dataclasses import dataclass
from http import HTTPStatus
import unittest


class FakeClock:
    def __init__(self) -> None:
        self._now = 0.0

    def now(self) -> float:
        return self._now

    def advance(self, seconds: float) -> None:
        if seconds < 0:
            raise ValueError("seconds must not be negative")
        self._now += seconds


@dataclass
class CacheEntry:
    value: str
    expires_at: float


class TestableCache:
    def __init__(self, ttl_seconds: float, clock: FakeClock) -> None:
        self._ttl_seconds = ttl_seconds
        self._clock = clock
        self._entries: dict[str, CacheEntry] = {}

    def get_or_set(self, key: str, factory) -> str:
        entry = self._entries.get(key)
        now = self._clock.now()
        if entry is not None and entry.expires_at > now:
            return entry.value

        value = factory()
        self._entries[key] = CacheEntry(
            value=value,
            expires_at=now + self._ttl_seconds,
        )
        return value


class SmallLimiter:
    def __init__(self, limit: int, window_seconds: float, clock: FakeClock) -> None:
        self._limit = limit
        self._window_seconds = window_seconds
        self._clock = clock
        self._counts: dict[str, tuple[int, float]] = {}

    def status_for(self, identifier: str) -> HTTPStatus:
        now = self._clock.now()
        count, started_at = self._counts.get(identifier, (0, now))

        if now - started_at >= self._window_seconds:
            count = 0
            started_at = now

        if count >= self._limit:
            return HTTPStatus.TOO_MANY_REQUESTS

        self._counts[identifier] = (count + 1, started_at)
        return HTTPStatus.OK


class CacheAndRateLimitTests(unittest.TestCase):
    def test_cache_reuses_value_before_ttl_expires(self) -> None:
        clock = FakeClock()
        cache = TestableCache(ttl_seconds=10, clock=clock)
        calls = 0

        def factory() -> str:
            nonlocal calls
            calls += 1
            return "catalog-v1"

        self.assertEqual(cache.get_or_set("catalog", factory), "catalog-v1")
        self.assertEqual(cache.get_or_set("catalog", factory), "catalog-v1")
        self.assertEqual(calls, 1)

    def test_cache_refreshes_after_ttl_expires(self) -> None:
        clock = FakeClock()
        cache = TestableCache(ttl_seconds=10, clock=clock)
        version = 0

        def factory() -> str:
            nonlocal version
            version += 1
            return f"catalog-v{version}"

        self.assertEqual(cache.get_or_set("catalog", factory), "catalog-v1")
        clock.advance(11)
        self.assertEqual(cache.get_or_set("catalog", factory), "catalog-v2")

    def test_rate_limit_resets_after_window(self) -> None:
        clock = FakeClock()
        limiter = SmallLimiter(limit=2, window_seconds=60, clock=clock)

        self.assertEqual(limiter.status_for("client"), HTTPStatus.OK)
        self.assertEqual(limiter.status_for("client"), HTTPStatus.OK)
        self.assertEqual(limiter.status_for("client"), HTTPStatus.TOO_MANY_REQUESTS)

        clock.advance(61)
        self.assertEqual(limiter.status_for("client"), HTTPStatus.OK)


if __name__ == "__main__":
    unittest.main()
```

The tests check behavior, not exact speed. A separate local timing smoke test can still exist, but it should be treated as a signal rather than absolute proof.

## ⚠️ Common Mistakes

- Using real `sleep()` calls for every TTL or window test.
- Testing only response values while ignoring whether expensive work was repeated.
- Setting exact timing thresholds that fail randomly on slower machines.
- Testing cache internals so tightly that refactoring becomes painful.
- Forgetting edge cases: expired entries, different keys, invalidation, and rate-limit reset.

## 💡 Reminder

Make time controllable in tests. It turns slow, flaky checks into fast, reliable checks.

## 🧼 Clean-Code Lens

- Inject clock functions or clock objects into time-based code.
- Assert observable behavior before private implementation details.
- Keep performance smoke tests separate from correctness tests.
- Use small fixtures that explain the scenario.
- Test safety behavior: private responses are not cached publicly, and limited clients receive `429`.

## 🧪 Practice Tasks

1. Add a test proving different cache keys call the factory separately.
2. Add an invalidation method and test that it forces a rebuild.
3. Add a test that two different clients have separate rate-limit counters.
4. Write one performance smoke test that allows a generous local threshold.
5. Explain why CI timing tests need more tolerance than functional tests.

## ✅ Knowledge Check

1. Why is a fake clock useful?
2. What should a cache hit test prove?
3. Why are exact millisecond assertions risky?
4. What should a rate-limit reset test prove?
5. Why should performance smoke tests be separate from correctness tests?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: separate keys, invalidation, client isolation, generous threshold
  WATCH: real sleep, exact timing, private implementation coupling
END

KNOWLEDGE CHECK
BEGIN
  USE: controllable time, factory call count, noisy machines, window reset, different confidence level
END
```

## 🔗 Resources

- [Official Python `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python `time` documentation](https://docs.python.org/3.14/library/time.html)
- [Official Python `http.HTTPStatus` documentation](https://docs.python.org/3.14/library/http.html#http.HTTPStatus)

## 🧭 Takeaways

- Time-based behavior should be deterministic in tests.
- Cache tests should prove work was avoided, not only that values match.
- Rate-limit tests should cover allowed, blocked, and reset states.
- Timing smoke tests are useful, but they are not production load tests.
