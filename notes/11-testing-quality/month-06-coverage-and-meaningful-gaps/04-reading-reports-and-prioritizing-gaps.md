# Reading Reports And Prioritizing Gaps

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Read a basic coverage report without panic.
- Decide which missing lines deserve tests first.
- Separate low-risk display gaps from high-risk behavior gaps.
- Write a useful review note from a coverage finding.

## 🧠 Layman Explanation

A coverage report is a checklist with highlighted blanks. Some blanks are serious, like an emergency exit nobody checked. Others are less important, like a decorative label that appears only in a demo.

Your job is not to fill every blank blindly. Your job is to decide which blanks could hurt users, data, money, privacy, or future maintainability.

> Key mental model: prioritize gaps by risk, not by embarrassment.

## 🌍 Why This Matters

In real work, deadlines exist. You will often find more possible tests than you can write immediately. Coverage reports help triage that work.

A professional review should say more than "coverage is low." It should identify a specific untested behavior and explain why it matters.

## 📚 Concept Walkthrough

| Missing Area | Priority | Reason |
|---|---|---|
| Input validation | High | Prevents unsafe or corrupted behavior |
| Error handling | High | Protects recovery and user trust |
| Boundary calculations | High | Often causes subtle business bugs |
| Formatting-only output | Medium or low | Useful, but usually less dangerous |
| Demo-only print lines | Low | May not deserve a test if production behavior is elsewhere |

Coverage tools can show file names, percentages, and missing line numbers. The next step is to read the missing code and classify the risk.

## 💻 Code Example

This example turns coverage findings into review priorities.

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CoverageGap:
    file_path: str
    line: int
    kind: str
    description: str


def prioritize_gap(gap: CoverageGap) -> str:
    high_risk_kinds = {"validation", "security", "privacy", "money", "error"}
    medium_risk_kinds = {"boundary", "state", "serialization"}

    if gap.kind in high_risk_kinds:
        return "high"
    if gap.kind in medium_risk_kinds:
        return "medium"
    return "low"


def make_review_note(gap: CoverageGap) -> str:
    priority = prioritize_gap(gap)
    return (
        f"{priority.upper()}: {gap.file_path}:{gap.line} has untested "
        f"{gap.kind} behavior - {gap.description}"
    )


def test_prioritizes_privacy_gap_as_high() -> None:
    gap = CoverageGap(
        "support/reporting.py",
        42,
        "privacy",
        "redaction branch does not run in tests",
    )

    assert prioritize_gap(gap) == "high"
    assert "redaction" in make_review_note(gap)


def test_prioritizes_display_gap_as_low() -> None:
    gap = CoverageGap("support/demo.py", 10, "display", "demo banner not tested")

    assert prioritize_gap(gap) == "low"
```

The code is intentionally simple. The main professional habit is the review process: describe the missing behavior, classify the risk, and decide the next test.

## ⚠️ Common Mistakes

- Treating every uncovered line as equally important.
- Ignoring a missing exception path because the total percentage looks good.
- Writing vague review notes such as "add more tests."
- Publishing raw reports that reveal workstation paths.
- Skipping human code review because a tool produced a number.

## 💡 Reminder

The best next test is often the one that protects the most important untested promise.

## 🧼 Clean-Code Lens

- Keep coverage review notes tied to specific behavior.
- Avoid shaming language in code review; focus on risk.
- Prefer small tests that prove one missing promise.
- Sanitize report paths before sharing outside the team.
- Track deferred gaps explicitly if you choose not to test them now.

## 🧪 Practice Tasks

1. Add `"authentication"` to the high-risk kinds and explain why.
2. Create a gap for an untested currency rounding branch.
3. Write a review note for a low-risk missing demo line.
4. Sort three gaps by priority before choosing a test.
5. Explain when you might defer a low-risk gap.

## ✅ Knowledge Check

1. Why should coverage gaps be prioritized?
2. What makes privacy and validation gaps high priority?
3. Why is "add more tests" a weak review note?
4. What information might need sanitizing in a coverage report?
5. What should you record when deferring a known gap?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: limited time, risk, impact
END

CHECK 2
BEGIN
  KEYWORDS: data exposure, unsafe input, user trust
END

CHECK 3
BEGIN
  KEYWORDS: vague, no behavior, no line, no risk
END

CHECK 4
BEGIN
  KEYWORDS: local paths, usernames, project names, private files
END

CHECK 5
BEGIN
  KEYWORDS: reason, owner, future task, risk accepted
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: trace](https://docs.python.org/3.14/library/trace.html)
- [Coverage.py documentation: reports](https://coverage.readthedocs.io/en/latest/commands/cmd_report.html)
- [Official pytest documentation: good integration practices](https://docs.pytest.org/en/stable/explanation/goodpractices.html)

## 🧭 Takeaways

- Missing lines are clues, not automatic emergencies.
- Prioritize gaps that protect correctness, safety, and trust.
- A useful review note names behavior and risk.
- Coverage reports still require human judgment.
