# 05 - Redaction, Rotation, and Incident Handoff

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why redaction must happen before reporting.
- Build a safe handoff record for likely secret exposure.
- Distinguish rotate, revoke, delete, and document.
- Prioritize findings by exposure risk and owner.
- Write remediation language that is specific but not leaky.

## 🧠 Layman Explanation

Finding a leaked secret is like finding a lost key in a public hallway. You do not take a photo of the key and send it to a large chat. You cover it, tell the right owner, replace the lock if needed, and record what happened.

Redaction is covering the key before talking about it. Rotation is replacing the key. Revocation is making the old key stop working.

> Mental model: the first response should reduce access, not spread evidence.

## 🌍 Why This Matters

Secret exposure can be stressful. Teams need calm reports that say where the likely leak appeared, who owns review, what type of secret may be involved, what should happen next, and what evidence exists after redaction.

Good handoffs help developers, security staff, and operations teams work together. Bad handoffs create bigger leaks by copying raw values into tickets and logs.

## 📚 Concept Walkthrough

| Action | Plain Meaning | When It Fits |
|---|---|---|
| Redact | Hide the sensitive value | Before any report, ticket, log, or chat message |
| Rotate | Replace the secret with a new value | Planned hygiene or possible exposure |
| Revoke | Disable the old value | Confirmed or high-risk exposure |
| Delete | Remove the unsafe copy | After preserving approved evidence |
| Document | Record owner, scope, and next step | Every meaningful finding |
| Monitor | Watch for suspicious use | When the secret may have been exposed |

Beginner reports should avoid panic language. Use terms like "likely secret pattern," "owner review needed," and "recommended rotation decision."

## 💻 Code Example

```python
from __future__ import annotations

import re
from dataclasses import dataclass


SEVERITY_ORDER = {"low": 1, "medium": 2, "high": 3, "critical": 4}


@dataclass(frozen=True)
class ExposureFinding:
    finding_id: str
    owner: str
    location: str
    kind: str
    severity: str
    evidence: str


def redact_evidence(text: str) -> str:
    rules = [
        (r"(?i)(api[_-]?key\s*=\s*)['\"]?[^'\"\s]+", r"\1[REDACTED]"),
        (r"(?i)(token\s*=\s*)['\"]?[^'\"\s]+", r"\1[REDACTED]"),
        (r"(?i)(password\s*=\s*)['\"]?[^'\"\s]+", r"\1[REDACTED]"),
        (r"(?i)(authorization:\s*bearer\s+)[a-z0-9._-]+", r"\1[REDACTED]"),
    ]
    cleaned = text
    for pattern, replacement in rules:
        cleaned = re.sub(pattern, replacement, cleaned)
    return cleaned


def recommend_action(finding: ExposureFinding) -> str:
    if finding.severity in {"critical", "high"}:
        return "owner review plus rotate or revoke decision before wider sharing"
    if finding.kind in {"password", "private_key", "database_url"}:
        return "owner review and rotation plan"
    return "confirm whether value is live, then document decision"


def build_handoff(findings: list[ExposureFinding]) -> list[dict[str, str]]:
    ordered = sorted(findings, key=lambda item: (-SEVERITY_ORDER[item.severity], item.owner, item.finding_id))
    return [
        {
            "finding_id": item.finding_id,
            "owner": item.owner,
            "location": item.location,
            "kind": item.kind,
            "severity": item.severity,
            "evidence": redact_evidence(item.evidence),
            "next_step": recommend_action(item),
        }
        for item in ordered
    ]


def main() -> None:
    findings = [
        ExposureFinding("SEC-2", "platform", "ci.yml:14", "token", "high", "TOKEN=abc123456789supersecret"),
        ExposureFinding("SEC-1", "app", "settings.env:2", "password", "critical", "PASSWORD=hunter2-but-longer"),
    ]
    for item in build_handoff(findings):
        print(item)


if __name__ == "__main__":
    main()
```

The handoff keeps the useful facts: owner, location, kind, severity, redacted evidence, and next step. It does not preserve the raw value.

## ⚠️ Common Mistakes

- Copying raw secrets into ticket titles or chat messages.
- Deleting evidence before the owner has enough context to respond.
- Rotating a shared credential without checking dependent services.
- Treating a low-confidence regex match as confirmed compromise.
- Forgetting to document who owns the next action.

## 💡 Reminder

A good incident handoff tells the right people enough to act, and nobody extra enough to misuse.

## 🧼 Clean-Code Lens

- Keep redaction close to report generation.
- Sort findings so high-risk owner decisions appear first.
- Use controlled vocabularies for severity and next-step language.
- Store raw evidence only in approved, restricted systems when policy requires it.
- Test that redacted output does not contain fixture secret values.

## 🧪 Practice Tasks

1. Add a `confirmed_live` field and adjust recommendations for unconfirmed values.
2. Add a rule that private keys always need owner review, even when severity is medium.
3. Write a Markdown handoff from the example data.
4. Explain why rotation may require coordination with downstream services.
5. Create a test plan that checks no raw fixture values appear in output.

## ✅ Knowledge Check

1. Why must redaction happen before reporting?
2. What is the difference between rotation and revocation?
3. Why can deleting a leaked file be insufficient?
4. What facts should a safe handoff include?
5. Why should report language avoid claiming more than the evidence proves?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: secondary exposure, ticket systems, logs, screenshots
END

QUESTION 2
BEGIN
  CONSIDER: new value, old value disabled, emergency response
END

QUESTION 3
BEGIN
  CONSIDER: history, copies, forks, caches, already exposed value
END

QUESTION 4
BEGIN
  CONSIDER: owner, location, kind, severity, redacted evidence, next step
END

QUESTION 5
BEGIN
  CONSIDER: confidence, owner review, legal and team trust
END
```

## 🔗 Resources

- [Python 3.14 `re`](https://docs.python.org/3.14/library/re.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

## 🧭 Takeaways

- Redaction is part of the first response, not a cosmetic final step.
- Rotation and revocation are access decisions, not just code cleanup.
- Handoffs should be specific, neutral, and restricted to useful facts.
- Tests should prove that reports do not leak the secrets they detect.
