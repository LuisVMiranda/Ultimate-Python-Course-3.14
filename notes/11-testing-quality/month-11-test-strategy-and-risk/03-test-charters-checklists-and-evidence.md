# Test Charters, Checklists, And Evidence

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Write a short test charter for exploratory testing.
- Turn repeated discoveries into checklists.
- Capture evidence without leaking private data.
- Decide which manual checks should become automated tests.

## 🧠 Layman Explanation

Exploratory testing is like walking through a new building with a purpose. You are not wandering randomly. You have a mission: check the exits, inspect the stairs, notice confusing signs, and write down what you found.

A test charter is that mission in one small note.

> Key mental model: exploration is useful when it has a target, notes, and follow-up.

## 🌍 Why This Matters

Automated tests are powerful, but they usually check things the team already thought of. Exploratory testing helps discover confusing flows, missing error messages, accessibility issues, unclear requirements, and risky edge cases before they become customer bugs.

Professional teams often use a mix:

- Charters for focused human investigation.
- Checklists for repeatable release review.
- Automated tests for stable behavior that should never regress.
- Evidence notes for code review, audit, and future debugging.

## 📚 Concept Walkthrough

| Artifact | Purpose | Good Example |
|---|---|---|
| Charter | Guides one focused exploration | "Explore urgent ticket assignment failures." |
| Checklist | Repeats known important checks | "No private notes appear in export." |
| Evidence | Shows what was checked | Redacted input, command, result, timestamp |
| Follow-up | Converts learning into action | Bug, regression test, doc update |

Evidence should be useful but safe. Do not paste real customer names, tokens, file paths, or private notes into a test report.

## 💻 Code Example

This local helper turns exploratory notes into safe evidence summaries.

```python
from __future__ import annotations

from dataclasses import dataclass
from datetime import date


PRIVATE_MARKERS = ("token", "password", "secret", "C:\\", "/home/")


@dataclass(frozen=True)
class ExplorationNote:
    charter: str
    observation: str
    risk: str
    should_automate: bool


def redact_observation(observation: str) -> str:
    redacted = observation
    for marker in PRIVATE_MARKERS:
        redacted = redacted.replace(marker, "[redacted]")
    return redacted


def format_evidence(note: ExplorationNote, today: date) -> str:
    automation_hint = "candidate for regression test" if note.should_automate else "manual review note"
    return "\n".join(
        [
            f"Date: {today.isoformat()}",
            f"Charter: {note.charter}",
            f"Observation: {redact_observation(note.observation)}",
            f"Risk: {note.risk}",
            f"Follow-up: {automation_hint}",
        ]
    )


def demo() -> None:
    note = ExplorationNote(
        charter="Explore ticket export privacy",
        observation="Export hid password text but showed customer status.",
        risk="Private notes must not leak into support exports.",
        should_automate=True,
    )
    print(format_evidence(note, date(2026, 5, 8)))


if __name__ == "__main__":
    demo()
```

## ⚠️ Common Mistakes

- Doing "exploratory testing" with no charter and no notes.
- Keeping long checklists that nobody understands or maintains.
- Saving screenshots or logs with real private data.
- Automating unstable observations before the expected behavior is clear.
- Treating manual testing as less professional than automation.

## 💡 Reminder

Exploratory testing is strongest when it produces evidence and decisions.

## 🧼 Clean-Code Lens

- Keep charters short enough to finish in one focused session.
- Redact evidence before storing or sharing it.
- Convert repeated high-risk findings into automated regression tests.
- Keep checklists tied to actual release risk.
- Remove checklist items that no longer protect meaningful behavior.

## 🧪 Practice Tasks

1. Write a charter for testing password-reset error messages.
2. Add `"api_key"` to `PRIVATE_MARKERS`.
3. Add a `severity` field to `ExplorationNote`.
4. Write one checklist item for a file export feature.
5. Decide whether a confusing button label should become an automated test.

## ✅ Knowledge Check

1. What is a test charter?
2. Why should exploratory notes include follow-up?
3. Why is evidence redaction important?
4. When should a manual discovery become an automated regression test?
5. What makes a checklist unhealthy?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: mission, focus, session goal
END

CHECK 2
BEGIN
  KEYWORDS: action, bug, regression, documentation
END

CHECK 3
BEGIN
  KEYWORDS: privacy, paths, tokens, customer data
END

CHECK 4
BEGIN
  KEYWORDS: repeated risk, stable expected behavior, high impact
END

CHECK 5
BEGIN
  KEYWORDS: stale, vague, too long, disconnected from risk
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: datetime](https://docs.python.org/3.14/library/datetime.html)
- [Official Python 3.14 documentation: string methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)
- [OWASP Web Security Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)

## 🧭 Takeaways

- Exploratory testing needs a charter, not just curiosity.
- Checklists preserve repeated release knowledge.
- Evidence must be useful and privacy-safe.
- Strong test strategy turns discoveries into durable follow-up.
