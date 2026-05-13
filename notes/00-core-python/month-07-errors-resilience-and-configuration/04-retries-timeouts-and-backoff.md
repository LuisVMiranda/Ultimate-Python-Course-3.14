# 04 - Retries, Timeouts, and Backoff

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain timeouts, retries, and backoff in everyday language.
- Distinguish a per-attempt timeout from a total retry budget.
- Decide which failures are safe to retry and which must stop immediately.
- Implement a bounded retry loop with capped delay and optional jitter.
- Test retry behavior locally without real waiting or live network calls.

## 🧠 Layman Explanation

A timeout is a deadline for one attempt.

A retry is permission to try again after a temporary problem.

Backoff is the pause between tries so the program does not rush back into the same failure.

A retry budget is the larger limit around the whole operation. It answers a different question: "How long are we willing to keep spending time on this task before we stop and report the problem?"

> Mental model: resilient code is patient for a while, but never forever.

## 🌍 Why This Matters

Networked and service-like programs fail in ordinary ways:

- Wi-Fi drops for a moment.
- A service is restarting.
- The server is overloaded and returns `503 Service Unavailable`.
- The client waits too long and should stop.
- A rate limit asks the client to slow down.
- A bug, wrong token, or wrong URL makes the request fail every time.

Without a timeout, one attempt can hang.

Without a retry limit, one task can consume the whole program.

Without a retry policy, beginners often retry everything, including failures that will never improve with another attempt.

That is how a small bug becomes a noisy outage.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Per-attempt timeout | Maximum wait for one try | Prevent a single request from hanging forever |
| Retry | Another try after a temporary failure | Recover from a brief outage |
| Backoff | Delay between attempts | Reduce pressure on the service |
| Retry budget | Maximum tries and total elapsed time | Keep one job from taking over the process |
| Jitter | Small random variation in delay | Prevent many clients from retrying at the same instant |
| Transient failure | Problem likely to pass | `429`, `500`, `502`, `503`, `504`, timeout |
| Permanent failure | Problem unlikely to pass soon | `401`, `403`, `404`, invalid host, bad config |
| Idempotent operation | Safe to repeat without changing the result again | Read-only fetch, safe status check |

Start with read-only work. Retrying writes, payment submission, email sends, or account changes needs stronger duplicate-protection design such as idempotency keys or server-side de-duplication.

## ⏱️ Timeout Scope Versus Total Budget

Beginners often treat "timeout" and "retry policy" as the same thing. They are related, but they protect different boundaries.

| Question | Per-Attempt Timeout Answers | Total Retry Budget Answers |
|---|---|---|
| What is being limited? | One request | The whole operation |
| What risk is reduced? | Endless waiting on one try | Endless looping across many tries |
| Typical unit | Seconds | Attempts plus seconds |
| Example | `timeout=2.0` | `max_attempts=3`, `max_elapsed=8.0` |

> Professional habit: every retry loop needs both a deadline for each try and a budget for the full recovery effort.

If each request can wait 10 seconds and the program retries 5 times, the user may end up waiting much longer than expected. That may be fine for a background job but not for a command-line tool or a user-facing status check. The budget belongs to the product decision, not only to the network code.

## 🧭 Professional Retry Policy Before Code

A retry loop should start from a written policy, not from `while True`.

| Policy Question | Conservative Beginner Answer | Why It Matters |
|---|---|---|
| What operation is being retried? | A read-only fetch | Safer than retrying writes |
| Which failures are temporary? | Timeout, connection issue, `429`, `500`, `502`, `503`, `504` | These may improve shortly |
| Which failures stop immediately? | `401`, `403`, `404`, invalid host, invalid config | Another try will not fix them |
| How many attempts are allowed? | Usually 2-4 | Prevents runaway loops |
| How much total time is allowed? | A small explicit budget | Protects user experience and job scheduling |
| What evidence is safe to log? | Attempt number, delay, broad category, final outcome | Avoids leaking tokens or private URLs |

> A retry policy is a promise to the service and to the user: the program will try again only when it is reasonable, bounded, and observable.

For this month, the capstone fetcher should retry only safe read requests, require timeouts, cap both attempts and delays, and report failure clearly without exposing secrets.

