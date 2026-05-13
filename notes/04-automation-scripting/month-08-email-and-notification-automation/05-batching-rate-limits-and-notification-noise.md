# Batching, Rate Limits, And Notification Noise

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why notification volume matters.
- Batch related alerts into a smaller number of messages.
- Create simple deduplication keys.
- Add rate-friendly pacing without slowing tests.
- Record batch summaries for review.

## 🧠 Layman Explanation

One useful alert is a doorbell. A hundred repeated alerts are someone holding the doorbell down. Batching turns repeated noise into a short summary that a person can actually use.

> Key mental model: automation should preserve attention as carefully as it preserves data.

## 🌍 Why This Matters

Teams ignore alert systems that interrupt them too often. Email providers and chat systems may also rate-limit or block noisy scripts. Professional automation needs to decide which messages deserve immediate delivery, which can be summarized, and which are duplicates.

Performance and reliability are connected here. Sending fewer, better messages reduces network work, mailbox clutter, retry pressure, and human fatigue.

## 📚 Concept Walkthrough

| Technique | Plain Meaning | When To Use |
|---|---|---|
| Batching | Combine related items | Daily summaries, low-priority checks. |
| Deduplication | Skip repeated messages | Same issue detected again. |
| Severity routing | Send urgent items faster | Critical failures or security issues. |
| Pacing | Delay between sends | Provider limits or team etiquette. |
| Batch report | Evidence of grouped delivery | Audits and troubleshooting. |

## 💻 Code Example

This example groups alerts by severity and creates one summary per group. The `pace` function is injected so tests can record delays without actually sleeping.

```python
from __future__ import annotations

from dataclasses import dataclass
from time import sleep
from typing import Callable


@dataclass(frozen=True)
class AlertItem:
    severity: str
    source: str
    title: str


def dedupe_key(alert: AlertItem) -> str:
    return f"{alert.severity}:{alert.source}:{alert.title}".lower()


def unique_alerts(alerts: list[AlertItem]) -> list[AlertItem]:
    seen: set[str] = set()
    unique: list[AlertItem] = []
    for alert in alerts:
        key = dedupe_key(alert)
        if key not in seen:
            seen.add(key)
            unique.append(alert)
    return unique


def build_batches(alerts: list[AlertItem]) -> dict[str, list[AlertItem]]:
    batches: dict[str, list[AlertItem]] = {}
    for alert in unique_alerts(alerts):
        batches.setdefault(alert.severity, []).append(alert)
    return batches


def send_batch_summaries(
    batches: dict[str, list[AlertItem]],
    send_summary: Callable[[str, list[AlertItem]], None],
    pace: Callable[[float], None] = sleep,
) -> int:
    sent = 0
    for severity in sorted(batches):
        send_summary(severity, batches[severity])
        sent += 1
        pace(0.2)
    return sent


if __name__ == "__main__":
    alerts = [
        AlertItem("warning", "backup", "Missing archive"),
        AlertItem("warning", "backup", "Missing archive"),
        AlertItem("critical", "billing", "Reconciliation failed"),
    ]
    delays: list[float] = []

    def preview_send(severity: str, items: list[AlertItem]) -> None:
        print(f"{severity}: {len(items)} unique alert(s)")

    total = send_batch_summaries(build_batches(alerts), preview_send, delays.append)
    print(f"sent summaries: {total}, planned delays: {delays}")
```

## ⚠️ Common Mistakes

- Sending one notification per input row.
- Sleeping inside tests instead of injecting a pacing function.
- Deduplicating only by title when source and severity also matter.
- Hiding critical alerts inside a large low-priority digest.
- Recording batch logs that contain every private alert detail.

## 💡 Reminder

Batch low-priority noise, but keep genuinely urgent alerts visible and actionable.

## 🧼 Clean-Code Lens

- Use deterministic deduplication keys.
- Keep batching separate from delivery.
- Inject pacing so tests stay fast.
- Sort batch output for predictable reports.
- Record counts and statuses, not full private payloads.

## 🧪 Practice Tasks

1. Add a rule that critical alerts are never batched with lower severities.
2. Add a maximum batch size and split large groups.
3. Add a batch report dictionary with severity and count.
4. Add a test that duplicate alerts are sent once.
5. Add a `dry_run` mode that previews summaries without delivery.

## ✅ Knowledge Check

1. Why can too many notifications become a reliability problem?
2. What information should be part of a deduplication key?
3. Why does the example inject the pacing function?
4. Why should critical alerts avoid being buried in a digest?
5. What should a batch report record without exposing private details?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: ignored alerts, provider limits, human fatigue
END

CHECK 2
BEGIN
  CONSIDER: severity, source, title, stable issue identity
END

CHECK 3
BEGIN
  CONSIDER: fast tests, no real sleep, deterministic behavior
END

CHECK 4
BEGIN
  CONSIDER: urgency, visibility, response time
END

CHECK 5
BEGIN
  CONSIDER: severity, count, status, no full body, no secrets
END
```

## 🔗 Resources

- [Official Python 3.14 time documentation](https://docs.python.org/3.14/library/time.html)
- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 typing documentation](https://docs.python.org/3.14/library/typing.html)

## 🧭 Takeaways

- Notification quality includes volume control.
- Batching, deduplication, and pacing reduce operational noise.
- Tests should verify rate-friendly behavior without waiting in real time.

