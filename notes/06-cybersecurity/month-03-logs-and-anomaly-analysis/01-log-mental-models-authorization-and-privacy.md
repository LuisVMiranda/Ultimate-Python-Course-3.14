# 01 - Log Mental Models, Authorization, and Privacy

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain logs as records of events, not automatic truth.
- Describe the difference between authorized defensive review and unauthorized snooping.
- Identify privacy risks in authentication logs.
- Build a small log classifier that separates evidence from assumptions.
- Write careful security language for beginner-friendly reports.

## 🧠 Layman Explanation

A log is like a sign-in sheet at a front desk. It can show that someone wrote a name, came from a location, or tried a door. It does not automatically prove who the person really was or whether their intent was malicious.

Cybersecurity work starts by respecting that difference. You collect facts, protect private details, and mark what needs review.

> Mental model: logs are evidence receipts; humans still decide what the evidence means.

## 🌍 Why This Matters

Security teams use logs to notice password guessing, account misuse, broken applications, and suspicious access patterns. Developers also use logs to debug production systems.

Bad log handling creates new risk. A careless report can expose usernames, tokens, IP addresses, session IDs, or private business details. A careless conclusion can accuse a user when the real problem is a typo, a broken client, or a shared network.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Professional Habit |
|---|---|---|
| Event | Something recorded as happening | Keep the raw fact separate from your interpretation |
| Authentication log | Record of sign-in or access attempts | Treat usernames, IPs, and reasons as sensitive |
| Anomaly | Something unusual enough to review | Use neutral words like "flagged" or "needs review" |
| Authorization | Permission to inspect a system or file | Analyze only logs you are allowed to handle |
| Data minimization | Keep only what the task needs | Do not copy private log fields into reports |

Authentication logs often contain both security evidence and private user behavior. A defensive script should avoid live systems, avoid scanning random files, and avoid storing more detail than the analyst needs.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LogFact:
    field: str
    value: str
    sensitivity: str


def classify_auth_log_fields(fields: dict[str, str]) -> list[LogFact]:
    sensitivity_by_field = {
        "timestamp": "low",
        "event": "medium",
        "username": "personal",
        "source_ip": "personal",
        "reason": "medium",
        "token": "secret",
    }
    facts: list[LogFact] = []
    for field, value in sorted(fields.items()):
        sensitivity = sensitivity_by_field.get(field, "unknown")
        facts.append(LogFact(field=field, value=value, sensitivity=sensitivity))
    return facts


def reportable_fields(facts: list[LogFact]) -> dict[str, str]:
    report: dict[str, str] = {}
    for fact in facts:
        if fact.sensitivity == "secret":
            report[fact.field] = "[REDACTED]"
        elif fact.sensitivity == "personal":
            report[fact.field] = "[REVIEW_WITH_NEED_TO_KNOW]"
        else:
            report[fact.field] = fact.value
    return report


sample = {
    "timestamp": "2026-05-05T08:15:00+00:00",
    "event": "login_failed",
    "username": "ana@example.com",
    "source_ip": "203.0.113.42",
    "reason": "bad_password",
    "token": "abc123",
}

facts = classify_auth_log_fields(sample)
print(reportable_fields(facts))
```

This first example does not parse real logs yet. It teaches the habit that every field deserves a privacy decision before it appears in a report.

## ⚠️ Common Mistakes

- Treating every failed login as proof of an attacker.
- Copying full usernames, IP addresses, tokens, and raw messages into every summary.
- Analyzing logs from systems where you do not have permission.
- Mixing evidence and opinion in the same field.
- Keeping raw log extracts longer than the review task requires.

## 💡 Reminder

A beginner-safe security script should answer: "What did I observe, where did I observe it, and am I allowed to handle it?"

## 🧼 Clean-Code Lens

- Keep evidence fields separate from conclusion fields.
- Use neutral status names such as `needs_review`.
- Redact secrets before writing reports.
- Prefer allowlists of approved input files.
- Make privacy rules visible in code, not hidden in comments.

## 🧪 Practice Tasks

1. Add a `session_id` field to the classifier and mark it as secret.
2. Change the report function so low-sensitivity fields are copied and all other fields are summarized.
3. Write three neutral phrases that describe repeated login failures without accusing a user.
4. List the permission questions you would ask before reviewing workplace authentication logs.

## ✅ Knowledge Check

1. Why is a log event not the same thing as proof of intent?
2. Which fields in an authentication log are usually sensitive?
3. Why should a report use "needs review" instead of "attacker found"?
4. What is the risk of storing full raw logs in a beginner project?
5. What should a script do before analyzing files outside an approved folder?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: event fact, interpretation, shared accounts, broken clients
END

CHECK 2
BEGIN
  CONSIDER: username, source_ip, token, session_id, reason
END

CHECK 3
BEGIN
  CONSIDER: neutral language, human review, avoid accusation
END

CHECK 4
BEGIN
  CONSIDER: privacy, retention, unnecessary copying, access control
END

CHECK 5
BEGIN
  CONSIDER: authorization, workspace boundary, explicit allowlist
END
```

## 🔗 Resources

- [Python 3.14 `logging`](https://docs.python.org/3.14/library/logging.html)
- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

## 🧭 Takeaways

- Logs are useful evidence, but they need careful interpretation.
- Authentication logs often contain personal and secret-adjacent data.
- Defensive analysis must stay authorized, minimal, and reviewable.
