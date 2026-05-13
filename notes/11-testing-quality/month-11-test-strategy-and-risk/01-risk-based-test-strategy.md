# Risk-Based Test Strategy

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain risk-based test strategy in everyday language.
- Score features by likelihood, impact, and confidence gap.
- Turn risk notes into a prioritized test list.
- Avoid spending most test effort on low-impact behavior.

## 🧠 Layman Explanation

Imagine packing for a trip. You do not give every item the same attention. A missing toothbrush is annoying. A missing passport can stop the trip. Testing works the same way: a professional tester does not test everything equally. They protect the parts where failure would hurt most.

Risk-based testing is the habit of asking, "What could go wrong, how bad would it be, and how unsure are we?"

> Key mental model: test effort should follow risk, not file order.

## 🌍 Why This Matters

Real teams have deadlines. A small team cannot write every possible test before shipping, so it needs a strategy. Strategy does not mean ignoring quality. It means spending attention where the project has the most business, safety, privacy, or reliability risk.

In job-market terms, this is what separates "I wrote tests" from "I protected the product." Employers want developers who can explain why a payment calculation, login flow, medical note, deployment script, or customer-data export deserves stronger testing than a button label.

## 📚 Concept Walkthrough

| Term | Plain Meaning | Practical Use |
|---|---|---|
| Likelihood | How likely the failure is | New code, complex logic, many edge cases |
| Impact | How much damage the failure causes | Money loss, data leak, outage, lost work |
| Confidence gap | How unsure the team is | Weak specs, new library, few examples |
| Risk score | A sorting signal, not a truth machine | Prioritize discussion and tests |
| Mitigation | A way to reduce risk | Tests, review, monitoring, simpler design |

Risk scoring is not perfect math. It is a structured conversation. If two teammates disagree about impact, that disagreement is useful evidence.

## 💻 Code Example

This example turns feature notes into a prioritized test backlog. It uses fictional support-app features and local data only.

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FeatureRisk:
    name: str
    likelihood: int
    impact: int
    confidence_gap: int
    sensitive_data: bool = False


@dataclass(frozen=True)
class TestPriority:
    feature: str
    score: int
    suggested_focus: str


def validate_score(value: int, field_name: str) -> None:
    if value < 1 or value > 5:
        raise ValueError(f"{field_name} must be between 1 and 5")


def calculate_risk_score(feature: FeatureRisk) -> int:
    validate_score(feature.likelihood, "likelihood")
    validate_score(feature.impact, "impact")
    validate_score(feature.confidence_gap, "confidence_gap")

    base_score = feature.likelihood * feature.impact + feature.confidence_gap
    if feature.sensitive_data:
        return base_score + 5
    return base_score


def suggest_focus(feature: FeatureRisk) -> str:
    if feature.sensitive_data:
        return "privacy and permission tests"
    if feature.impact >= 4:
        return "critical workflow and regression tests"
    if feature.confidence_gap >= 4:
        return "exploratory checks and edge examples"
    return "basic unit checks"


def prioritize_features(features: list[FeatureRisk]) -> list[TestPriority]:
    priorities = [
        TestPriority(
            feature=feature.name,
            score=calculate_risk_score(feature),
            suggested_focus=suggest_focus(feature),
        )
        for feature in features
    ]
    return sorted(priorities, key=lambda item: item.score, reverse=True)


def demo() -> None:
    features = [
        FeatureRisk("export support tickets", likelihood=3, impact=5, confidence_gap=3, sensitive_data=True),
        FeatureRisk("sort public FAQ articles", likelihood=2, impact=2, confidence_gap=2),
        FeatureRisk("assign urgent tickets", likelihood=4, impact=4, confidence_gap=4),
    ]

    for priority in prioritize_features(features):
        print(f"{priority.score}: {priority.feature} -> {priority.suggested_focus}")


if __name__ == "__main__":
    demo()
```

## ⚠️ Common Mistakes

- Treating every feature as equally risky.
- Using a risk score as a final answer instead of a discussion aid.
- Ignoring sensitive data because the code looks simple.
- Testing implementation details before user-visible outcomes.
- Forgetting confidence gaps when a feature is new or poorly understood.

## 💡 Reminder

Risk-based testing is a prioritization habit. It does not excuse careless testing; it helps you decide what deserves deeper work first.

## 🧼 Clean-Code Lens

- Keep risk inputs explicit and reviewable.
- Use small scoring functions so assumptions are easy to challenge.
- Avoid hidden multipliers that make the plan hard to explain.
- Treat sensitive data as a first-class risk signal.
- Separate scoring from the final human decision.

## 🧪 Practice Tasks

1. Add a `user_count` field and increase priority when many users are affected.
2. Add a feature called `"delete archived ticket"` and choose realistic scores.
3. Change the sort order to break ties by feature name.
4. Write a short note explaining why the FAQ sort feature is lower priority.
5. Add a validation test for an invalid likelihood score.

## ✅ Knowledge Check

1. What are the three main inputs used in this lesson's risk score?
2. Why does sensitive data raise priority even when the feature seems simple?
3. Why should a risk score start a conversation instead of ending one?
4. Which feature in the demo is least risky, and why?
5. What is a confidence gap?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: likelihood, impact, confidence gap
END

CHECK 2
BEGIN
  KEYWORDS: privacy, permissions, leak impact
END

CHECK 3
BEGIN
  KEYWORDS: judgment, assumptions, team review
END

CHECK 4
BEGIN
  KEYWORDS: public FAQ, low impact, low uncertainty
END

CHECK 5
BEGIN
  KEYWORDS: uncertainty, weak evidence, new behavior
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official pytest documentation: how to write assertions](https://docs.pytest.org/en/stable/how-to/assert.html)
- [OWASP Web Security Testing Guide](https://owasp.org/www-project-web-security-testing-guide/)

## 🧭 Takeaways

- Test planning starts with risk, not habit.
- Likelihood, impact, and uncertainty help teams compare work.
- Sensitive data deserves explicit attention.
- A simple scoring model is useful only when humans can inspect it.
