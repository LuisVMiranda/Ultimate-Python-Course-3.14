# Month 08: Email And Notification Automation

## 🎯 Month Goal

By the end of this month, you will be able to build a safe alert sender that prepares email messages, validates recipients and attachments, sends through an injected transport, records delivery evidence, and avoids leaking private information.

This month treats notifications as production behavior, not just "send a message." A real alert can wake a team member, expose a private customer name, create duplicate noise, or hide an urgent failure inside a crowded inbox. Good automation sends the right message to the right people, with clear evidence and controlled side effects.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Alert design and message structure | Model alerts with severity, recipients, and reviewable content. |
| 2 | Email message construction | Build plain-text email messages with safe headers and bodies. |
| 3 | SMTP, credentials, and delivery reports | Explain secure transport boundaries without using live credentials in examples. |
| 4 | Attachments, batching, and capstone | Validate attachments, batch delivery, and test an alert sender with a fake transport. |

## Lessons

1. `01-notification-automation-boundaries.md`
2. `02-building-email-messages-with-emailmessage.md`
3. `03-smtp-transports-credentials-and-delivery-reports.md`
4. `04-attachments-message-size-and-private-data.md`
5. `05-batching-rate-limits-and-notification-noise.md`
6. `06-alert-sender-capstone.md`

## Capstone

Build a tested alert sender for an operations team. The tool will:

- accept validated alert records;
- build plain-text `EmailMessage` objects;
- refuse invalid recipient addresses;
- redact private-looking fields in reports;
- use an injected fake transport for tests;
- record delivery attempts and failures in JSON;
- pace batches without sleeping during tests;
- keep credentials and live SMTP access outside beginner examples.

## Quality Gates

- Learner can explain the difference between message content, message headers, and SMTP transport.
- Learner can build an `EmailMessage` without sending it.
- Learner can identify privacy risks in recipients, subjects, bodies, attachments, and logs.
- Learner can use fake transports to test delivery behavior.
- Learner can avoid duplicate alerts, oversized messages, and unbounded retry noise.
- Learner can write pointer-only answer keys and review delivery evidence before sharing.

