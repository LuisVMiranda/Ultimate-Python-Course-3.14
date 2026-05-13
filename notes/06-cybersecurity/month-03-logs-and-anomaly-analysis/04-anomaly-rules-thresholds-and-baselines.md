# 04 - Anomaly Rules, Thresholds, and Baselines

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain anomaly detection in beginner-friendly language.
- Build simple threshold rules for authentication failures.
- Compare current activity with a small baseline.
- Avoid claims that go beyond the evidence.
- Keep anomaly logic deterministic and testable.

## 🧠 Layman Explanation

An anomaly is like seeing the office lights on at 3 a.m. It might be a cleaning crew, a forgotten switch, or a real problem. The unusual pattern is worth checking, but the pattern alone is not the whole story.

> Mental model: an anomaly is a signal for review, not a verdict.

## 🌍 Why This Matters

Defenders often begin with simple rules before using complex security platforms. Examples include "more than five failures for one user," "one source tried many users," or "today's failures are much higher than normal."

Simple rules are valuable when they are visible, documented, and tested. Hidden or constantly changing thresholds create confusion and false confidence.

## 📚 Concept Walkthrough

| Pattern | What It May Suggest | Careful Report Language |
|---|---|---|
| Many failures for one user | Password guessing or user trouble | `user_failure_threshold_exceeded` |
| One source tries many users | Account enumeration or shared proxy | `multi_user_source_needs_review` |
| Failure spike above baseline | Service issue or attack attempt | `failure_spike_needs_review` |
| Success after many failures | Possible credential stuffing or user retry | `success_after_failures_needs_review` |

The goal is not to catch every threat. The goal is to produce a clear, defensible summary for human review.

## 💻 Code Example

```python
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class AuthEvent:
    timestamp: datetime
    event: str
    user: str
    source: str
    reason: str


@dataclass(frozen=True)
class Anomaly:
    rule: str
    subject: str
    count: int
    threshold: int
    message: str


def find_auth_anomalies(
    events: list[AuthEvent],
    *,
    user_failure_threshold: int = 3,
    source_user_threshold: int = 3,
) -> list[Anomaly]:
    failures_by_user: Counter[str] = Counter()
    users_by_source: dict[str, set[str]] = defaultdict(set)

    for event in events:
        if event.event != "login_failed":
            continue
        failures_by_user[event.user] += 1
        users_by_source[event.source].add(event.user)

    anomalies: list[Anomaly] = []
    for user, count in sorted(failures_by_user.items()):
        if count >= user_failure_threshold:
            anomalies.append(
                Anomaly(
                    "user_failure_threshold",
                    user,
                    count,
                    user_failure_threshold,
                    "repeated failures for one account; review before concluding intent",
                )
            )

    for source, users in sorted(users_by_source.items()):
        if len(users) >= source_user_threshold:
            anomalies.append(
                Anomaly(
                    "source_many_users",
                    source,
                    len(users),
                    source_user_threshold,
                    "one source touched many users; could be shared infrastructure or probing",
                )
            )
    return anomalies


events = [
    AuthEvent(datetime(2026, 5, 5, 8, 0, tzinfo=timezone.utc), "login_failed", "ana", "203.0.113.10", "bad_password"),
    AuthEvent(datetime(2026, 5, 5, 8, 1, tzinfo=timezone.utc), "login_failed", "ana", "203.0.113.10", "bad_password"),
    AuthEvent(datetime(2026, 5, 5, 8, 2, tzinfo=timezone.utc), "login_failed", "ana", "203.0.113.10", "bad_password"),
    AuthEvent(datetime(2026, 5, 5, 8, 3, tzinfo=timezone.utc), "login_failed", "bruno", "203.0.113.10", "bad_password"),
    AuthEvent(datetime(2026, 5, 5, 8, 4, tzinfo=timezone.utc), "login_failed", "carla", "203.0.113.10", "bad_password"),
]

for anomaly in find_auth_anomalies(events):
    print(anomaly)
```

This rule set is intentionally simple. A beginner can inspect the thresholds, explain the counts, and write focused tests for edge cases.

## ⚠️ Common Mistakes

- Saying an anomaly is definitely an attack.
- Setting thresholds without writing them in the report.
- Ignoring ordinary explanations such as shared networks or mistyped passwords.
- Counting malformed lines as real failures.
- Making the rules so complicated that learners cannot test them.

## 💡 Reminder

Useful anomaly rules are visible, boring, and explainable.

## 🧼 Clean-Code Lens

- Keep each rule small enough to test.
- Put threshold values in named parameters.
- Return structured findings instead of formatted strings.
- Include the threshold and count in every finding.
- Sort outputs for stable reports.

## 🧪 Practice Tasks

1. Change the user failure threshold to five and predict which findings disappear.
2. Add a `success_after_failures` rule for one user within the event list.
3. Write two harmless explanations for a source that touches many users.
4. Create a table of threshold values your team would tune during review.

## ✅ Knowledge Check

1. Why is an anomaly not the same thing as a confirmed incident?
2. What makes a threshold rule easier to test?
3. Why should the report include both the count and the threshold?
4. What could explain many users from one source besides an attack?
5. Why should malformed lines be excluded from anomaly counts?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: review signal, alternative explanations, human decision
END

CHECK 2
BEGIN
  CONSIDER: named threshold, deterministic input, expected output
END

CHECK 3
BEGIN
  CONSIDER: auditability, analyst context, tuning
END

CHECK 4
BEGIN
  CONSIDER: office NAT, VPN, proxy, training lab
END

CHECK 5
BEGIN
  CONSIDER: evidence quality, parser contract, avoid false counts
END
```

## 🔗 Resources

- [Python 3.14 `collections`](https://docs.python.org/3.14/library/collections.html)
- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `datetime`](https://docs.python.org/3.14/library/datetime.html)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

## 🧭 Takeaways

- Start anomaly analysis with small, visible rules.
- Counts and thresholds should travel together in reports.
- Neutral language protects the learner from overclaiming.