## 💻 Code Example: Classify Retryable HTTP Statuses

```python
TRANSIENT_STATUS_CODES = {429, 500, 502, 503, 504}


def should_retry_status(status_code: int) -> bool:
    return status_code in TRANSIENT_STATUS_CODES
```

This function is tiny on purpose. A clean retry design keeps policy decisions easy to test and easy to change.

## 🌐 Realistic Example: One Safe Network Attempt

Keep "one attempt" separate from "retry policy." That boundary makes debugging and testing much easier.

```python
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class FetchError(Exception):
    """Raised when a URL cannot be fetched successfully."""


class TransientFetchError(FetchError):
    """Raised when a fetch might succeed if tried again."""


def fetch_text_once(url: str, timeout_seconds: float) -> str:
    request = Request(url, headers={"Accept": "application/json"})

    try:
        with urlopen(request, timeout=timeout_seconds) as response:
            body = response.read()
    except HTTPError as error:
        if should_retry_status(error.code):
            raise TransientFetchError(f"Temporary HTTP failure: {error.code}") from error
        raise FetchError(f"HTTP request failed with status {error.code}") from error
    except URLError as error:
        raise TransientFetchError("Network request failed before a response was available") from error

    return body.decode("utf-8")
```

This function does not validate the URL, choose delays, or sleep. Those are separate jobs.

Notice what it also avoids:

- It does not print the full URL.
- It does not log tokens or headers.
- It does not catch every exception.
- It does not retry inside the single-attempt function.

That separation is what turns failure handling into normal code instead of tangled emergency code.

## 📦 Retry Policy Object

```python
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RetryPolicy:
    max_attempts: int = 3
    per_attempt_timeout_seconds: float = 2.0
    base_delay_seconds: float = 0.25
    max_delay_seconds: float = 2.0
    max_elapsed_seconds: float = 6.0
    jitter_ratio: float = 0.0

    def validate(self) -> None:
        if self.max_attempts < 1:
            raise ValueError("max_attempts must be at least 1")
        if self.per_attempt_timeout_seconds <= 0:
            raise ValueError("per_attempt_timeout_seconds must be positive")
        if self.base_delay_seconds < 0:
            raise ValueError("base_delay_seconds cannot be negative")
        if self.max_delay_seconds < self.base_delay_seconds:
            raise ValueError("max_delay_seconds must be at least base_delay_seconds")
        if self.max_elapsed_seconds <= 0:
            raise ValueError("max_elapsed_seconds must be positive")
        if not 0.0 <= self.jitter_ratio <= 1.0:
            raise ValueError("jitter_ratio must stay between 0.0 and 1.0")
```

This data object keeps the policy explicit. A reviewer can now ask concrete questions:

- Is the timeout too long for a CLI tool?
- Is the retry count too aggressive for a public API?
- Is the total budget aligned with the user's wait tolerance?

That is much easier than reading magic numbers scattered across the code.

## 🔁 Backoff Helper With Optional Jitter

```python
from collections.abc import Callable


def compute_backoff_delay(
    policy: RetryPolicy,
    attempt: int,
    *,
    random_fraction: Callable[[], float] = lambda: 0.0,
) -> float:
    uncapped_delay = policy.base_delay_seconds * (2 ** (attempt - 1))
    capped_delay = min(uncapped_delay, policy.max_delay_seconds)
    jitter = capped_delay * policy.jitter_ratio * random_fraction()
    return min(capped_delay + jitter, policy.max_delay_seconds)
```

This helper uses capped exponential backoff:

- attempt 1 waits `base_delay_seconds`
- attempt 2 waits about double
- later attempts stop growing at `max_delay_seconds`

Jitter matters when many clients fail together. Without it, they may all retry in the same rhythm and create another traffic spike. For local beginner projects, a `jitter_ratio` of `0.0` is acceptable. For shared services, even a small jitter can reduce synchronized retries.

## 🛰️ Bounded Retry Loop With Elapsed-Time Budget

