# 04 - Risk Rating, Controls, and Prioritization

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain risk rating without pretending it is exact math.
- Use impact, likelihood, and confidence to prioritize review work.
- Connect STRIDE-style threat prompts to defensive controls.
- Write review findings that include evidence and next steps.
- Use Python to sort threat-model findings into a practical queue.

## 🧠 Layman Explanation

Risk rating is deciding what to fix or review first. It is not a crystal ball. It is a disciplined way to say, "This issue could hurt more, seems more likely, and we have enough confidence to act."

Threat modeling should help a team choose work. If every finding is "critical," the report is not useful.

> Mental model: prioritization is a steering wheel, not a courtroom verdict.

## 🌍 Why This Matters

Real engineering teams have limited time. A good threat model separates urgent missing controls from lower-priority cleanup. It also records uncertainty so future reviewers know which assumptions need more evidence.

For Python apps, common high-priority areas include authentication, authorization, file handling, secrets, user-supplied HTML, SQL/data access, job queues, shell boundaries, and admin operations.

## 📚 Concept Walkthrough

| Field | Meaning | Example |
|---|---|---|
| Category | Threat prompt or security property | Spoofing, tampering, information disclosure |
| Impact | Harm if the scenario happens | Account takeover, data exposure |
| Likelihood | How plausible it seems | Public endpoint with weak control |
| Confidence | How much evidence supports the rating | Confirmed design note versus assumption |
| Control | Defensive measure | Ownership check, signed token, size limit |
| Next step | Concrete review action | Add test, inspect route, document decision |

The STRIDE categories can help brainstorming, but the final output should still be tied to the app's real assets, actors, data flows, and controls.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


SCORES = {"low": 1, "medium": 2, "high": 3}


@dataclass(frozen=True)
class ThreatFinding:
    finding_id: str
    category: str
    scenario: str
    impact: str
    likelihood: str
    confidence: str
    control: str
    next_step: str


def priority_score(finding: ThreatFinding) -> int:
    try:
        impact = SCORES[finding.impact]
        likelihood = SCORES[finding.likelihood]
        confidence = SCORES[finding.confidence]
    except KeyError as exc:
        raise ValueError(f"unsupported rating: {exc.args[0]}") from exc
    return impact * 3 + likelihood * 2 + confidence


def prioritize_findings(findings: list[ThreatFinding]) -> list[ThreatFinding]:
    return sorted(findings, key=lambda item: (-priority_score(item), item.finding_id))


if __name__ == "__main__":
    findings = [
        ThreatFinding(
            "T1",
            "Information Disclosure",
            "Error responses may reveal whether an account exists.",
            "medium",
            "medium",
            "medium",
            "Generic public error messages",
            "Add regression test for login and reset responses.",
        ),
        ThreatFinding(
            "T2",
            "Elevation of Privilege",
            "A user may request another user's invoice by ID.",
            "high",
            "high",
            "medium",
            "Ownership authorization check",
            "Review route handler and add authorization tests.",
        ),
    ]
    for item in prioritize_findings(findings):
        print(f"{item.finding_id}: score={priority_score(item)} next={item.next_step}")
```

The score is intentionally simple. It creates a consistent queue, not a guarantee about real-world attacker behavior.

## ⚠️ Common Mistakes

- Treating risk scores as scientific proof.
- Rating everything high to get attention.
- Forgetting confidence and presenting assumptions as facts.
- Listing controls without saying whether they exist, are planned, or need review.
- Writing next steps that are too vague to assign.
- Ignoring low-risk items that are cheap and important to fix.

## 💡 Reminder

A finding is useful when a teammate can understand the scenario, the concern, the control, and the next action.

## 🧼 Clean-Code Lens

- Keep rating vocabularies small and explicit.
- Raise errors for unsupported ratings.
- Sort findings deterministically so reports are stable.
- Keep scoring separate from report rendering.
- Preserve uncertainty instead of hiding it in the score.

## 🧪 Practice Tasks

1. Add a `status` field with values `missing`, `planned`, and `implemented`.
2. Add a `cheap_fix` boolean that boosts easy fixes slightly.
3. Create three findings for a file upload feature.
4. Add validation that `next_step` must start with an action verb.
5. Generate a Markdown table from prioritized findings.

## ✅ Knowledge Check

1. Why is risk rating not exact math?
2. What does confidence add to a threat-model finding?
3. Why should every finding include a next step?
4. How can STRIDE help without replacing app-specific thinking?
5. Why is deterministic sorting useful in reports?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: estimates, assumptions, changing context, human judgment
END

CHECK 2
BEGIN
  CONSIDER: evidence strength, uncertainty, follow-up review
END

CHECK 3
BEGIN
  CONSIDER: assignable work, test, review, mitigation
END

CHECK 4
BEGIN
  CONSIDER: prompt categories, real assets, real flows, controls
END

CHECK 5
BEGIN
  CONSIDER: repeatable output, diff-friendly, review stability
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses`](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 sorting HOWTO](https://docs.python.org/3.14/howto/sorting.html)
- [OWASP Threat Modeling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)
- [OWASP Threat Modeling Process: determine threats and mitigations](https://owasp.org/www-community/Threat_Modeling_Process)

## 🧭 Takeaways

- Risk ratings guide prioritization; they do not prove exploitation.
- Useful findings combine scenario, rating, confidence, control, and next step.
- Stable, transparent scoring makes security review easier to repeat.
