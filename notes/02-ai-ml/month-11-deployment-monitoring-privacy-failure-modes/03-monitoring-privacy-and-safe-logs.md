# Monitoring, Privacy, And Safe Logs

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what inference monitoring should record.
- Redact simple sensitive patterns before creating telemetry records.
- Build safe log events without raw ticket text.
- Distinguish debugging data from production monitoring data.
- Use aggregate counters to spot service behavior changes.

## 🧠 Layman Explanation

Monitoring is like a car dashboard. You need speed, fuel level, warning lights, and temperature. You do not need a video recording of every passenger conversation.

AI service monitoring works the same way. You need enough information to see latency, failures, labels, review rates, and drift hints. You should not store raw private messages just because logging makes it easy.

> Key mental model: useful monitoring records behavior, not private content.

## 🌍 Why This Matters

Inference services can degrade quietly. A new product policy might make old training examples stale. A provider outage might increase errors. A prompt or preprocessing change might route too many tickets to the wrong queue. Monitoring gives teams evidence.

Privacy is part of that evidence design. Logs often outlive the request, get copied to third-party tools, and become accessible to more people than the original user expected.

## 📚 Concept Walkthrough

| Monitoring Signal | Safe Example | Avoid |
|---|---|---|
| Latency | `latency_ms=42` | Full request body |
| Status | `status="validated"` | Stack trace with private text |
| Label | `label="billing"` | Raw message that caused label |
| Review rate | `needs_review=true` | Hidden irreversible action |
| Redaction count | `redaction_count=2` | Original email and token |
| Drift hint | `message_length_bucket="medium"` | Complete customer message |

Safe monitoring is designed before incidents. If the service only logs raw text, privacy cleanup after the fact is painful and incomplete.

## 💻 Code Example

```python
import logging
import re
import time
from dataclasses import dataclass


logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(message)s")

EMAIL_PATTERN = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
TOKEN_PATTERN = re.compile(r"\b(?:sk|tok|key)_[A-Za-z0-9_-]{8,}\b")


@dataclass(frozen=True)
class MonitoringEvent:
    request_id: str
    status: str
    label: str
    latency_ms: int
    redaction_count: int
    message_length_bucket: str


def redact_text(text: str) -> tuple[str, int]:
    redacted = text
    redacted, email_count = EMAIL_PATTERN.subn("[REDACTED_EMAIL]", redacted)
    redacted, token_count = TOKEN_PATTERN.subn("[REDACTED_TOKEN]", redacted)
    return redacted, email_count + token_count


def length_bucket(text: str) -> str:
    size = len(text)
    if size < 80:
        return "short"
    if size < 400:
        return "medium"
    return "long"


def fake_predict_label(redacted_text: str) -> str:
    lowered = redacted_text.lower()
    if "billing" in lowered or "refund" in lowered:
        return "billing"
    if "password" in lowered or "login" in lowered:
        return "account_access"
    return "general_support"


def handle_monitored_request(request_id: str, message: str) -> MonitoringEvent:
    start = time.perf_counter()
    redacted_text, redaction_count = redact_text(message)
    label = fake_predict_label(redacted_text)
    latency_ms = round((time.perf_counter() - start) * 1_000)
    event = MonitoringEvent(
        request_id=request_id,
        status="ok",
        label=label,
        latency_ms=latency_ms,
        redaction_count=redaction_count,
        message_length_bucket=length_bucket(redacted_text),
    )
    logging.info("inference_event=%s", event)
    return event


event = handle_monitored_request(
    "req-demo-303",
    "Customer alex@example.com needs a billing refund. Token tok_SECRET12345 appeared in chat.",
)

print(event)
```

This example redacts before prediction and logging. Real privacy systems need stronger detection and policy review, but this teaches a safer default than logging raw text.

## ⚠️ Common Mistakes

- Logging full prompts and model responses by default.
- Treating telemetry as harmless because it is "just logs."
- Storing private examples to debug every failure.
- Forgetting that log systems may have different access controls.
- Measuring only accuracy and ignoring latency, errors, and review rates.

## 💡 Reminder

If a monitoring record would be risky to paste into a public bug report, it is probably too raw for routine logs.

## 🧼 Clean-Code Lens

- Redact before constructing monitoring records.
- Use small dataclasses or dictionaries for event shape.
- Prefer aggregate fields over raw text.
- Keep request IDs synthetic in tutorials.
- Make monitoring code visible instead of hidden inside unrelated helpers.

## 🧪 Practice Tasks

1. Add a phone-number redaction pattern.
2. Add a `needs_human_review` field to `MonitoringEvent`.
3. Add a function that counts labels from a list of monitoring events.
4. Add a `status="validation_error"` path without logging the invalid message.
5. Write a short privacy note for a project README.

## ✅ Knowledge Check

1. Why is monitoring necessary after deployment?
2. Why should logs avoid raw private text?
3. What does redaction reduce but not guarantee?
4. Why are latency and review rate monitoring signals?
5. What is a safer alternative to storing full messages?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: regex, subn, count added to total
END

TASK 2
BEGIN
  CONSIDER: event field, prediction policy, boolean
END

TASK 3
BEGIN
  CONSIDER: dictionary counter, label key, aggregate only
END

TASK 4
BEGIN
  CONSIDER: exception path, status code, no raw payload
END

TASK 5
BEGIN
  CONSIDER: synthetic data, no raw logs, redaction limits
END
```

## 🔗 Resources

- [Python 3.14 documentation: `logging`](https://docs.python.org/3.14/library/logging.html)
- [Python 3.14 documentation: `re`](https://docs.python.org/3.14/library/re.html)
- [Python 3.14 documentation: `time`](https://docs.python.org/3.14/library/time.html)
- [NIST Privacy Framework](https://www.nist.gov/privacy-framework)

## 🧭 Takeaways

- Monitoring should show behavior, latency, failures, and review rates.
- Logs are data stores and need privacy design.
- Redaction helps, but it is not a complete compliance strategy.
- Aggregates and stable IDs are usually safer than raw examples.
