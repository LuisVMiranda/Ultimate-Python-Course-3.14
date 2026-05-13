# Incident Support Mental Models And Safety Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain incident support automation in plain language.
- Separate response roles, evidence, timeline facts, and guesses.
- Classify incidents with a small severity policy.
- Identify safety boundaries for scripts used during stressful events.

## 🧠 Layman Explanation

An incident is like a kitchen fire in a busy restaurant. The first job is not to redesign the kitchen. The first job is to protect people, understand what is burning, keep notes, and avoid making the fire spread.

Incident support automation helps responders gather the same basic facts every time: what changed, what failed, when it happened, what evidence exists, and what still needs a human decision.

> Key mental model: during an incident, automation should collect and clarify evidence, not improvise risky fixes.

## 🌍 Why This Matters

Production incidents are common in real engineering work. A beginner may not be the incident commander, but they may be asked to gather logs, run a safe diagnostic command, package evidence, or prepare a handoff for the next responder.

Professional incident tools must be cautious because they often touch private logs, service names, hostnames, deployment versions, customer-impact notes, and operational decisions. A script that reads too much, leaks secrets, or hides uncertainty can damage trust.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Incident | An unplanned event hurting reliability, security, data, or users | Payment API errors after a release |
| Severity | A shared label for impact and urgency | `sev1`, `sev2`, `sev3`, `sev4` |
| Evidence | Facts captured from logs, checks, reports, and operator notes | Redacted service log lines |
| Timeline | Ordered list of known events | Deployment at 10:05, errors rise at 10:07 |
| Boundary | A rule that limits script behavior | Read only the incident fixture folder |

Incident support scripts should make human coordination easier. They should not hide missing evidence, invent root causes, or run destructive commands during practice.

## 💻 Code Example

```python
from __future__ import annotations

import unittest
from dataclasses import dataclass


SEVERITY_RULES = {
    "sev1": "critical user impact or active security risk",
    "sev2": "major feature unavailable for many users",
    "sev3": "limited user impact or degraded internal workflow",
    "sev4": "minor issue, follow-up, or low-risk investigation",
}


@dataclass(frozen=True)
class IncidentIntake:
    incident_id: str
    severity: str
    service: str
    reporter: str
    summary: str


def validate_incident_intake(intake: IncidentIntake) -> list[str]:
    errors: list[str] = []
    if not intake.incident_id.startswith("INC-"):
        errors.append("incident_id must start with INC-")
    if intake.severity not in SEVERITY_RULES:
        errors.append("severity must be sev1, sev2, sev3, or sev4")
    if not intake.service.replace("-", "").isalnum():
        errors.append("service must use letters, numbers, and hyphens")
    if "@" not in intake.reporter:
        errors.append("reporter must identify a reachable contact")
    if len(intake.summary.strip()) < 12:
        errors.append("summary must describe observable impact")
    return errors


def build_response_frame(intake: IncidentIntake) -> dict[str, str]:
    errors = validate_incident_intake(intake)
    if errors:
        return {"status": "blocked", "next_step": "; ".join(errors)}
    return {
        "status": "ready",
        "severity_meaning": SEVERITY_RULES[intake.severity],
        "next_step": "collect bounded evidence before proposing a fix",
    }


class IncidentIntakeTests(unittest.TestCase):
    def test_valid_intake_builds_ready_frame(self) -> None:
        intake = IncidentIntake(
            incident_id="INC-2026-0504",
            severity="sev2",
            service="checkout-api",
            reporter="ops@example.com",
            summary="Checkout requests return elevated errors",
        )
        frame = build_response_frame(intake)
        self.assertEqual(frame["status"], "ready")
        self.assertIn("bounded evidence", frame["next_step"])

    def test_invalid_intake_blocks_collection(self) -> None:
        intake = IncidentIntake(
            incident_id="ticket-1",
            severity="urgent",
            service="checkout_api",
            reporter="ops",
            summary="bad",
        )
        frame = build_response_frame(intake)
        self.assertEqual(frame["status"], "blocked")
        self.assertIn("severity", frame["next_step"])


if __name__ == "__main__":
    unittest.main()
```

This example does not solve an incident. It creates a safe intake frame: validate the basics, state the meaning of severity, and guide the responder toward evidence collection.

## ⚠️ Common Mistakes

- Treating a severity label as a root-cause diagnosis.
- Running broad filesystem or shell collection before defining scope.
- Mixing guesses and facts in the same incident note.
- Capturing private emails, tokens, hostnames, or customer data without redaction.
- Making a script apply fixes when it was only reviewed as a collector.

## 💡 Reminder

An incident support script earns trust by being narrow, predictable, and honest about what it does not know.

## 🧼 Clean-Code Lens

- Keep validation separate from collection.
- Use explicit severity values instead of free-form urgency words.
- Return structured status values that tests can assert.
- Avoid hidden global state that changes between runs.
- Keep output language factual and action-oriented.

## 🧪 Practice Tasks

1. Add a `created_by` field and require it to contain a team name.
2. Add a rule that `sev1` incidents require a short business-impact phrase.
3. Add a `needs_security_review` function for incidents mentioning credentials or authentication.
4. Write a table that maps each severity to expected responder urgency.
5. Add one test for a valid `sev4` follow-up incident.

## ✅ Knowledge Check

1. Why should incident automation collect evidence before suggesting a fix?
2. What is the difference between an incident summary and a root-cause statement?
3. Why does the example reject free-form severity values?
4. What private details should a beginner watch for in incident notes?
5. Which function would you change first to add a security-review rule?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: evidence first, facts versus guesses, shared severity vocabulary
  CONSIDER: private logs, hostnames, tokens, reporter identity
  CONSIDER: validate_incident_intake or a separate review helper
  WATCH: do not let intake validation become automatic remediation
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Google SRE Book: Managing Incidents](https://sre.google/sre-book/managing-incidents/)

## 🧭 Takeaways

- Incident support automation should reduce confusion without increasing risk.
- Severity labels are coordination tools, not proof of cause.
- Safe scripts validate scope before they collect evidence.

