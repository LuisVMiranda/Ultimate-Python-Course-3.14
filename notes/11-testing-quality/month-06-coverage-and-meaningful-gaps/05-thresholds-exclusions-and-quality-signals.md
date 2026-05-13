# Thresholds Exclusions And Quality Signals

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain coverage thresholds without treating them as magic.
- Use exclusions carefully and honestly.
- Combine coverage with other quality signals.
- Avoid hiding risky code from reports.

## 🧠 Layman Explanation

A coverage threshold is like a minimum grade for test execution. It can stop a project from sliding backward, but it cannot tell you whether the test suite is thoughtful.

An exclusion is a note that says, "Do not count this code in the report." That can be reasonable for a defensive `if __name__ == "__main__"` block or unreachable platform fallback. It becomes dangerous when teams use exclusions to hide hard behavior.

> Key mental model: thresholds guard the floor; they do not define excellence.

## 🌍 Why This Matters

CI systems often fail builds when coverage drops below a chosen number. That can be helpful, but the number should support quality conversations instead of replacing them.

Teams also use exclusions for code that is not practical to test directly. Honest exclusions are documented and rare. Suspicious exclusions hide exactly the behavior users need protected.

## 📚 Concept Walkthrough

| Signal | What It Helps With | What It Cannot Prove |
|---|---|---|
| Coverage threshold | Prevents large untested additions | Assertion quality |
| Branch coverage | Highlights missing decisions | Correct expected values |
| Review checklist | Adds human risk judgment | Automatic execution data |
| Mutation or bug history | Reveals weak tests | Full system correctness |
| Exclusions | Removes noise from reports | Safety of hidden behavior |

Coverage should sit beside test names, assertion quality, bug history, code review, and risk assessment.

## 💻 Code Example

This example evaluates a simple quality gate from already-known signals. It does not pretend the coverage number is enough.

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class QualitySnapshot:
    line_coverage: float
    branch_coverage: float
    high_risk_gaps: int
    weak_assertion_notes: int


def evaluate_quality_gate(snapshot: QualitySnapshot) -> str:
    if snapshot.high_risk_gaps > 0:
        return "block: high-risk coverage gaps need review"
    if snapshot.weak_assertion_notes > 2:
        return "block: assertions need strengthening"
    if snapshot.line_coverage < 85.0:
        return "block: line coverage below team floor"
    if snapshot.branch_coverage < 75.0:
        return "review: branch coverage below target"
    return "pass: coverage signals are acceptable"


def test_blocks_high_risk_gap_even_with_high_coverage() -> None:
    snapshot = QualitySnapshot(
        line_coverage=98.0,
        branch_coverage=92.0,
        high_risk_gaps=1,
        weak_assertion_notes=0,
    )

    assert evaluate_quality_gate(snapshot).startswith("block")


def test_passes_when_signals_are_healthy() -> None:
    snapshot = QualitySnapshot(
        line_coverage=90.0,
        branch_coverage=80.0,
        high_risk_gaps=0,
        weak_assertion_notes=1,
    )

    assert evaluate_quality_gate(snapshot) == "pass: coverage signals are acceptable"
```

The important idea is not the exact threshold. It is the order: high-risk gaps and weak assertions can block a change even when the coverage percentage looks strong.

## ⚠️ Common Mistakes

- Setting a threshold so high that people game the number.
- Setting a threshold so low that it never catches regressions.
- Excluding difficult code instead of designing it for tests.
- Forgetting branch coverage for decision-heavy modules.
- Treating coverage as the only quality signal in review.

## 💡 Reminder

A threshold is a guardrail. It should support engineering judgment, not replace it.

## 🧼 Clean-Code Lens

- Keep exclusions visible and justified.
- Prefer refactoring hard-to-test code over hiding it.
- Use thresholds to prevent backsliding.
- Review assertion strength when coverage rises quickly.
- Combine coverage with static checks, test readability, and bug history.

## 🧪 Practice Tasks

1. Change the line coverage floor to `90.0` and update the tests.
2. Add a `security_review_notes` field and make it block the gate.
3. Write an example of an honest exclusion.
4. Write an example of a suspicious exclusion.
5. Explain why branch coverage might matter more in a decision-heavy module.

## ✅ Knowledge Check

1. What is a coverage threshold meant to prevent?
2. Why can high coverage still fail the quality gate in the example?
3. When is an exclusion reasonable?
4. Why should exclusions be rare and documented?
5. Which other signals should be reviewed beside coverage?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: backsliding, untested additions, minimum floor
END

CHECK 2
BEGIN
  KEYWORDS: high-risk gaps, weak assertions, percentage not enough
END

CHECK 3
BEGIN
  KEYWORDS: defensive main guard, unreachable platform fallback, documented
END

CHECK 4
BEGIN
  KEYWORDS: hiding risk, hard path, lack of explanation
END

CHECK 5
BEGIN
  KEYWORDS: review, static checks, bug history, assertion quality
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: trace](https://docs.python.org/3.14/library/trace.html)
- [Coverage.py documentation: excluding code](https://coverage.readthedocs.io/en/latest/excluding.html)
- [Coverage.py documentation: branch coverage](https://coverage.readthedocs.io/en/latest/branch.html)

## 🧭 Takeaways

- Thresholds prevent backsliding but do not prove quality.
- Exclusions should be rare, visible, and justified.
- High-risk gaps can outweigh a strong percentage.
- Coverage belongs inside a broader quality review.