```python
from collections.abc import Callable
import logging
from time import monotonic, sleep


def retry_fetch(
    fetch_once: Callable[[float], str],
    policy: RetryPolicy,
    *,
    sleeper: Callable[[float], None] = sleep,
    monotonic_clock: Callable[[], float] = monotonic,
    random_fraction: Callable[[], float] = lambda: 0.0,
    logger: logging.Logger | None = None,
) -> str:
    policy.validate()
    started_at = monotonic_clock()
    last_error: TransientFetchError | None = None

    for attempt in range(1, policy.max_attempts + 1):
        try:
            return fetch_once(policy.per_attempt_timeout_seconds)
        except TransientFetchError as error:
            last_error = error
            elapsed = monotonic_clock() - started_at

            if logger is not None:
                logger.info(
                    "temporary fetch failure on attempt %s after %.2fs",
                    attempt,
                    elapsed,
                )

            if attempt == policy.max_attempts or elapsed >= policy.max_elapsed_seconds:
                break

            delay = compute_backoff_delay(
                policy,
                attempt,
                random_fraction=random_fraction,
            )
            remaining_budget = policy.max_elapsed_seconds - elapsed
            sleeper(min(delay, remaining_budget))

    raise TransientFetchError("Request failed after the retry budget was exhausted") from last_error
```

This loop keeps several boundaries honest:

- It retries only `TransientFetchError`.
- It gives each attempt its own timeout.
- It stops after a maximum number of attempts.
- It stops when the total elapsed budget is gone.
- It logs safe operational evidence without logging secrets.

The `monotonic_clock` dependency is important. `time.monotonic()` moves forward reliably for elapsed-time measurement. That is better than wall-clock time for retry budgets because user clock changes or time synchronization should not suddenly add or remove time from the budget.

## 🧪 Test Retry Behavior Without Sleeping

Reliable retry code should be testable without the internet and without real waiting.

```python
import unittest


class RetryFetchTests(unittest.TestCase):
    def test_retries_transient_error_then_succeeds(self) -> None:
        attempts = 0
        recorded_delays: list[float] = []

        def fake_fetch(timeout_seconds: float) -> str:
            nonlocal attempts
            attempts += 1
            if attempts == 1:
                raise TransientFetchError("temporary failure")
            return f"fresh data after timeout {timeout_seconds}"

        result = retry_fetch(
            fake_fetch,
            RetryPolicy(
                max_attempts=3,
                per_attempt_timeout_seconds=1.5,
                base_delay_seconds=0.5,
            ),
            sleeper=recorded_delays.append,
        )

        self.assertEqual(result, "fresh data after timeout 1.5")
        self.assertEqual(attempts, 2)
        self.assertEqual(recorded_delays, [0.5])

    def test_does_not_retry_permanent_error(self) -> None:
        attempts = 0

        def fake_fetch(timeout_seconds: float) -> str:
            nonlocal attempts
            attempts += 1
            raise FetchError("HTTP request failed with status 401")

        with self.assertRaises(FetchError):
            retry_fetch(
                fake_fetch,
                RetryPolicy(max_attempts=3),
                sleeper=lambda delay: None,
            )

        self.assertEqual(attempts, 1)

    def test_stops_when_total_budget_is_spent(self) -> None:
        attempts = 0
        recorded_delays: list[float] = []
        clock_values = iter([100.0, 100.6])

        def fake_fetch(timeout_seconds: float) -> str:
            nonlocal attempts
            attempts += 1
            raise TransientFetchError("temporary failure")

        with self.assertRaises(TransientFetchError):
            retry_fetch(
                fake_fetch,
                RetryPolicy(max_attempts=3, max_elapsed_seconds=0.5),
                sleeper=recorded_delays.append,
                monotonic_clock=lambda: next(clock_values),
            )

        self.assertEqual(attempts, 1)
        self.assertEqual(recorded_delays, [])
```

These tests check behavior rather than implementation trivia:

- temporary failure can be retried
- permanent failure stops immediately
- the total retry budget can block further retries even when attempts remain

That last case is professionally important. "Three attempts" is not enough information by itself. A user also cares how long the whole operation may keep them waiting.

## 🚦 Rate Limits and `Retry-After`

HTTP `429 Too Many Requests` means the client is asking too often. Some services include a `Retry-After` header that suggests how long to wait.

For beginner-safe code, keep the rule simple:

1. Use `429` retries only for read-only operations.
2. Respect a small maximum delay cap.
3. Keep the normal attempt and elapsed-time budget.
4. Record a safe category such as `rate_limited`, not the full URL.

