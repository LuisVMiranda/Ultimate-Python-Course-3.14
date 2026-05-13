# Timeouts, Retries, and Rate-Friendly Pacing

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the difference between a timeout, retry, delay, and rate limit.
- Decide when a retry is reasonable and when it can make a problem worse.
- Build a small retry loop with a maximum attempt count.
- Keep API automation polite and lightweight.

## 🧠 Layman Explanation

If you knock on a door and nobody answers, you should not stand there forever. You might knock again once or twice, but you should not hammer on the door nonstop. API scripts need the same manners: wait a reasonable amount of time, retry only when it makes sense, and slow down between attempts.

> Key mental model: retries are medicine, not food; use a measured dose only for temporary failures.

## 🌍 Why This Matters

Automation jobs often run in loops. A tiny mistake can turn into thousands of requests. That can trigger rate limits, annoy service owners, waste compute, and hide the original failure. Professional scripts use bounded retries and clear pacing.

| Concept | Meaning | Safe Default |
|---|---|---|
| Timeout | Maximum wait for one attempt | Always set one. |
| Retry | Another attempt after a temporary failure | Limit the count. |
| Delay | Pause before the next attempt | Increase gently. |
| Rate limit | Service rule about request volume | Respect it immediately. |

## 📚 Concept Walkthrough

Retry only errors that are likely to be temporary: timeouts, connection interruptions, and service status codes such as `429`, `502`, `503`, or `504`. Do not retry bad configuration forever. A `401` authentication failure, `403` authorization failure, or `404` wrong endpoint usually needs a human fix.

For beginner scripts, a simple list of delays is easier to reason about than a clever retry framework. The example below receives a fetch function and a sleep function so tests can verify behavior instantly.

## 💻 Code Example

```python
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class ApiResult:
    ok: bool
    status: int | None
    body: str = ""
    error: str = ""


RETRYABLE_STATUSES = {429, 502, 503, 504}


def should_retry(result: ApiResult) -> bool:
    if result.status in RETRYABLE_STATUSES:
        return True
    if result.status is None and "timeout" in result.error.lower():
        return True
    return False


def fetch_with_retries(
    fetch_once: Callable[[], ApiResult],
    sleep: Callable[[float], None],
    delays: list[float] | None = None,
) -> ApiResult:
    retry_delays = delays if delays is not None else [0.5, 1.0]

    for attempt_index in range(len(retry_delays) + 1):
        result = fetch_once()
        if result.ok or not should_retry(result):
            return result
        if attempt_index < len(retry_delays):
            sleep(retry_delays[attempt_index])

    return result


if __name__ == "__main__":
    attempts = [
        ApiResult(ok=False, status=503, error="temporary service issue"),
        ApiResult(ok=True, status=200, body='{"records": []}'),
    ]
    slept: list[float] = []

    def fake_fetch() -> ApiResult:
        return attempts.pop(0)

    final = fetch_with_retries(fake_fetch, slept.append, delays=[0.1])
    print(final)
    print({"slept": slept})
```

The code does not sleep during tests unless you pass a real sleep function. This keeps the retry policy measurable instead of hidden.

## ⚠️ Common Mistakes

- Retrying every error, including authentication and permission failures.
- Using an infinite retry loop.
- Retrying instantly with no delay.
- Ignoring `429` responses and continuing as if nothing happened.
- Hiding all failed attempts behind one vague final error.

## 💡 Reminder

Every retry loop needs a stop condition that a reviewer can understand quickly.

## 🧼 Clean-Code Lens

- Keep retry decisions in a named function such as `should_retry()`.
- Pass delay values as configuration.
- Inject `sleep` so tests do not become slow.
- Track enough attempt information for debugging.
- Prefer small, bounded policies before complex retry libraries.

## 🧪 Practice Tasks

1. Add `408` to the retryable statuses and explain why it might be temporary.
2. Change the default delays to three attempts without making the test slow.
3. Add a counter that reports how many attempts were made.
4. Write a case where the code must not retry.

## ✅ Knowledge Check

1. What is the difference between a timeout and a retry?
2. Why is `429` usually handled differently from `404`?
3. Why should retry loops avoid real sleeping in unit tests?
4. What is dangerous about infinite retries?
5. Which errors usually need a human configuration fix?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: bounded wait, repeated attempt, rate limit, wrong endpoint
  WATCH: authentication, authorization, and missing resource are not normal retries
END

PRACTICE
BEGIN
  CONSIDER: RETRYABLE_STATUSES, delays list, injected sleep, attempt count
  WATCH: test speed and clear stop condition
END
```

## 🔗 Resources

- [Official Python 3.14 `time` documentation](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 `urllib.error` documentation](https://docs.python.org/3.14/library/urllib.error.html)
- [Mozilla Developer Network: HTTP response status codes](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status)

## 🧭 Takeaways

- Timeouts prevent one attempt from hanging forever.
- Retries should be bounded, delayed, and limited to temporary failures.
- Polite pacing is part of professional automation.

