# Month 07: Background Jobs, Emails, and Scheduled Work

## 🎯 Month Goal

Build a local report notification system that accepts web requests quickly, stores work for later, sends email-shaped notifications through a safe local outbox, and runs scheduled report jobs without duplicating work.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Background job mental models and queues | Explain why slow work should move outside the request path. |
| 2 | Email-shaped messages and safe delivery boundaries | Create notification messages without leaking secrets or private data. |
| 3 | Scheduling, idempotency, and worker reliability | Run repeatable scheduled jobs with clear state transitions. |
| 4 | Testing and capstone integration | Build and test a report notification system with safe local behavior. |

## Lessons

1. `01-background-job-mental-models.md`
2. `02-job-queues-and-worker-boundaries.md`
3. `03-building-email-notifications-safely.md`
4. `04-scheduled-work-and-idempotency.md`
5. `05-testing-background-jobs-and-notifications.md`
6. `06-report-notification-system-capstone.md`

## Capstone

Create a standard-library-first report notification system. A web handler records a report request, enqueues a background job, a worker generates a summary, and the notification service writes an email-shaped message to a local outbox. A scheduler can create daily report jobs, and tests prove that duplicate scheduler runs do not create duplicate notifications.

The project intentionally writes to local files instead of sending real email. Production systems should use hardened task queues, durable brokers, monitored mail providers, retry policies, secret management, unsubscribe/compliance workflows, and observability.

## Quality Gates

- Learner can explain why request handlers should not perform slow email or report work directly.
- Learner can separate job creation, job execution, notification rendering, and delivery.
- Learner can describe queue safety, idempotency keys, retries, and failure states.
- Learner can build email-shaped messages without logging secrets or private report contents.
- Learner can test workers and scheduled jobs without sleeping, starting a live server, or sending real email.
