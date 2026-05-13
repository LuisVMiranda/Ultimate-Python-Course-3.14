# API Data Sync Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine endpoint planning, fetching, JSON validation, retries, and reporting.
- Build an API sync pipeline with injected transport for testing.
- Summarize accepted and rejected API records without publishing private data.
- Write a local JSON report that is safe to rerun.

## 🧠 Layman Explanation

An API sync is a small delivery route. It visits one or more API pages, collects packages of data, checks which packages are usable, and writes a local delivery report. A professional sync does not grab everything blindly. It uses a route plan, handles delays, rejects bad packages, and records what happened.

> Key mental model: a sync pipeline should be repeatable evidence, not a one-time lucky download.

## 🌍 Why This Matters

Teams use API sync scripts to collect tickets, invoices, inventory updates, monitoring alerts, project tasks, and support metrics. A beginner who can build a safe read-only sync with tests is ready for many real internal-tooling tasks.

| Pipeline Stage | Job | Failure To Avoid |
|---|---|---|
| Plan | Build known page URLs | Contacting an unexpected host. |
| Fetch | Get response bytes with timeout | Hanging forever. |
| Parse | Decode JSON | Trusting malformed data. |
| Validate | Accept only usable records | Polluting reports with bad rows. |
| Report | Write safe summary | Publishing private fields. |

## 📚 Concept Walkthrough

The capstone below uses an injected `FakeTransport` instead of live internet access. That is deliberate. The learner practices the shape of a real API sync while tests stay deterministic.

The sync accepts only `id`, `title`, and `status`. It reports counts and rejection reasons. It does not publish raw records, tokens, or private-looking fields.

## 💻 Code Example

```python
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping
from urllib.parse import urljoin, urlsplit
import unittest


ALLOWED_HOSTS = {"api.example.test"}
ALLOWED_STATUSES = {"open", "waiting", "closed"}
PRIVATE_FIELD_HINTS = ("email", "token", "secret", "customer_name")


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    title: str
    status: str


@dataclass(frozen=True)
class SyncPage:
    status: int
    body: bytes


class FakeTransport:
    def __init__(self, pages: Mapping[str, SyncPage]) -> None:
        self.pages = dict(pages)
        self.requested_urls: list[str] = []

    def fetch(self, url: str, timeout_seconds: float) -> SyncPage:
        if timeout_seconds <= 0:
            raise TimeoutError("timeout must be positive")
        self.requested_urls.append(url)
        return self.pages.get(url, SyncPage(status=404, body=b'{"records": []}'))


def build_page_url(base_url: str, page_number: int) -> str:
    if page_number < 1:
        raise ValueError("page_number must be positive")
    endpoint = urljoin(base_url.rstrip("/") + "/", f"tickets?page={page_number}")
    parts = urlsplit(endpoint)
    if parts.scheme != "https":
        raise ValueError("base_url must use https")
    if parts.hostname not in ALLOWED_HOSTS:
        raise ValueError("base_url host is not allowlisted")
    return endpoint


def validate_ticket(raw: object, index: int) -> tuple[Ticket | None, str]:
    if not isinstance(raw, dict):
        return None, f"record {index}: not an object"

    ticket_id = raw.get("id")
    title = raw.get("title")
    status = raw.get("status")

    if not isinstance(ticket_id, str) or not ticket_id.strip():
        return None, f"record {index}: invalid id"
    if not isinstance(title, str) or not title.strip():
        return None, f"record {index}: invalid title"
    if status not in ALLOWED_STATUSES:
        return None, f"record {index}: unsupported status"

    return Ticket(ticket_id=ticket_id.strip(), title=title.strip(), status=status), ""


def parse_records(body: bytes) -> tuple[list[Ticket], list[str]]:
    try:
        payload = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        return [], [f"payload decode failed: {exc}"]

    if not isinstance(payload, dict):
        return [], ["payload must be a JSON object"]

    records = payload.get("records")
    if not isinstance(records, list):
        return [], ["records must be a list"]

    accepted: list[Ticket] = []
    rejected: list[str] = []
    for index, raw_record in enumerate(records, start=1):
        ticket, error = validate_ticket(raw_record, index)
        if ticket is None:
            rejected.append(error)
        else:
            accepted.append(ticket)
    return accepted, rejected


def summarize_tickets(tickets: list[Ticket]) -> dict[str, int]:
    summary = {status: 0 for status in sorted(ALLOWED_STATUSES)}
    for ticket in tickets:
        summary[ticket.status] += 1
    return summary


def sync_tickets(
    base_url: str,
    transport: FakeTransport,
    output_path: Path,
    pages: int = 2,
    timeout_seconds: float = 5.0,
) -> dict[str, object]:
    accepted: list[Ticket] = []
    rejected: list[str] = []

    for page_number in range(1, pages + 1):
        page_url = build_page_url(base_url, page_number)
        try:
            page = transport.fetch(page_url, timeout_seconds=timeout_seconds)
        except TimeoutError as exc:
            rejected.append(f"page {page_number}: timed out: {exc}")
            continue

        if page.status != 200:
            rejected.append(f"page {page_number}: HTTP {page.status}")
            continue

        page_tickets, page_rejections = parse_records(page.body)
        accepted.extend(page_tickets)
        rejected.extend(f"page {page_number}: {reason}" for reason in page_rejections)

    report = {
        "accepted_count": len(accepted),
        "rejected_count": len(rejected),
        "status_counts": summarize_tickets(accepted),
        "rejection_reasons": rejected,
        "requested_pages": pages,
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
    return report


class ApiSyncTests(unittest.TestCase):
    def test_sync_writes_public_summary(self) -> None:
        base_url = "https://api.example.test/v1"
        transport = FakeTransport(
            {
                "https://api.example.test/v1/tickets?page=1": SyncPage(
                    status=200,
                    body=json.dumps(
                        {
                            "records": [
                                {"id": "T-1", "title": "Printer", "status": "open", "email": "user@example.test"},
                                {"id": "T-2", "title": "Access", "status": "closed"},
                            ]
                        }
                    ).encode("utf-8"),
                ),
                "https://api.example.test/v1/tickets?page=2": SyncPage(
                    status=200,
                    body=b'{"records": [{"id": "", "title": "Bad", "status": "open"}]}',
                ),
            }
        )
        output_path = Path(".verification-temp") / "api-sync-report.json"

        report = sync_tickets(base_url, transport, output_path, pages=2)

        self.assertEqual(report["accepted_count"], 2)
        self.assertEqual(report["rejected_count"], 1)
        self.assertEqual(report["status_counts"]["open"], 1)
        self.assertEqual(report["status_counts"]["closed"], 1)
        saved = json.loads(output_path.read_text(encoding="utf-8"))
        self.assertNotIn("email", json.dumps(saved))

    def test_rejects_unallowlisted_host(self) -> None:
        transport = FakeTransport({})
        output_path = Path(".verification-temp") / "bad-host.json"

        with self.assertRaises(ValueError):
            sync_tickets("https://evil.example.test/v1", transport, output_path)


if __name__ == "__main__":
    unittest.main()
```

