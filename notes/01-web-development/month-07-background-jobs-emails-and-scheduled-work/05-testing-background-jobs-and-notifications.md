# Testing Background Jobs and Notifications

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test background job logic without starting real worker threads.
- Test notification rendering without sending real email.
- Prove scheduler idempotency with normal unit tests.
- Use fakes for delivery boundaries.
- Identify reliability and security cases that tests should cover.

## 🧠 Layman Explanation

Testing a worker does not mean you must run the entire factory. You can test the machine that handles one ticket, then separately test that tickets are added to the line. You can also inspect a letter in the outbox instead of mailing it across the world.

> Key mental model: test the job behavior directly, and test the queue or scheduler boundary separately.

This keeps tests fast, deterministic, and safe.

## 🌍 Why This Matters

Background bugs are often quiet. A page may return successfully while the email never sends, the report duplicates, or a failed job loops forever. Tests need to cover success paths, failure paths, duplicate prevention, and private-data safety.

Professional backend teams often use fake adapters, local outboxes, test databases, and contract tests for providers.

## 📚 Concept Walkthrough

| Test Target | What To Prove |
|---|---|
| Job handler | One job changes state correctly. |
| Notification renderer | Subject, recipient, and body are correct. |
| Delivery fake | Message is captured without network calls. |
| Scheduler | Duplicate runs do not duplicate jobs. |
| Failure path | Temporary and permanent failures are visible. |

## 💻 Code Example

This compact example tests a report job with a fake mailer.

```python
from dataclasses import dataclass, field
from email.message import EmailMessage
import unittest


@dataclass
class FakeMailer:
    sent: list[EmailMessage] = field(default_factory=list)

    def send(self, message: EmailMessage) -> None:
        self.sent.append(message)


@dataclass
class ReportJob:
    job_id: int
    recipient: str
    report_name: str
    status: str = "pending"
    error: str = ""


def build_message(recipient: str, report_name: str) -> EmailMessage:
    if "@" not in recipient:
        raise ValueError("Invalid recipient.")
    message = EmailMessage()
    message["From"] = "reports@example.com"
    message["To"] = recipient
    message["Subject"] = f"Report ready: {report_name}"
    message.set_content(f"Your report '{report_name}' is ready.")
    return message


def process_report_job(job: ReportJob, mailer: FakeMailer) -> None:
    try:
        message = build_message(job.recipient, job.report_name)
        mailer.send(message)
    except ValueError as error:
        job.status = "failed"
        job.error = type(error).__name__
        return

    job.status = "succeeded"


class ReportJobTests(unittest.TestCase):
    def test_process_report_sends_one_message(self) -> None:
        job = ReportJob(1, "ada@example.com", "Daily hiring pipeline")
        mailer = FakeMailer()

        process_report_job(job, mailer)

        self.assertEqual(job.status, "succeeded")
        self.assertEqual(len(mailer.sent), 1)
        self.assertEqual(mailer.sent[0]["To"], "ada@example.com")
        self.assertIn("Daily hiring pipeline", mailer.sent[0]["Subject"])

    def test_invalid_email_fails_without_sending(self) -> None:
        job = ReportJob(2, "not-an-email", "Daily hiring pipeline")
        mailer = FakeMailer()

        process_report_job(job, mailer)

        self.assertEqual(job.status, "failed")
        self.assertEqual(job.error, "ValueError")
        self.assertEqual(mailer.sent, [])


if __name__ == "__main__":
    unittest.main()
```

The tests do not sleep, open sockets, or send real email. They prove the behavior that matters at this level.

## ⚠️ Common Mistakes

- Testing only that a worker thread starts.
- Sleeping in tests and hoping the worker finishes.
- Letting tests send email to real recipients.
- Asserting on private implementation details instead of job status and captured messages.
- Forgetting failure tests for invalid recipients, duplicate jobs, and provider errors.

## 💡 Reminder

Fast, deterministic tests are a design signal. If testing a worker is painful, the worker probably owns too many responsibilities.

## 🧼 Clean-Code Lens

- Test pure job handlers directly.
- Use fake mailers and fake clocks.
- Keep thread loops thin and business logic normal.
- Assert that no message is sent when validation fails.
- Include tests that protect private data from logs or message bodies.

## 🧪 Practice Tasks

1. Add a test for a duplicate idempotency key.
2. Add a fake clock and test a due scheduled report.
3. Add a fake mailer that raises `TimeoutError`, then mark the job retryable.
4. Assert that an email body does not include a full private report export.
5. Refactor a thread-based worker so `process_one_job()` can be tested directly.

## ✅ Knowledge Check

1. Why should job handlers be testable without worker threads?
2. What does a fake mailer protect you from?
3. Why are sleep-based tests brittle?
4. What should a duplicate scheduler test assert?
5. What private data should notification tests guard against?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: idempotency key, fake clock, retryable timeout, private report body, process_one_job
  WATCH: real SMTP, sleeps, thread-only tests, implementation-coupled assertions
END

KNOWLEDGE CHECK
BEGIN
  USE: deterministic unit, delivery fake, timing flake, one job only, private data minimization
END
```

## 🔗 Resources

- [Official Python `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python `email.message.EmailMessage` documentation](https://docs.python.org/3.14/library/email.message.html)
- [Official Python `unittest.mock` documentation](https://docs.python.org/3.14/library/unittest.mock.html)
- [Official Python `queue` documentation](https://docs.python.org/3.14/library/queue.html)

## 🧭 Takeaways

- Test job behavior directly before testing threads.
- Fake delivery adapters prevent accidental real-world side effects.
- Scheduler tests should prove duplicate prevention.
- Failure-path tests are essential for background work.
