# Background Job Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain background jobs in plain language.
- Decide when web work should happen during a request and when it should happen later.
- Model a job with status, attempts, and timestamps.
- Identify security, reliability, and performance risks in background work.
- Describe the production gaps in a local standard-library example.

## 🧠 Layman Explanation

A web request is like a customer standing at a service counter. Some tasks should be done while the customer waits, such as checking that their form is valid. Other tasks, such as preparing a long report or sending many notifications, should be written on a work ticket and handled by a back-room worker.

> Key mental model: a background job is a durable promise to do work after the request is over.

The request handler should answer quickly. The worker can take more time, retry carefully, and record what happened.

## 🌍 Why This Matters

Real web apps often need slow or unreliable work: sending email, resizing images, importing files, calling external APIs, generating reports, syncing billing systems, or cleaning expired sessions. If a route handler does all of that directly, users wait longer and failures become harder to recover from.

Professional systems make slow work explicit. They store job state, avoid duplicate effects, keep secrets out of logs, and make failures visible.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Request path | Work done before the HTTP response is returned | Validate input and store a job request. |
| Background job | A stored task that a worker performs later | Generate a report or notification. |
| Worker | Code that repeatedly takes jobs and executes them | Process pending report jobs. |
| Job status | Current state of the work | `pending`, `running`, `succeeded`, or `failed`. |
| Retry | A later attempt after a temporary failure | Try again after a mail provider timeout. |
| Idempotency | Safe repeated execution | Avoid sending the same report twice. |

## 💻 Code Example

This first model uses an in-memory job store so the moving parts are easy to see. Later lessons move toward safer boundaries.

```python
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from http import HTTPStatus
from itertools import count


class JobStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


@dataclass
class ReportJob:
    job_id: int
    owner_email: str
    report_name: str
    status: JobStatus
    attempts: int
    created_at: datetime
    last_error: str = ""


class JobStore:
    def __init__(self) -> None:
        self._ids = count(1)
        self._jobs: dict[int, ReportJob] = {}

    def create_report_job(self, owner_email: str, report_name: str) -> ReportJob:
        email = owner_email.strip().lower()
        name = report_name.strip()
        if "@" not in email:
            raise ValueError("Owner email is invalid.")
        if not name:
            raise ValueError("Report name is required.")

        job = ReportJob(
            job_id=next(self._ids),
            owner_email=email,
            report_name=name,
            status=JobStatus.PENDING,
            attempts=0,
            created_at=datetime.now(UTC),
        )
        self._jobs[job.job_id] = job
        return job

    def get(self, job_id: int) -> ReportJob | None:
        return self._jobs.get(job_id)


def request_report(store: JobStore, form: dict[str, str]) -> tuple[HTTPStatus, str]:
    try:
        job = store.create_report_job(
            owner_email=form.get("email", ""),
            report_name=form.get("report_name", ""),
        )
    except ValueError as error:
        return HTTPStatus.UNPROCESSABLE_CONTENT, str(error)

    return HTTPStatus.ACCEPTED, f"Report job {job.job_id} was queued."
```

The route returns `202 Accepted` because the request was accepted for later processing. The report is not finished yet.

## ⚠️ Common Mistakes

- Returning `200 OK` and implying the report already exists.
- Doing slow report generation inside the request handler.
- Storing jobs without status or attempt counts.
- Logging full user reports, tokens, or private email content.
- Retrying every failure forever instead of distinguishing temporary and permanent failures.

## 💡 Reminder

Use the request path to validate and record work; use workers to perform slow work.

## 🧼 Clean-Code Lens

- Keep route handlers small: parse, validate, enqueue, respond.
- Put job state transitions in one service instead of scattering them through handlers.
- Store only the job data needed to do the work.
- Treat email addresses, report names, report contents, and job logs as privacy-sensitive data.
- Use honest status names so operators and users know what is happening.

## 🧪 Practice Tasks

1. Add a `kind` field to `ReportJob` so the store can later support more job types.
2. Add a `mark_running()` method that increments `attempts`.
3. Add a `mark_failed()` method that stores a short error category, not a full traceback.
4. Change `request_report()` so it returns a JSON-shaped dictionary instead of a plain string.
5. Explain why `202 Accepted` is more accurate than `201 Created` for this handler.

## ✅ Knowledge Check

1. What is the main difference between request-path work and background work?
2. Why should the handler return before the report is generated?
3. What job fields help debug failures safely?
4. Which data in the example should not be logged in full?
5. Why is retry behavior part of the design instead of an afterthought?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: job kind, status transition, attempts, short error category, 202 response
  WATCH: private data in logs, pretending work is complete, scattered state changes
END

KNOWLEDGE CHECK
BEGIN
  USE: request path, background worker, job status, attempts, privacy, retry policy
END
```

## 🔗 Resources

- [Official Python `http.HTTPStatus` documentation](https://docs.python.org/3.14/library/http.html)
- [Official Python `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)
- [MDN: HTTP response status codes](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status)

## 🧭 Takeaways

- Background jobs keep web responses fast and recoverable.
- A job needs state, not just a function call.
- Slow work should have explicit privacy, retry, and failure rules.
- Local examples teach boundaries; production systems need durable infrastructure.