The capstone writes a report to `.verification-temp` so it can run in a workspace-local location. In a real project, make the output folder configurable and review permissions before writing.

## ⚠️ Common Mistakes

- Fetching live services in beginner tests.
- Allowing any host because the URL came from a config file.
- Writing raw records into public reports.
- Treating a partially failed sync as a total success.
- Forgetting to record rejection reasons.

## 💡 Reminder

A sync tool is only useful if it tells the truth about what it accepted, rejected, requested, and wrote.

## 🧼 Clean-Code Lens

- Keep URL planning, fetching, parsing, validation, and reporting separate.
- Inject the transport so tests stay deterministic.
- Write aggregate reports instead of raw private payloads.
- Keep output paths explicit.
- Make partial failures visible in the final report.

## 🧪 Practice Tasks

1. Add a `waiting` ticket to the fake data and confirm the status count changes.
2. Add a fake page with malformed JSON and predict the rejection reason.
3. Add a timeout simulation to `FakeTransport`.
4. Change the report to include `requested_url_count` without storing full URLs.
5. Write a short README paragraph explaining how to configure the sync safely.

## ✅ Knowledge Check

1. Why does the capstone inject `FakeTransport`?
2. Which function enforces the allowlisted API host?
3. Why does the report include rejection reasons?
4. Why should public sync reports avoid raw API records?
5. What does the unit test prove about private fields?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: testability, build_page_url, rejected records, public summary
  WATCH: private fields excluded from saved JSON
END

PRACTICE
BEGIN
  CONSIDER: status_counts, parse_records, timeout branch, aggregate metadata
  WATCH: no raw URLs with sensitive query strings in public report
END
```

## 🔗 Resources

- [Official Python 3.14 `urllib.request` documentation](https://docs.python.org/3.14/library/urllib.request.html)
- [Official Python 3.14 `urllib.parse` documentation](https://docs.python.org/3.14/library/urllib.parse.html)
- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- API syncs need route validation, explicit timeouts, response validation, and safe reporting.
- Fake transports make API automation testable.
- Professional reports should show counts and reasons without exposing private payloads.

