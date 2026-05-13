# Safe Data Fixtures And Generated Artifacts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build useful fictional fixtures without exposing private data.
- Validate records before running concurrent work.
- Keep generated files inside a predictable project folder.
- Explain why performance reports can still create privacy risk.

## 🧠 Layman Explanation

Test data is like a practice stage set. It should look enough like a real workplace to teach the scene, but it should not contain the real office keys, customer names, passwords, or private documents.

> Key mental model: safe fixtures are realistic in shape, not real in identity.

## 🌍 Why This Matters

Performance work often produces logs, benchmark reports, timing files, and snapshots. Those artifacts can leak URLs, usernames, folder paths, ticket text, or secrets if you are careless. A professional capstone proves that you can generate evidence without publishing private information.

| Artifact | Safe Choice | Unsafe Choice |
|---|---|---|
| Ticket data | Fictional IDs and categories | Real customer messages |
| Output path | `generated/month12-concurrent-toolkit/` | User desktop or home folder scan |
| Report payload | Counts, durations, limitations | Secrets, tokens, private paths |
| Errors | Short validation messages | Full raw private records |

## 📚 Concept Walkthrough

The capstone should treat fixture and output safety as first-class requirements:

1. Generate fictional records inside code.
2. Validate required fields and accepted values.
3. Summarize categories instead of storing full messages.
4. Resolve output paths and reject anything outside `generated/`.
5. Put a privacy note in every report.

This does not make the project less realistic. It makes it publishable.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    status: str
    priority: str
    team: str


ALLOWED_STATUSES = {"new", "triaged", "waiting", "resolved"}
ALLOWED_PRIORITIES = {"low", "normal", "high"}


def validate_ticket(ticket: Ticket) -> None:
    if not ticket.ticket_id.startswith("TICKET-"):
        raise ValueError("ticket_id must use the fictional TICKET- prefix")
    if ticket.status not in ALLOWED_STATUSES:
        raise ValueError(f"unsupported status: {ticket.status}")
    if ticket.priority not in ALLOWED_PRIORITIES:
        raise ValueError(f"unsupported priority: {ticket.priority}")
    if not ticket.team:
        raise ValueError("team is required")


def build_fixture(count: int) -> list[Ticket]:
    if count <= 0:
        raise ValueError("count must be positive")
    statuses = tuple(sorted(ALLOWED_STATUSES))
    priorities = tuple(sorted(ALLOWED_PRIORITIES))
    teams = ("platform", "billing", "support")
    tickets = [
        Ticket(
            ticket_id=f"TICKET-{number:04d}",
            status=statuses[number % len(statuses)],
            priority=priorities[number % len(priorities)],
            team=teams[number % len(teams)],
        )
        for number in range(count)
    ]
    for ticket in tickets:
        validate_ticket(ticket)
    return tickets


def safe_generated_path(path: Path) -> Path:
    root = Path("generated").resolve()
    resolved = path.resolve()
    if resolved != root and root not in resolved.parents:
        raise ValueError("generated artifacts must stay under generated/")
    return resolved


if __name__ == "__main__":
    print(build_fixture(3))
    print(safe_generated_path(Path("generated/month12-concurrent-toolkit/report.json")))
```

## ⚠️ Common Mistakes

- Copying real production rows and replacing only obvious names.
- Logging entire records when validation fails.
- Letting a command-line `--output` write outside the project.
- Including local absolute user paths in a report.
- Treating benchmark artifacts as harmless because they are not source code.

## 💡 Reminder

If the capstone is meant to be public portfolio evidence, every fixture and report should be safe to publish.

## 🧼 Clean-Code Lens

- Keep allowed values in named constants.
- Validate before starting workers.
- Reject unsafe paths early.
- Store summarized facts, not raw private text.
- Include privacy notes in generated files.

## 🧪 Practice Tasks

1. Add a fictional `region` field with three allowed values.
2. Make validation reject blank `ticket_id` values.
3. Add a report payload field named `privacy_note`.
4. Explain why raw ticket descriptions are omitted.
5. Write a test idea for `safe_generated_path()`.

## ✅ Knowledge Check

1. Why should fixture IDs be fictional?
2. Why should validation run before concurrent work starts?
3. What does path resolution protect against?
4. Why can benchmark reports leak information?
5. Why is summarized data safer than raw messages?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: publishable data, fail early, traversal protection, diagnostic leakage, aggregation
  WATCH: generated artifacts are part of the safety boundary
END

PRACTICE
BEGIN
  ADD: region allowlist, blank check, privacy_note, raw-text rationale, path test
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: `json`](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/tutorial/errors.html)

## 🧭 Takeaways

- Realistic fixtures do not need real private data.
- Validation belongs before concurrency.
- Generated output paths need boundaries.
- Reports can leak sensitive details if designed carelessly.
- Public portfolio artifacts should be safe by construction.