```python
def choose_delay_seconds(default_delay: float, retry_after: str | None, max_delay: float) -> float:
    if retry_after is None:
        return min(default_delay, max_delay)

    try:
        requested_delay = float(retry_after)
    except ValueError:
        return min(default_delay, max_delay)

    if requested_delay < 0:
        return min(default_delay, max_delay)

    return min(requested_delay, max_delay)
```

This helper accepts only numeric-second values. Real HTTP clients may also support date-based `Retry-After` forms, but the core lesson is the policy: respect service pressure, cap the wait, and keep behavior predictable in tests.

## ⚖️ Retry Decision Table

| Situation | Retry? | Why |
|---|---:|---|
| Timeout on read-only request | Usually | The service may answer next time |
| HTTP `503` | Usually | Temporary unavailability is common |
| HTTP `429` | Maybe | Respect the service's rate-limit rules |
| HTTP `401` | No | Wrong token or permission will not improve |
| HTTP `404` | Usually no | The resource probably does not exist |
| Payment submission | Not blindly | A duplicate request may move money twice |
| Email send | Not blindly | Duplicate email is still a user-visible failure |
| Cache refresh in a background job | Maybe | Safe only if the stale state is labeled clearly |

Retrying is a business decision, not just a technical trick.

## 📋 Retry Review Checklist

Before adding retries to a program, review this checklist:

| Check | Why It Matters |
|---|---|
| Per-attempt timeout is required | Prevents endless waiting before retries even begin |
| Attempts are bounded | Prevents runaway loops |
| Total elapsed budget is bounded | Protects user time and scheduler fairness |
| Operation is safe to repeat | Prevents duplicate payments, emails, orders, or account changes |
| Failures are classified narrowly | Avoids hiding auth, config, and programming bugs |
| Logs are sanitized | Prevents leaking tokens, private URLs, or payloads |
| Tests use fakes | Keeps verification fast, deterministic, and local |
| Final failure is clear | Helps the user decide whether to retry later or fix configuration |

In professional systems, retry policy is often reviewed with support, operations, security, and product teams because it affects service load and user trust.

## 🔐 Safety and Reliability Lens

Retries touch correctness, security, and performance at the same time:

- Always set a timeout.
- Limit attempts and total elapsed time.
- Avoid retrying unsafe writes unless the API supports idempotency keys.
- Do not log authorization headers, session tokens, or raw private URLs.
- Cap delay growth so a retry loop does not stall a worker forever.
- Add small jitter when many clients may retry together.
- Test retry behavior with fake functions, not live services.
- Keep final error messages useful without printing sensitive request details.
- Remember that a write may have succeeded on the server even if the client timed out waiting for the response.

### Debugging a Retry Problem

When retry behavior feels wrong, investigate in layers:

1. Confirm the single-attempt function raises `TransientFetchError` only for temporary failures.
2. Confirm permanent failures such as `401`, `403`, `404`, invalid hosts, and bad configuration are not retried.
3. Confirm the per-attempt timeout matches the user's tolerance.
4. Confirm the total retry budget matches the product's expectation for waiting.
5. Confirm the backoff helper returns the intended delays and caps.
6. Confirm logs contain attempt numbers and categories, not secrets or full URLs.
7. Confirm tests use fake fetch functions, fake sleep functions, and fake elapsed-time sources.

Avoid debugging against a live service first. Live services add proxies, rate limits, real credentials, DNS behavior, and timing noise that make beginner debugging harder.

## ⚠️ Common Mistakes

- Making network calls with no timeout.
- Retrying forever.
- Using only an attempt limit and forgetting the total elapsed budget.
- Retrying authentication or permission failures.
- Retrying write operations that may already have succeeded.
- Sleeping inside tests instead of injecting a fake sleep function.
- Measuring retry budgets with wall-clock time instead of a monotonic clock.
- Logging raw request details that include secrets.
- Treating `429` as permission to retry aggressively.
- Catching every exception and accidentally hiding programming bugs.

## 💡 Reminder

Retries are for temporary failures. They are not a cure for wrong credentials, wrong URLs, or broken program logic.

## 🧼 Clean-Code Lens

