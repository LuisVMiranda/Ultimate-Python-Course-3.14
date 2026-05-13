# Latency, Capacity, Caching, And Service Limits

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain latency, throughput, capacity, and service limits in practical terms.
- Measure simple inference latency with `time.perf_counter`.
- Use caching only for safe deterministic work.
- Set input limits to protect cost and reliability.
- Write tests for service-limit behavior.

## 🧠 Layman Explanation

Latency is how long one person waits at the counter. Throughput is how many people the counter can serve over time. Capacity is how much traffic the counter can handle before lines become unacceptable.

AI services care about these ideas because model calls can be slow or expensive. A service that is accurate but takes too long, costs too much, or collapses under repeated requests is not production-ready.

> Key mental model: performance is a user experience, reliability, and cost concern.

## 🌍 Why This Matters

AI inference can involve text preprocessing, retrieval, model calls, validation, logging, and sometimes network calls. Each step adds time. Under traffic, slow steps create queues, timeouts, retries, and higher cost.

Performance work should be measured. Guessing which line is slow often wastes time and can introduce unsafe caching or hidden shared state.

## 📚 Concept Walkthrough

| Term | Plain Meaning | AI Service Example |
|---|---|---|
| Latency | Time for one request | 180 ms to classify one ticket |
| Throughput | Requests handled over time | 20 tickets per second |
| Capacity | Practical service limit | 5 workers before queueing grows |
| Timeout | Maximum wait before giving up | Manual queue after model delay |
| Cache | Reuse safe prior result | Normalize known category names |
| Rate limit | Reduce abusive or accidental load | Refuse too many requests per minute |

Caching is not automatically safe. Never cache private raw text broadly, and do not cache model outputs if policy, user permissions, or freshness requirements make reuse unsafe.

## 💻 Code Example

```python
import time
import unittest
from dataclasses import dataclass
from functools import lru_cache


MAX_MESSAGE_LENGTH = 2_000
LATENCY_WARNING_MS = 100


@dataclass(frozen=True)
class TimedPrediction:
    label: str
    latency_ms: int
    warning: str | None


@lru_cache(maxsize=64)
def normalize_label(label: str) -> str:
    allowed = {
        "billing": "billing",
        "refund": "billing",
        "login": "account_access",
        "password": "account_access",
    }
    return allowed.get(label.strip().lower(), "general_support")


def validate_size(message: str) -> None:
    if not message.strip():
        raise ValueError("message_required")
    if len(message) > MAX_MESSAGE_LENGTH:
        raise ValueError("message_too_long")


def classify_with_timing(message: str) -> TimedPrediction:
    validate_size(message)
    start = time.perf_counter()
    lowered = message.lower()
    if "refund" in lowered or "billing" in lowered:
        raw_label = "refund"
    elif "password" in lowered or "login" in lowered:
        raw_label = "login"
    else:
        raw_label = "general"
    label = normalize_label(raw_label)
    latency_ms = round((time.perf_counter() - start) * 1_000)
    warning = "latency_watch" if latency_ms > LATENCY_WARNING_MS else None
    return TimedPrediction(label, latency_ms, warning)


class ServiceLimitTests(unittest.TestCase):
    def test_rejects_empty_message(self) -> None:
        with self.assertRaisesRegex(ValueError, "message_required"):
            classify_with_timing("   ")

    def test_rejects_oversized_message(self) -> None:
        with self.assertRaisesRegex(ValueError, "message_too_long"):
            classify_with_timing("x" * (MAX_MESSAGE_LENGTH + 1))

    def test_classifies_account_access(self) -> None:
        result = classify_with_timing("The customer cannot log in after password reset.")
        self.assertEqual(result.label, "account_access")
        self.assertGreaterEqual(result.latency_ms, 0)


print(classify_with_timing("The customer asks about a billing refund."))
```

The cache only stores normalized labels, not private request text. The tests protect service limits from accidental removal.

## ⚠️ Common Mistakes

- Optimizing before measuring.
- Caching private user messages or permission-sensitive outputs.
- Ignoring input size until cost spikes.
- Retrying slow calls so aggressively that the service becomes slower.
- Treating local laptop timing as a production guarantee.

## 💡 Reminder

Measure first, then optimize the boundary that actually causes user pain or operational risk.

## 🧼 Clean-Code Lens

- Put service limits in named constants.
- Use `perf_counter` for elapsed-time measurement.
- Cache only safe deterministic work.
- Keep tests around size limits and rejection behavior.
- Treat latency warnings as monitoring hints, not proof of failure.

## 🧪 Practice Tasks

1. Add a `MAX_SUBJECT_LENGTH` rule and test it.
2. Add a `timeout_ms` field to the response shape.
3. Add a simple counter for rejected requests by reason.
4. Explain why caching full predictions can be unsafe.
5. Write a README note that distinguishes local demo timing from production capacity.

## ✅ Knowledge Check

1. What is latency?
2. How is throughput different from latency?
3. Why should service limits reject oversized messages?
4. What kind of work is safer to cache?
5. Why should tests cover performance-related limits?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: constant, validation function, unittest assertion
END

TASK 2
BEGIN
  CONSIDER: response dataclass, caller policy, monitoring field
END

TASK 3
BEGIN
  CONSIDER: dictionary counts, reason key, aggregate only
END

TASK 4
BEGIN
  CONSIDER: privacy, permissions, freshness, policy changes
END

TASK 5
BEGIN
  CONSIDER: synthetic workload, local machine, no SLA guarantee
END
```

## 🔗 Resources

- [Python 3.14 documentation: `time`](https://docs.python.org/3.14/library/time.html)
- [Python 3.14 documentation: `functools`](https://docs.python.org/3.14/library/functools.html)
- [Python 3.14 documentation: `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [Google SRE book: Service Level Objectives](https://sre.google/sre-book/service-level-objectives/)

## 🧭 Takeaways

- Latency, throughput, capacity, and limits are part of AI product quality.
- Measure elapsed time with appropriate timing tools.
- Cache only when reuse is safe and explainable.
- Service limits protect reliability, cost, and abuse resistance.
