# Rate Limits and Abuse-Resistant Endpoints

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain rate limiting in plain language.
- Implement a small fixed-window limiter with `time.monotonic()`.
- Return `429 Too Many Requests` with useful headers.
- Understand why identifiers and storage choices matter.
- Design limits that reduce abuse without breaking normal users.

## 🧠 Layman Explanation

A rate limit is like a ticket booth saying, "You can ask for this many tickets during this time window." It does not prove a person is good or bad. It simply prevents one caller from taking all the attention at once.

> Key mental model: rate limits are guardrails for shared capacity, not a replacement for authentication or authorization.

When an endpoint becomes popular, accidental loops, scrapers, broken clients, and attackers can all create too many requests. A rate limit gives the service a controlled way to say "slow down."

## 🌍 Why This Matters

High-read endpoints can be expensive even when each request looks harmless. A public search endpoint, catalog endpoint, or report endpoint may trigger database reads, JSON serialization, cache work, logging, and network traffic.

Rate limits help protect availability. They also need care. If the identifier is too broad, many users may be blocked together. If it is too narrow, abusive clients may bypass the limit. If headers reveal too much, attackers may tune their behavior more easily.

## 📚 Concept Walkthrough

| Concept | Meaning | Practical Concern |
|---|---|---|
| Limit | Maximum allowed requests. | "60 requests per minute." |
| Window | Period used for counting requests. | Fixed minute, sliding window, or token bucket. |
| Identifier | Who or what is counted. | User ID, API key, IP address, or session. |
| `429` | HTTP status for too many requests. | Tell clients to slow down. |
| Retry hint | When the client may try again. | `Retry-After` header. |
| Shared storage | Where counters live across processes. | Local memory works only for one process. |

This lesson uses a fixed-window limiter because it is easy to understand. Production systems often use a token bucket or sliding-window algorithm backed by shared infrastructure.

## 💻 Code Example

This limiter is deterministic, small, and testable. It uses `time.monotonic()` so wall-clock changes do not move windows backward.

```python
from dataclasses import dataclass
from http import HTTPStatus
from threading import Lock
from time import monotonic


@dataclass(frozen=True)
class LimitDecision:
    allowed: bool
    remaining: int
    retry_after_seconds: int


@dataclass
class Counter:
    count: int
    window_started_at: float


class FixedWindowRateLimiter:
    def __init__(self, limit: int, window_seconds: int) -> None:
        if limit <= 0:
            raise ValueError("limit must be positive")
        if window_seconds <= 0:
            raise ValueError("window_seconds must be positive")

        self._limit = limit
        self._window_seconds = window_seconds
        self._counters: dict[str, Counter] = {}
        self._lock = Lock()

    def check(self, identifier: str) -> LimitDecision:
        if not identifier:
            raise ValueError("identifier is required")

        now = monotonic()

        with self._lock:
            counter = self._counters.get(identifier)
            if counter is None or now - counter.window_started_at >= self._window_seconds:
                self._counters[identifier] = Counter(count=1, window_started_at=now)
                return LimitDecision(
                    allowed=True,
                    remaining=self._limit - 1,
                    retry_after_seconds=0,
                )

            if counter.count >= self._limit:
                retry_after = int(self._window_seconds - (now - counter.window_started_at))
                return LimitDecision(
                    allowed=False,
                    remaining=0,
                    retry_after_seconds=max(1, retry_after),
                )

            counter.count += 1
            return LimitDecision(
                allowed=True,
                remaining=self._limit - counter.count,
                retry_after_seconds=0,
            )


def rate_limit_response(decision: LimitDecision) -> tuple[HTTPStatus, dict[str, str]]:
    headers = {"X-RateLimit-Remaining": str(decision.remaining)}
    if decision.allowed:
        return HTTPStatus.OK, headers

    headers["Retry-After"] = str(decision.retry_after_seconds)
    return HTTPStatus.TOO_MANY_REQUESTS, headers


if __name__ == "__main__":
    limiter = FixedWindowRateLimiter(limit=2, window_seconds=60)
    for _ in range(3):
        status, headers = rate_limit_response(limiter.check("client:demo"))
        print(status.value, headers)
```

This local limiter protects one Python process. It does not coordinate limits across multiple deployed processes.

## ⚠️ Common Mistakes

- Treating an IP address as a perfect user identity.
- Letting one shared office, school, or mobile network exhaust a limit for everyone behind it.
- Forgetting to return `429 Too Many Requests`.
- Using wall-clock time for windows and getting strange behavior when the clock changes.
- Keeping unbounded counters forever without cleanup.
- Believing rate limits replace permission checks, CSRF protection, input validation, or abuse monitoring.

## 💡 Reminder

A rate limit should fail predictably and politely: clear status, safe headers, and no leaked internals.

## 🧼 Clean-Code Lens

- Keep rate-limit decisions separate from route handlers.
- Use a clock boundary in tests instead of sleeping.
- Validate identifiers and avoid logging raw secrets or tokens.
- Clean up old counters in long-running processes.
- Document whether the limiter is per user, per API key, per session, or per IP.

## 🧪 Practice Tasks

1. Add a `reset_at` value to the limit decision.
2. Add a cleanup method that removes expired counters.
3. Explain why API keys should not be logged directly as identifiers.
4. Write a policy for a public catalog endpoint: limit, window, and identifier.
5. Compare fixed-window behavior with a smoother token-bucket design in plain language.

## ✅ Knowledge Check

1. What does a rate limit protect?
2. Why is `429 Too Many Requests` useful?
3. Why is `time.monotonic()` safer than wall-clock time for windows?
4. What is risky about IP-based limits?
5. Why does a local in-memory limiter not fully work across multiple production processes?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: reset time, cleanup, hashed identifier, public endpoint policy, burst behavior
  WATCH: token logging, shared IPs, multi-process deployment
END

KNOWLEDGE CHECK
BEGIN
  USE: capacity, slow down signal, clock stability, shared networks, shared storage need
END
```

## 🔗 Resources

- [Official Python `time.monotonic()` documentation](https://docs.python.org/3.14/library/time.html#time.monotonic)
- [Official Python `threading.Lock` documentation](https://docs.python.org/3.14/library/threading.html#lock-objects)
- [Official Python `http.HTTPStatus` documentation](https://docs.python.org/3.14/library/http.html#http.HTTPStatus)
- [OWASP API Security Top 10](https://owasp.org/API-Security/editions/2023/en/0x00-header/)

## 🧭 Takeaways

- Rate limits protect shared capacity and reduce abusive traffic.
- Limit identifiers are security and fairness decisions.
- `429` and `Retry-After` give clients a clear slowdown signal.
- Local in-memory limits are useful for learning but limited in production.
