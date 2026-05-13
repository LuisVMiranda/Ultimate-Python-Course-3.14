# JSON Payloads, Validation, and Error Handling

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why JSON parsing is not the same as data validation.
- Parse an API response body safely.
- Validate required fields and basic types before using records.
- Produce a clear sync summary when some records are rejected.

## 🧠 Layman Explanation

JSON is just the envelope format. Opening the envelope does not prove the letter inside says what you expected. Your script still needs to check that required fields exist, values have usable types, and private fields do not accidentally move into public reports.

> Key mental model: parsing answers "is this JSON?" while validation answers "is this the JSON our program agreed to use?"

## 🌍 Why This Matters

APIs change, fail, and sometimes return partial data. A professional sync tool does not crash on the first odd record or silently publish nonsense. It separates accepted records from rejected records, records why data was rejected, and keeps report output focused on safe fields.

| Step | Question | Example Check |
|---|---|---|
| Decode | Is the response valid JSON text? | `json.loads()` succeeds. |
| Shape | Is the top-level structure expected? | Top-level value is a dictionary. |
| Required fields | Does each item have required keys? | `id`, `title`, `status`. |
| Type checks | Are values usable? | `id` and `title` are strings. |
| Publication | Are output fields safe? | No names, emails, or tokens. |

## 📚 Concept Walkthrough

Use a small validation function that returns either a cleaned record or a clear error string. This keeps your sync pipeline honest: raw data comes in, validation decides what is accepted, and reporting uses only accepted safe fields.

Avoid putting raw rejected records directly into public reports. A rejection reason is usually enough for a learner-facing or portfolio-style report.

## 💻 Code Example

```python
import json
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    title: str
    status: str


ALLOWED_STATUSES = {"open", "waiting", "closed"}


def validate_ticket(raw: dict[str, Any]) -> tuple[Ticket | None, str]:
    ticket_id = raw.get("id")
    title = raw.get("title")
    status = raw.get("status")

    if not isinstance(ticket_id, str) or not ticket_id.strip():
        return None, "missing or invalid id"
    if not isinstance(title, str) or not title.strip():
        return None, "missing or invalid title"
    if status not in ALLOWED_STATUSES:
        return None, "unsupported status"

    return Ticket(ticket_id=ticket_id.strip(), title=title.strip(), status=status), ""


def parse_ticket_payload(body: bytes) -> dict[str, object]:
    try:
        payload = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        return {"accepted": [], "rejected": [f"payload decode failed: {exc}"]}

    if not isinstance(payload, dict):
        return {"accepted": [], "rejected": ["top-level JSON must be an object"]}

    records = payload.get("records")
    if not isinstance(records, list):
        return {"accepted": [], "rejected": ["records must be a list"]}

    accepted: list[Ticket] = []
    rejected: list[str] = []
    for index, raw_record in enumerate(records, start=1):
        if not isinstance(raw_record, dict):
            rejected.append(f"record {index}: not an object")
            continue
        ticket, error = validate_ticket(raw_record)
        if ticket is None:
            rejected.append(f"record {index}: {error}")
        else:
            accepted.append(ticket)

    return {"accepted": accepted, "rejected": rejected}


if __name__ == "__main__":
    body = b'{"records": [{"id": "T-1", "title": "Printer issue", "status": "open"}]}'
    print(parse_ticket_payload(body))
```

The parser returns a structured result even when the payload is wrong. That makes the calling code simpler and safer.

## ⚠️ Common Mistakes

- Assuming `json.loads()` means the data is trustworthy.
- Letting missing fields create confusing `KeyError` crashes.
- Mixing raw private records into public rejection reports.
- Accepting every status value and discovering typos much later.
- Swallowing malformed JSON without recording a useful reason.

## 💡 Reminder

Validate external data at the boundary, before it enters the rest of your program.

## 🧼 Clean-Code Lens

- Keep one function responsible for validating one record.
- Return cleaned domain objects instead of passing raw dictionaries everywhere.
- Make rejection reasons specific but not privacy-leaking.
- Use allowlists for known category values.
- Keep public summaries aggregate-first.

## 🧪 Practice Tasks

1. Add a required `priority` field with allowed values `low`, `normal`, and `high`.
2. Change the parser so it counts rejected records by reason.
3. Add a safe public summary that counts tickets by status.
4. Decide whether `title` should be included in a public report and explain the privacy tradeoff.

## ✅ Knowledge Check

1. Why is JSON parsing different from validation?
2. What should a sync tool do when one record is invalid?
3. Why are allowlisted status values safer than accepting any string?
4. Why should rejected raw records stay out of public reports?
5. What exception can `json.loads()` raise for invalid JSON text?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: parse step, schema expectations, partial rejection, JSONDecodeError
  WATCH: public report should not expose raw private records
END

PRACTICE
BEGIN
  CONSIDER: allowed priorities, reason counters, status summary, title privacy
  WATCH: validation at boundary before reporting
END
```

## 🔗 Resources

- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [JSON official website](https://www.json.org/json-en.html)

## 🧭 Takeaways

- JSON parsing checks syntax, not business meaning.
- Clean records and rejection reasons make sync tools reliable.
- Public reports should summarize safely instead of dumping raw API payloads.

