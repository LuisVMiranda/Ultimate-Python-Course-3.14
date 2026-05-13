# 01 - Incident Response Mental Models and Authorized Scope

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain incident response in plain language.
- Describe how Python support scripts fit into a defensive response process.
- Identify what an incident script may collect only after authorization.
- Separate helper automation from investigation authority.
- Validate a small fictional triage request before collection begins.

## 🧠 Layman Explanation

Incident response is the organized way a team handles a suspected security problem. It is like a building safety drill after an alarm: people need roles, boundaries, notes, and calm steps before anyone starts moving evidence.

A Python script can help by organizing files, timestamps, hashes, and reports. It cannot decide who is guilty, bypass permissions, or collect data from systems the team is not allowed to inspect.

> Mental model: an incident script is a careful assistant, not a permission slip.

## 🌍 Why This Matters

Real security teams need repeatable support work: collect approved logs, preserve copies, compute hashes, summarize timeline events, redact sensitive data, and hand off a report. Sloppy scripts can make an incident worse by changing files, exposing private data, or collecting outside the approved scope.

This month stays defensive and local. You will use fictional fixtures, not real user devices, production logs, or live networks.

## 📚 Concept Walkthrough

| Term | Plain Meaning | Python Support Habit |
|---|---|---|
| Incident | A suspected security problem | Record what is known, not what is assumed |
| Triage | First sorting and prioritization | Gather approved facts for responders |
| Scope | The allowed boundary | Reject paths and targets outside the request |
| Evidence | Data used for review | Copy and hash; do not edit originals |
| Handoff | Transfer to another owner | Write clear, redacted, timestamped reports |

Good incident automation starts with three questions:

1. Who approved this collection?
2. What exact local files or folders are in scope?
3. Where should the redacted report go?

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


APPROVED_REASONS = {"malware-alert", "account-abuse", "data-exposure", "availability-impact"}


@dataclass(frozen=True)
class TriageRequest:
    incident_id: str
    requester: str
    approver: str
    reason: str
    collection_root: str
    allowed_labels: tuple[str, ...]


def validate_request(request: TriageRequest) -> list[str]:
    issues: list[str] = []
    if not request.incident_id.startswith("IR-"):
        issues.append("incident id should start with IR-")
    if not request.requester.strip():
        issues.append("requester is required")
    if not request.approver.strip():
        issues.append("approver is required before collection")
    if request.reason not in APPROVED_REASONS:
        issues.append("reason must match an approved incident category")
    if not request.collection_root.strip():
        issues.append("collection root is required")
    if not request.allowed_labels:
        issues.append("at least one evidence label is required")
    return issues or ["request is ready for scoped collection"]


def main() -> None:
    request = TriageRequest(
        incident_id="IR-2026-0142",
        requester="helpdesk",
        approver="security-manager",
        reason="account-abuse",
        collection_root="training-fixtures/incidents/ir-2026-0142",
        allowed_labels=("auth-log", "support-note"),
    )
    print(validate_request(request))


if __name__ == "__main__":
    main()
```

This helper checks collection readiness. It does not collect anything yet, because scope comes before evidence handling.

## ⚠️ Common Mistakes

- Starting collection before an approver and incident ID exist.
- Treating a vague request like "grab everything" as acceptable scope.
- Confusing a support script with legal, HR, or management authority.
- Writing blame-heavy language into early reports.
- Testing examples on real user data instead of fictional fixtures.

## 💡 Reminder

Authorization and scope are engineering inputs. A script should reject unclear work before it touches files.

## 🧼 Clean-Code Lens

- Model triage requests with explicit fields.
- Return structured issues instead of printing accusations.
- Keep request validation separate from file collection.
- Use neutral vocabulary such as "needs approval" and "outside scope."
- Make approved categories visible and easy to review.

## 🧪 Practice Tasks

1. Add a `created_by` field and require it to be non-empty.
2. Add a `severity_hint` field and allow only `low`, `medium`, `high`, or `critical`.
3. Create one valid and one invalid fictional request.
4. Explain why "all employee files" is not a useful scope.
5. Write a one-paragraph collection policy for a training lab.

## ✅ Knowledge Check

1. Why is authorization required before incident collection?
2. What makes a scope useful to a Python script?
3. Why should early reports avoid blame-heavy language?
4. What is the difference between triage and final investigation?
5. Why are fictional fixtures safer for beginner practice?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: consent, legal boundary, privacy, least privilege
END

QUESTION 2
BEGIN
  CONSIDER: exact root, allowed labels, owner, output destination
END

QUESTION 3
BEGIN
  CONSIDER: incomplete facts, escalation, professionalism, reviewability
END

QUESTION 4
BEGIN
  CONSIDER: first sorting, evidence support, separate authority, deeper analysis later
END

QUESTION 5
BEGIN
  CONSIDER: no real incident, repeatable tests, no personal data, safe failure
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `typing`](https://docs.python.org/3.14/library/typing.html)
- [NIST SP 800-61 Rev. 2: Computer Security Incident Handling Guide](https://csrc.nist.gov/pubs/sp/800/61/r2/final)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

## 🧭 Takeaways

- Incident response scripts need authorization before automation.
- Scope protects privacy, evidence quality, and responder trust.
- Python is useful for careful support work, not for bypassing boundaries.
- Defensive examples should stay local, fictional, and reviewable.