- Keep retry policy separate from fetch code.
- Name constants for retryable status codes.
- Put retry settings in a small data object instead of magic numbers.
- Keep attempts, delays, and total budget configurable but bounded.
- Inject dependencies for sleep, elapsed-time measurement, and randomness in tests.
- Let permanent failures pass through immediately.
- Keep side effects at the edge of the program so retry policy stays testable as plain logic.
- Prefer one-attempt functions plus one retry coordinator instead of mixing both jobs.

## 🎓 Design Review: Is This Retry Policy Professional?

Use this rubric during code review:

| Level | Evidence |
|---|---|
| Needs work | Retries forever, catches broad `Exception`, or has no timeout. |
| Developing | Uses a timeout and attempt limit but mixes retry policy with network code. |
| Job-ready | Separates one attempt from retry policy, retries only temporary failures, injects sleep in tests, and sanitizes logs. |
| Strong | Adds a total retry budget, capped backoff, jitter reasoning, and documented duplicate-side-effect boundaries. |

The goal is not complicated machinery. The goal is small code with clear boundaries and evidence that failure paths were designed on purpose.

## 🪪 Practice Tasks

1. Write a `should_retry_status()` function for `429`, `500`, `502`, `503`, and `504`.
2. Sketch a fetch function that requires a timeout argument for one attempt.
3. Write pseudocode for a retry loop with exactly three attempts and a total elapsed-time budget.
4. Explain why `401 Unauthorized` should not usually be retried.
5. List two operations that should not be retried blindly.
6. Add a fake sleep function to a retry test so the test does not pause.
7. Explain why `time.monotonic()` is safer than wall-clock time for a retry budget.
8. Review a log message and remove any token, query string, or private URL detail.
9. Explain how a client timeout during a write could still create a duplicate side effect.
10. Add a `jitter_ratio` setting to a retry policy and explain when it matters.

## ✅ Knowledge Check

1. What problem does a per-attempt timeout prevent?
2. What additional risk does a total retry budget prevent?
3. Why are read-only operations usually safer to retry than writes?
4. What does jitter reduce when many clients fail at once?
5. Why should retry behavior be tested with fake functions instead of live services?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: set of transient codes, membership check
END

TASK 2
BEGIN
  CONSIDER: Request, timeout argument, narrow exceptions, safe message
END

TASK 3
BEGIN
  CONSIDER: loop attempts, track elapsed time, stop on budget or final attempt, final raise
END

TASK 4
BEGIN
  CONSIDER: wrong token, permission issue, retry will not fix
END

TASK 5
BEGIN
  CONSIDER: payments, emails, order creation, account changes
END

TASK 6
BEGIN
  CONSIDER: injected sleeper, recorded delays, no real waiting
END

TASK 7
BEGIN
  CONSIDER: elapsed-time measurement, wall-clock changes, stable forward-only timer
END

TASK 8
BEGIN
  CONSIDER: redact token, remove query string, keep attempt number and category
END

TASK 9
BEGIN
  CONSIDER: server may process request, client may miss response, duplicate prevention
END

TASK 10
BEGIN
  CONSIDER: synchronized retries, shared outage, delay variation
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: endless wait, runaway total wait, duplicate side effects, synchronized retry spikes, deterministic local tests
END
```

## 🔗 Resources

- [Python 3.14 `urllib.request` documentation](https://docs.python.org/3.14/library/urllib.request.html)
- [Python 3.14 `urllib.error` documentation](https://docs.python.org/3.14/library/urllib.error.html)
- [Python 3.14 `time.monotonic()` documentation](https://docs.python.org/3.14/library/time.html#time.monotonic)
- [Python 3.14 `time.sleep()` documentation](https://docs.python.org/3.14/library/time.html#time.sleep)
- [Python 3.14 `logging` documentation](https://docs.python.org/3.14/library/logging.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- A per-attempt timeout and a total retry budget solve different problems.
- Retries should be limited and reserved for likely temporary failures.
- Backoff and jitter reduce pressure on struggling services.
- Unsafe writes need duplicate-prevention design, not blind retries.
- Retry code should be testable without real network calls or real sleeping.
- Small policy objects and narrow exception boundaries make reliability code easier to review.
