# 05 - Privacy, Redaction, and Handoff Reports

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why incident reports need privacy controls.
- Redact common sensitive values in training text.
- Write JSON and Markdown handoff records.
- Keep reports useful without exposing raw tokens or personal data.
- Review redaction limits honestly.

## 🧠 Layman Explanation

A handoff report is like a sealed summary folder. It should contain enough information for the next responder to act, but it should not spread passwords, tokens, private addresses, or unnecessary personal details to everyone who reads the report.

Redaction means replacing sensitive details with safe placeholders.

> Mental model: a good report helps the right people act without giving extra secrets to everyone else.

## 🌍 Why This Matters

Incident response can involve logs, user identifiers, IP addresses, internal hostnames, support tickets, and tokens. Mishandled reports can become a second incident. Python can help by applying consistent redaction and writing predictable handoff files.

Redaction is not magic. It reduces exposure, but humans still need to review whether the report is appropriate for its audience.

## 📚 Concept Walkthrough

| Sensitive Detail | Example Risk | Safer Report Habit |
|---|---|---|
| Token | Grants access if copied | Replace value with `[TOKEN]` |
| Email address | Identifies a person | Replace with `[EMAIL]` unless needed by approved responders |
| Private IP | Reveals internal structure | Replace with `[PRIVATE-IP]` in broad reports |
| Full path | Reveals usernames or machines | Use relative paths |
| Raw log line | May contain mixed secrets | Redact before rendering |

## 💻 Code Example

```python
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path


TOKEN_RE = re.compile(r"(?i)(token|api[_-]?key|authorization)\s*[:=]\s*['\"]?([a-z0-9._\-]{12,})")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PRIVATE_IP_RE = re.compile(r"\b(?:10|192\.168|172\.(?:1[6-9]|2\d|3[0-1]))(?:\.\d{1,3}){2}\b")


@dataclass(frozen=True)
class HandoffNote:
    incident_id: str
    audience: str
    summary: str
    next_step: str


def redact_text(text: str) -> str:
    redacted = TOKEN_RE.sub(lambda match: f"{match.group(1)}=[TOKEN]", text)
    redacted = EMAIL_RE.sub("[EMAIL]", redacted)
    redacted = PRIVATE_IP_RE.sub("[PRIVATE-IP]", redacted)
    return redacted[:500]


def write_handoff(note: HandoffNote, output_dir: Path) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    safe_note = HandoffNote(
        incident_id=note.incident_id,
        audience=note.audience,
        summary=redact_text(note.summary),
        next_step=redact_text(note.next_step),
    )
    json_path = output_dir / "handoff.json"
    md_path = output_dir / "handoff.md"
    json_path.write_text(json.dumps(asdict(safe_note), indent=2), encoding="utf-8")
    md_path.write_text(
        "\n".join(
            [
                f"# Handoff Report: {safe_note.incident_id}",
                "",
                f"- Audience: {safe_note.audience}",
                f"- Summary: {safe_note.summary}",
                f"- Next step: {safe_note.next_step}",
            ]
        ),
        encoding="utf-8",
    )
    return json_path, md_path


def main() -> None:
    output = Path.cwd() / ".verification-temp" / "month10-lesson05"
    note = HandoffNote(
        incident_id="IR-2026-0142",
        audience="security-oncall",
        summary="alice@example.com saw token=abc123456789xyz from 10.2.3.4",
        next_step="Owner review for affected account and token rotation.",
    )
    paths = write_handoff(note, output)
    print([str(path.name) for path in paths])


if __name__ == "__main__":
    main()
```

The redactor is intentionally small and testable. It catches common training patterns, but it should not be described as complete protection for every real log format.

## ⚠️ Common Mistakes

- Assuming one regex removes every possible secret.
- Redacting so much that the report no longer tells the owner what to do.
- Including full raw logs in tickets copied to broad audiences.
- Forgetting that internal IP addresses and paths can reveal sensitive structure.
- Writing different JSON and Markdown facts from the same incident.

## 💡 Reminder

Redaction should happen before report rendering, not after a sensitive report has already been written.

## 🧼 Clean-Code Lens

- Keep redaction in one function used by every output format.
- Use structured records as the report source of truth.
- Truncate long evidence previews.
- Label the intended report audience.
- Document redaction limits clearly.

## 🧪 Practice Tasks

1. Add redaction for `Bearer` authorization headers.
2. Add a `confidence` field to describe whether a note is complete or preliminary.
3. Write a test that proves raw emails do not appear in JSON or Markdown.
4. Add a Markdown evidence table that uses already-redacted values.
5. Explain which report fields should be visible only to security responders.

## ✅ Knowledge Check

1. Why can an incident report become a second exposure?
2. Why should redaction happen before rendering files?
3. What is one limitation of regex-based redaction?
4. Why should JSON and Markdown come from the same structured data?
5. How can a report stay useful after redaction?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: tokens, personal data, internal paths, broad sharing
END

QUESTION 2
BEGIN
  CONSIDER: no temporary raw report, consistent outputs, safer pipeline
END

QUESTION 3
BEGIN
  CONSIDER: formats vary, false negatives, human review, layered controls
END

QUESTION 4
BEGIN
  CONSIDER: consistency, tests, avoid drift, single source of truth
END

QUESTION 5
BEGIN
  CONSIDER: owner, relative location, severity, next step, placeholders
END
```

## 🔗 Resources

- [Python 3.14 `re`](https://docs.python.org/3.14/library/re.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
- [NIST SP 800-61 Rev. 2: Computer Security Incident Handling Guide](https://csrc.nist.gov/pubs/sp/800/61/r2/final)

## 🧭 Takeaways

- Handoff reports must balance actionability and privacy.
- Redaction belongs in the reporting pipeline.
- Structured data keeps multiple report formats consistent.
- Redaction helps, but human review still matters.
