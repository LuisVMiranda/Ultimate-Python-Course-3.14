# Rate Limits, Backoff, and Measurement

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain how rate limits affect client design.
- Use local fake responses to practice retry and backoff decisions.
- Measure work avoided by caching and batching without live services.
- Avoid retry patterns that amplify outages.

## 🧠 Layman Explanation

A rate limit is like a store allowing only a certain number of customers through the door each minute. If everyone keeps pushing on the door when it closes, the crowd gets worse. A good client waits, reduces duplicate work, and retries only when retrying makes sense.

> Key mental model: optimized clients are polite clients; they avoid unnecessary requests before they retry failed ones.

## 🌍 Why This Matters

API clients in real jobs must handle timeouts, quotas, overload, and partial failures. Caching and batching help because they reduce request volume. Backoff helps because it spreads retry attempts over time. Measurement keeps the team honest about whether the design is actually reducing work.

| Concern | Bad Habit | Professional Habit |
|---|---|---|
| Rate limit | Retry immediately forever. | Use bounded retries and backoff. |
| Timeout | Wait indefinitely. | Set a timeout budget. |
| Metrics | Claim "faster" by feeling. | Count calls, retries, hits, misses, and elapsed time. |
| Privacy | Log full URLs with tokens. | Log safe route names or public IDs only. |

## 📚 Concept Walkthrough

This lesson does not call a live API. Instead, it models response status locally so the learner can practice decisions safely. A retry policy should usually answer:

- Which errors are retryable?
- How many attempts are allowed?
- How long should each backoff wait be?
- What total timeout budget applies?
- What metric shows whether the retry policy helped or hurt?

For teaching and tests, the code returns planned wait durations instead of sleeping. That makes behavior deterministic and avoids slow examples.

## 💻 Code Example: Retry Plan Without Sleeping

```python
from __future__ import annotations

from dataclasses import dataclass


RETRYABLE_STATUSES = {429, 500, 502, 503, 504}


@dataclass(frozen=True)
class RetryDecision:
    should_retry: bool
    delay_seconds: float
    reason: str


def backoff_delay(attempt: int, base_seconds: float = 0.25, maximum_seconds: float = 4.0) -> float:
    if attempt < 1:
        raise ValueError("attempt must start at 1")
    return min(maximum_seconds, base_seconds * (2 ** (attempt - 1)))


def decide_retry(status_code: int, attempt: int, max_attempts: int) -> RetryDecision:
    if attempt >= max_attempts:
        return RetryDecision(False, 0.0, "attempt budget exhausted")
    if status_code not in RETRYABLE_STATUSES:
        return RetryDecision(False, 0.0, "status is not retryable")
    return RetryDecision(True, backoff_delay(attempt), "retryable status")


def plan_request(statuses: list[int], max_attempts: int) -> list[RetryDecision]:
    decisions: list[RetryDecision] = []
    for attempt, status in enumerate(statuses, start=1):
        decision = decide_retry(status, attempt, max_attempts)
        decisions.append(decision)
        if not decision.should_retry:
            break
    return decisions


def main() -> None:
    for decision in plan_request([429, 503, 200], max_attempts=4):
        print(decision)


if __name__ == "__main__":
    main()
```

Real clients would sleep or schedule a retry based on the returned delay. This teaching version keeps the policy visible and testable.

## ⚠️ Common Mistakes

- Retrying every error, including validation errors that will never succeed.
- Retrying without a maximum attempt count.
- Sleeping inside tests instead of testing the planned delay.
- Treating caching as a substitute for timeouts and error handling.
- Logging full URLs, request bodies, or tokens while debugging rate limits.

## 💡 Reminder

Before adding retries, reduce unnecessary requests with caching, batching, and input validation.

## 🧼 Clean-Code Lens

- Keep retry decisions pure and easy to test.
- Make retryable statuses explicit.
- Put attempt limits in one place.
- Record metrics for attempts and retries.
- Keep logs privacy-safe and useful for diagnosis.

## 🧪 Practice Tasks

1. Add jitter as a returned value, but keep tests deterministic by injecting it.
2. Add a rule that never retries status `401` or `403`.
3. Add metrics that count total attempts and retryable failures.
4. Explain how batching can reduce the chance of hitting a rate limit.
5. Write a test plan for exhausting the attempt budget.

## ✅ Knowledge Check

1. What is a rate limit?
2. Why is immediate infinite retry dangerous?
3. Why should retry decisions be testable without sleeping?
4. Which kinds of status codes are usually not fixed by retrying?
5. Which metrics help evaluate a retry policy?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: quota, overload, deterministic delay, authorization and validation errors, attempts retries elapsed
  WATCH: retries can make incidents worse
END

PRACTICE
BEGIN
  ADD: jitter injection, 401 403 stop, metrics
  VERIFY: max_attempts path, batching reduces calls
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `time`](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 documentation: `urllib.request`](https://docs.python.org/3.14/library/urllib.request.html)
- [Official Python 3.14 documentation: `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [Google Cloud: Retry strategy](https://cloud.google.com/storage/docs/retry-strategy)

## 🧭 Takeaways

- Rate limits should shape client behavior before production traffic exists.
- Backoff must be bounded and measured.
- Caching and batching reduce pressure; retries should handle remaining transient failures carefully.
