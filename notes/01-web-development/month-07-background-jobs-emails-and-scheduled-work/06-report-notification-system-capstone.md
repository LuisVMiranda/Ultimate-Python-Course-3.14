# Report Notification System Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine request handling, job storage, worker processing, scheduling, and notification rendering.
- Build a local outbox-based report notification workflow.
- Apply idempotency to scheduled report creation.
- Write focused tests for successful, failed, and duplicate workflows.
- Explain the production upgrades needed before real users depend on the system.

## 🧠 Layman Explanation

This capstone is a small office workflow. A user asks for a report at the front desk. The front desk writes a ticket. A worker prepares the report. The worker puts a notification letter in the outbox. A calendar can also create the daily ticket automatically, but it checks the log first so it does not create the same ticket twice.

> Key mental model: background systems are pipelines of small promises, not one giant hidden function.

Each step has a boundary that can be tested.

## 🌍 Why This Matters

Report notification systems appear in dashboards, analytics tools, internal operations apps, compliance systems, school portals, health systems, and finance tools. Employers care that you can separate web responsiveness from background reliability, explain failure modes, and avoid unsafe notification behavior.

The capstone remains local and educational. It prepares learners to understand production tools later without hiding the fundamentals.

## 📚 Concept Walkthrough

| Module | Responsibility |
|---|---|
| `handlers.py` | Validate request data and create jobs. |
| `jobs.py` | Store job records and state transitions. |
| `reports.py` | Generate report summaries. |
| `notifications.py` | Build email messages and write to an outbox. |
| `schedules.py` | Create due report jobs with idempotency keys. |
| `worker.py` | Process one job at a time. |
| `tests/` | Prove success, failure, and duplicate behavior. |

| Workflow | Expected Result |
|---|---|
| Manual report request | Returns `202 Accepted` and creates one pending job. |
| Worker processes job | Generates summary, writes one `.eml`, marks job succeeded. |
| Invalid recipient | Marks job failed and sends no notification. |
| Daily scheduler twice | Creates one job for the same user and date. |
| Outbox demo | Lets the learner inspect generated messages locally. |

## 💻 Code Example

This compact version shows the core capstone behavior in one file. A finished learner project should split it into modules.

```python
from dataclasses import dataclass, field
from datetime import date
from email.message import EmailMessage
from http import HTTPStatus
from itertools import count
from pathlib import Path


@dataclass
class ReportJob:
    job_id: int
    recipient: str
    report_name: str
    idempotency_key: str
    status: str = "pending"
    error: str = ""


@dataclass
class ReportSystem:
    jobs: dict[int, ReportJob] = field(default_factory=dict)
    keys: set[str] = field(default_factory=set)
    ids: count = field(default_factory=lambda: count(1))

    def create_job(self, recipient: str, report_name: str, key: str) -> ReportJob | None:
        if key in self.keys:
            return None
        email = recipient.strip().lower()
        name = report_name.strip()
        if "@" not in email:
            raise ValueError("Recipient email is invalid.")
        if not name:
            raise ValueError("Report name is required.")

        job = ReportJob(next(self.ids), email, name, key)
        self.jobs[job.job_id] = job
        self.keys.add(key)
        return job


def request_report(system: ReportSystem, form: dict[str, str]) -> tuple[HTTPStatus, dict[str, object]]:
    key = form.get("idempotency_key", "").strip()
    if not key:
        return HTTPStatus.UNPROCESSABLE_CONTENT, {"error": "Idempotency key is required."}

    try:
        job = system.create_job(
            recipient=form.get("email", ""),
            report_name=form.get("report_name", ""),
            key=key,
        )
    except ValueError as error:
        return HTTPStatus.UNPROCESSABLE_CONTENT, {"error": str(error)}

    if job is None:
        return HTTPStatus.OK, {"status": "already_queued"}
    return HTTPStatus.ACCEPTED, {"job_id": job.job_id, "status": job.status}


def create_daily_key(user_id: int, day: date) -> str:
    return f"daily-report:{user_id}:{day.isoformat()}"


def build_report_summary(report_name: str) -> str:
    return f"Summary for {report_name}: no critical issues found."


def build_notification(job: ReportJob, summary: str) -> EmailMessage:
    message = EmailMessage()
    message["From"] = "reports@example.com"
    message["To"] = job.recipient
    message["Subject"] = f"Report ready: {job.report_name}"
    message.set_content(f"Hello,\n\n{summary}\n\nOpen the dashboard for details.")
    return message


def write_outbox(message: EmailMessage, outbox: Path, job_id: int) -> Path:
    outbox.mkdir(parents=True, exist_ok=True)
    path = outbox / f"job-{job_id}.eml"
    path.write_text(message.as_string(), encoding="utf-8")
    return path


def process_one_job(system: ReportSystem, job_id: int, outbox: Path) -> None:
    job = system.jobs[job_id]
    if job.status == "succeeded":
        return

    try:
        summary = build_report_summary(job.report_name)
        message = build_notification(job, summary)
        write_outbox(message, outbox, job.job_id)
    except OSError as error:
        job.status = "failed"
        job.error = type(error).__name__
        return

    job.status = "succeeded"
```

