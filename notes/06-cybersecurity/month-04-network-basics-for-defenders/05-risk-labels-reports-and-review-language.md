# 05 - Risk Labels, Reports, and Review Language

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Turn parsed connection records into neutral review labels.
- Distinguish exposure, ownership, and documentation concerns.
- Build a small report payload for human review.
- Avoid overclaiming in cybersecurity language.
- Explain why labels need evidence and next steps.

## 🧠 Layman Explanation

A risk label is like a sticky note on a record. It does not say "this is definitely bad." It says "this part deserves a closer look, and here is why."

Defensive reports should help people decide what to check next. They should not embarrass owners, leak private details, or pretend to know intent.

> Mental model: a review label is a flashlight, not a judge's gavel.

## 🌍 Why This Matters

Security work often fails in communication, not code. A technically correct finding can still cause harm if it exposes sensitive infrastructure names, accuses the wrong team, or hides the evidence needed for review.

A connection inventory report should be practical: summary counts, specific but minimal findings, neutral language, and clear next steps. The reviewer should understand what was checked, what was not checked, and which records need owner confirmation.

## 📚 Concept Walkthrough

| Label | Meaning | Good Report Language |
|---|---|---|
| `public_listener_review` | Listener appears bound to a public address | "Confirm exposure and business need." |
| `unknown_owner_review` | Owner field is blank or unknown | "Assign or confirm owner." |
| `missing_purpose_review` | Purpose does not explain why service exists | "Document service purpose." |
| `unusual_port_review` | Port is not in the approved list | "Verify expected port use." |
| `parse_issue_review` | Inventory row did not match schema | "Correct inventory data quality issue." |

Labels become useful when they are paired with evidence and a next step. A label without a next step creates anxiety, not action.

## 💻 Code Example

```python
from __future__ import annotations

import ipaddress
from dataclasses import asdict, dataclass


APPROVED_PORTS = {22, 53, 80, 443, 5432, 8000}


@dataclass(frozen=True)
class ConnectionRecord:
    service: str
    protocol: str
    local_host: str
    local_port: int
    state: str
    owner: str
    purpose: str


@dataclass(frozen=True)
class ReviewFinding:
    label: str
    service: str
    evidence: str
    next_step: str


def is_public_host(host: str) -> bool:
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        return False
    return address.is_global


def review_connection(record: ConnectionRecord) -> list[ReviewFinding]:
    findings: list[ReviewFinding] = []
    owner = record.owner.strip().lower()
    purpose = record.purpose.strip().lower()

    if record.state == "LISTEN" and is_public_host(record.local_host):
        findings.append(
            ReviewFinding(
                "public_listener_review",
                record.service,
                f"{record.local_host}:{record.local_port} is listening",
                "Confirm public exposure and business need.",
            )
        )
    if owner in {"", "unknown", "tbd"}:
        findings.append(
            ReviewFinding("unknown_owner_review", record.service, "owner is missing or unknown", "Assign an accountable owner.")
        )
    if len(purpose) < 12 or purpose in {"test", "misc", "unknown"}:
        findings.append(
            ReviewFinding("missing_purpose_review", record.service, "purpose is too vague", "Document why the service exists.")
        )
    if record.local_port not in APPROVED_PORTS:
        findings.append(
            ReviewFinding("unusual_port_review", record.service, f"port {record.local_port} is outside the approved list", "Verify expected port use.")
        )
    return findings


records = [
    ConnectionRecord("admin-api", "tcp", "203.0.113.10", 443, "LISTEN", "platform", "public web endpoint"),
    ConnectionRecord("debug-console", "tcp", "127.0.0.1", 9001, "LISTEN", "unknown", "test"),
]

report = {"findings": [asdict(finding) for record in records for finding in review_connection(record)]}
print(report)
```

The labels point to review work. They do not claim that a service is compromised or that an owner made a mistake.

## ⚠️ Common Mistakes

- Using labels such as `dangerous` or `bad_actor` when the evidence only supports review.
- Reporting every field from every row instead of the minimum useful evidence.
- Hiding parse issue counts because they are not security findings.
- Forgetting next steps, which makes the report hard to act on.
- Using the same severity for every kind of concern.

## 💡 Reminder

A professional defensive report is useful because it is specific, bounded, and fair.

## 🧼 Clean-Code Lens

- Keep label rules small and readable.
- Put next-step text close to each label.
- Use data structures that serialize cleanly to JSON.
- Avoid embedding private raw rows in findings.
- Test labels with both normal and edge-case records.

## 🧪 Practice Tasks

1. Add a `severity` field with values such as `info`, `review`, and `priority_review`.
2. Add a label for a `LISTEN` service on `0.0.0.0`.
3. Add a summary count by label.
4. Rewrite one dramatic finding sentence into neutral review language.
5. Add one test for a service with a valid owner but missing purpose.

## ✅ Knowledge Check

1. Why should review labels avoid dramatic language?
2. What makes a finding useful to a human reviewer?
3. Why should parse issues appear in the report?
4. Why does the report avoid copying all row fields?
5. What is the difference between a label and a final risk decision?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: evidence limits, fairness, avoid accusation
END

CHECK 2
BEGIN
  CONSIDER: label, evidence, next step, scope note
END

CHECK 3
BEGIN
  CONSIDER: data quality, missing evidence, trust in inventory
END

CHECK 4
BEGIN
  CONSIDER: data minimization, privacy, operational sensitivity
END

CHECK 5
BEGIN
  CONSIDER: automated signal, human decision, business context
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [OWASP Input Validation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)

## 🧭 Takeaways

- Labels should create clear review work, not panic.
- Reports need evidence, next steps, and scope notes.
- Neutral language is part of security quality.
