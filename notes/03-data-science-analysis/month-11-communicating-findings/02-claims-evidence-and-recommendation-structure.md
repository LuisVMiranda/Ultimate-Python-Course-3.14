# Claims, Evidence, And Recommendation Structure

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Separate claims, evidence, recommendations, and next actions.
- Validate that a recommendation has enough supporting evidence.
- Build structured finding objects from aggregate data.
- Avoid unsupported claims and misleading certainty.
- Review a finding for safety before publishing it.

## 🧠 Layman Explanation

A good finding is like a courtroom argument. The claim says what you believe. The evidence shows why. The recommendation says what should happen. The limitation says what the evidence does not prove.

If any piece is missing, the reader may trust the wrong thing. A claim without evidence becomes an opinion. Evidence without a recommendation becomes trivia. A recommendation without limitations can become risky.

> Key mental model: every professional finding needs a claim, evidence, recommendation, and boundary.

## 🌍 Why This Matters

Stakeholders often remember the headline, not the whole analysis. That makes your structure important. If the headline overstates the evidence, the team may make a bad decision. If the evidence is buried, the team may ignore a real risk.

Professional analysts make findings reviewable. A reviewer should be able to point to the metric, count, threshold, source, and limitation behind each recommendation.

## 📚 Concept Walkthrough

| Piece | Question It Answers | Example |
|---|---|---|
| Claim | What did we find? | Enterprise accounts have slower replies |
| Evidence | What supports it? | Median reply time is 7.4 hours versus 3.1 overall |
| Recommendation | What should we do? | Review enterprise routing this week |
| Limitation | What should we not assume? | Ticket complexity was not measured |
| Next action | How does work continue? | Audit 20 recent enterprise tickets |

A finding should be short enough to read quickly and structured enough to audit later.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Finding:
    claim: str
    evidence: str
    recommendation: str
    limitation: str
    next_action: str


def validate_finding(finding: Finding) -> None:
    fields = {
        "claim": finding.claim,
        "evidence": finding.evidence,
        "recommendation": finding.recommendation,
        "limitation": finding.limitation,
        "next_action": finding.next_action,
    }
    missing = [name for name, value in fields.items() if not value.strip()]
    if missing:
        raise ValueError(f"Finding is missing required fields: {missing}")

    risky_words = ["prove", "guarantee", "always", "never"]
    lowered = f"{finding.claim} {finding.recommendation}".lower()
    used_risky_words = [word for word in risky_words if word in lowered]
    if used_risky_words:
        raise ValueError(f"Use more careful wording instead of: {used_risky_words}")


def format_finding(finding: Finding) -> str:
    validate_finding(finding)
    return (
        f"Finding: {finding.claim}\n"
        f"Evidence: {finding.evidence}\n"
        f"Recommendation: {finding.recommendation}\n"
        f"Limitation: {finding.limitation}\n"
        f"Next action: {finding.next_action}"
    )


finding = Finding(
    claim="Enterprise accounts are seeing slower support replies than the overall queue.",
    evidence="Median reply time is 7.4 hours for enterprise accounts versus 3.1 hours overall.",
    recommendation="Review enterprise routing rules before adding new automation.",
    limitation="The analysis does not measure ticket complexity or agent availability.",
    next_action="Sample 20 recent enterprise tickets and label the root cause.",
)

print(format_finding(finding))
```

This example blocks empty findings and overconfident wording. That is not just grammar; it is decision safety.

## ⚠️ Common Mistakes

- Turning a correlation into a cause without evidence.
- Saying "prove" when the analysis only supports "suggests."
- Recommending action without a next verification step.
- Using a metric without explaining its source or denominator.
- Forgetting to state what the data cannot answer.

## 💡 Reminder

If you cannot write the evidence in one sentence, the claim may not be ready for an executive brief.

## 🧼 Clean-Code Lens

- Use a structured object for findings so required fields are explicit.
- Validate empty strings before formatting final prose.
- Keep risky language checks simple and reviewable.
- Store evidence and limitation beside the claim they support.
- Avoid hidden mutation in formatting functions.

## 🧪 Practice Tasks

1. Create a finding about a falling conversion rate using claim, evidence, recommendation, limitation, and next action.
2. Add `"obviously"` and `"certainly"` to the risky word list.
3. Rewrite a finding that says "discounts caused churn to fall" into careful language.
4. Add a `source` field to the `Finding` dataclass.
5. Explain why a limitation can increase trust instead of weakening the brief.

## ✅ Knowledge Check

1. What makes a claim different from evidence?
2. Why is "prove" risky in many analysis briefs?
3. What does a recommendation add that a metric does not?
4. Why should limitations be near the finding?
5. What code habit makes finding review easier?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: claim, metric support, careful language, next action, limitation
  WATCH: cause requires stronger design than simple comparison
END

PRACTICE
BEGIN
  STRUCTURE: finding fields, source, cautious verbs
  REVIEW: denominator, segment, source, boundary
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: exceptions](https://docs.python.org/3.14/tutorial/errors.html)
- [pandas user guide: Group by split-apply-combine](https://pandas.pydata.org/pandas-docs/stable/user_guide/groupby.html)

## 🧭 Takeaways

- A finding should connect claim, evidence, recommendation, limitation, and action.
- Careful wording protects readers from false certainty.
- Structured finding objects make analysis communication easier to test and review.
