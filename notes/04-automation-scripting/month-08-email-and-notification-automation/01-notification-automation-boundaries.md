# Notification Automation Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a notification automation should and should not do.
- Model alert severity, recipients, and message text safely.
- Validate simple recipient lists before delivery.
- Separate alert preparation from delivery side effects.
- Identify privacy and noise risks in automated alerts.

## 🧠 Layman Explanation

A notification script is like a careful receptionist. It does not shout every note to the whole building. It checks who should hear the message, what details are safe to share, and whether the message is urgent enough to interrupt someone.

> Key mental model: a notification is a side effect with an audience, so design the audience and evidence before sending.

## 🌍 Why This Matters

In real work, alerts show up in email, chat, ticketing systems, monitoring tools, and mobile push notifications. A useful alert helps someone decide what to do next. A poor alert creates noise, leaks sensitive details, or repeats so often that people stop trusting it.

Notification automation often touches:

- recipients and distribution lists;
- incident details;
- customer or employee identifiers;
- internal URLs;
- attachments or reports;
- retry behavior and delivery logs.

That makes the Cybersecurity Agent relevant for privacy and secrets, the Testing and Quality Agent relevant for delivery checks, and the Performance Agent relevant for avoiding high-volume alert storms.

## 📚 Concept Walkthrough

| Concept | Plain Meaning | Professional Habit |
|---|---|---|
| Alert | A message that asks for attention | Include severity and next action. |
| Recipient | The person or mailbox receiving it | Validate and keep lists small. |
| Channel | Email, chat, SMS, ticket, or log | Match urgency to interruption level. |
| Delivery evidence | A record of what the script attempted | Store status without secrets or full private content. |
| Noise | Messages that do not help decisions | Batch low-priority alerts and deduplicate repeats. |

## 💻 Code Example

This example models alerts before any email system is involved. The code validates a small email-like recipient list and creates a safe preview that can be reviewed in tests.

```python
from __future__ import annotations

from dataclasses import dataclass


ALLOWED_SEVERITIES = {"info", "warning", "critical"}


@dataclass(frozen=True)
class Alert:
    title: str
    severity: str
    recipients: tuple[str, ...]
    summary: str


def looks_like_email(address: str) -> bool:
    local, separator, domain = address.strip().partition("@")
    return bool(local and separator and "." in domain and " " not in address)


def validate_alert(alert: Alert) -> list[str]:
    errors: list[str] = []
    if alert.severity not in ALLOWED_SEVERITIES:
        errors.append(f"unsupported severity: {alert.severity}")
    if not alert.title.strip():
        errors.append("title is required")
    if not alert.recipients:
        errors.append("at least one recipient is required")
    for recipient in alert.recipients:
        if not looks_like_email(recipient):
            errors.append(f"invalid recipient: {recipient}")
    if len(alert.summary) > 500:
        errors.append("summary is too long for an alert preview")
    return errors


def build_alert_preview(alert: Alert) -> str:
    errors = validate_alert(alert)
    if errors:
        return "NOT READY\n" + "\n".join(f"- {error}" for error in errors)

    recipients = ", ".join(alert.recipients)
    return (
        f"[{alert.severity.upper()}] {alert.title}\n"
        f"To: {recipients}\n"
        f"Summary: {alert.summary}"
    )


if __name__ == "__main__":
    alert = Alert(
        title="Daily backup check needs review",
        severity="warning",
        recipients=("ops@example.com",),
        summary="Two expected backup files were not found in the review folder.",
    )
    print(build_alert_preview(alert))
```

## ⚠️ Common Mistakes

- Sending first and validating later.
- Putting customer names, access tokens, or full file paths into alert subjects.
- Treating every warning as critical.
- Sending one email per row when a daily summary would be clearer.
- Testing with real inboxes instead of fake transports.

## 💡 Reminder

Prepare, validate, preview, and test a notification before connecting it to a real delivery channel.

## 🧼 Clean-Code Lens

- Use a small data model for alert inputs.
- Keep validation separate from sending.
- Return error lists instead of stopping at the first weak field.
- Keep preview text short enough for review.
- Avoid global recipient lists hidden inside functions.

## 🧪 Practice Tasks

1. Add a `source_system` field and require it in `validate_alert`.
2. Add a rule that critical alerts must have at least two recipients.
3. Add a `dedupe_key` field that could help prevent repeated alerts.
4. Change the preview so it hides the full recipient list for public logs.
5. Write a short review checklist for alert content before delivery.

## ✅ Knowledge Check

1. Why is a notification considered a side effect?
2. What information should be validated before sending an alert?
3. Why should private details stay out of the subject line?
4. What is the benefit of creating a preview before delivery?
5. Why is alert noise a reliability problem?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: external audience, irreversible send, operational impact
END

CHECK 2
BEGIN
  CONSIDER: severity, title, recipients, summary length, required fields
END

CHECK 3
BEGIN
  CONSIDER: inbox previews, forwarding, screenshots, logs
END

CHECK 4
BEGIN
  CONSIDER: human review, tests, no live delivery, safer debugging
END

CHECK 5
BEGIN
  CONSIDER: ignored alerts, duplicate messages, incident fatigue
END
```

## 🔗 Resources

- [Official Python 3.14 dataclasses documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 email package documentation](https://docs.python.org/3.14/library/email.html)
- [Official Python 3.14 unittest documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Notification automation starts with audience, content, and evidence design.
- Recipient validation and privacy review belong before delivery.
- A tested fake-delivery path is safer than using real inboxes while learning.