The idempotency key is checked before the job is created. The worker also treats an already succeeded job as complete so a retry does not write a second notification.

## 🧪 Test Examples

```python
import unittest


class ReportSystemTests(unittest.TestCase):
    def test_request_and_process_report(self) -> None:
        system = ReportSystem()
        status, payload = request_report(
            system,
            {
                "email": "ada@example.com",
                "report_name": "Hiring Pipeline",
                "idempotency_key": "manual:ada:1",
            },
        )
        self.assertEqual(status, HTTPStatus.ACCEPTED)

        outbox = Path.cwd() / "capstone-test-outbox"
        outbox.mkdir(exist_ok=True)
        try:
            process_one_job(system, int(payload["job_id"]), outbox)
            files = list(outbox.glob("*.eml"))
        finally:
            for file in outbox.glob("*.eml"):
                file.unlink(missing_ok=True)
            outbox.rmdir()

        self.assertEqual(system.jobs[1].status, "succeeded")
        self.assertEqual(len(files), 1)

    def test_duplicate_request_does_not_create_second_job(self) -> None:
        system = ReportSystem()
        form = {
            "email": "ada@example.com",
            "report_name": "Hiring Pipeline",
            "idempotency_key": "manual:ada:1",
        }

        first_status, _ = request_report(system, form)
        second_status, second_payload = request_report(system, form)

        self.assertEqual(first_status, HTTPStatus.ACCEPTED)
        self.assertEqual(second_status, HTTPStatus.OK)
        self.assertEqual(second_payload["status"], "already_queued")
        self.assertEqual(len(system.jobs), 1)

    def test_daily_key_is_stable_for_same_date(self) -> None:
        key_one = create_daily_key(10, date(2026, 5, 1))
        key_two = create_daily_key(10, date(2026, 5, 1))

        self.assertEqual(key_one, key_two)
```

The tests protect the important contract: accepted work becomes one job, one processed job creates one outbox message, and duplicate requests do not multiply jobs.

## ⚠️ Common Mistakes

- Sending real email from the capstone instead of writing to a local outbox.
- Creating idempotency keys from unstable values such as the current second.
- Letting a retried succeeded job send another notification.
- Hiding failed jobs instead of recording a status and short error category.
- Claiming the capstone is production-ready without durable queues, monitoring, provider controls, and compliance work.

## 💡 Reminder

Background capstones should prove what happened. Silent success and silent failure are both bad designs.

## 🧼 Clean-Code Lens

- Split request, job, schedule, report, notification, and worker logic into separate modules.
- Keep external side effects at the edges.
- Use idempotency for every user-visible notification effect.
- Avoid full private report contents in email bodies and logs.
- Document production gaps honestly in the project README.

## 🧪 Practice Tasks

1. Split the compact example into the module list from the walkthrough.
2. Add a scheduler function that creates a daily job using `create_daily_key()`.
3. Add a failed-job retry policy with a maximum attempt count.
4. Add tests for invalid email, missing idempotency key, duplicate scheduler run, and already-succeeded retry.
5. Write a README section explaining local outbox behavior and production upgrades.

## ✅ Knowledge Check

1. Which capstone boundary keeps the web response fast?
2. Why does `process_one_job()` skip an already succeeded job?
3. What should the local outbox prove?
4. Why are stable idempotency keys important?
5. Which production upgrades are still missing?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: module split, scheduler, retry limit, invalid input tests, production README
  WATCH: duplicate notification, real SMTP, unstable keys, hidden failures
END

KNOWLEDGE CHECK
BEGIN
  USE: enqueue boundary, succeeded guard, outbox evidence, stable business key, durable broker
  ADD: monitoring, provider credentials, compliance, persistent database, rate limits
END
```

## 🔗 Resources

- [Official Python `email.message.EmailMessage` documentation](https://docs.python.org/3.14/library/email.message.html)
- [Official Python `queue` documentation](https://docs.python.org/3.14/library/queue.html)
- [Official Python `sched` documentation](https://docs.python.org/3.14/library/sched.html)
- [Official Python `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- A report notification system is a chain of small, testable boundaries.
- Idempotency prevents duplicate user-visible effects.
- Local outboxes are safe proof for learning and portfolio demos.
- Production background systems need durable queues, monitoring, retries, secrets management, and compliance controls.
