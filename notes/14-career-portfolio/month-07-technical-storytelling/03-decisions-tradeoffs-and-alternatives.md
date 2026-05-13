# 03 - Decisions, Tradeoffs, and Alternatives

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why engineering decisions belong in a project case study.
- Describe tradeoffs without apologizing for reasonable limits.
- Compare alternatives in a beginner-friendly way.
- Use Python to organize decision records for a case study.
- Avoid pretending every choice was the only possible choice.

## 🧠 Layman Explanation

A decision is a choice you made. A tradeoff is what you gained and what you gave up. An alternative is another choice you considered.

For example, choosing local JSON files might make a beginner project easier to run, but it gives up multi-user database features. That is not automatically bad. It is a tradeoff.

> Mental model: reviewers trust decisions more when they can see what you considered and what you accepted.

## 🌍 Why This Matters

Professional engineers are judged by more than whether code runs. They are judged by whether their choices fit the problem, risk, team, data, and maintenance needs.

In a portfolio case study, decision writing shows:

- practical judgment,
- awareness of alternatives,
- understanding of cost,
- ability to explain limits,
- readiness for code review discussions.

This does not require advanced architecture language. It requires clear reasoning.

## 📚 Concept Walkthrough

| Decision Field | Purpose | Example |
|---|---|---|
| Choice | What you selected | "Use local JSON files" |
| Reason | Why it fit | "Beginner-friendly and easy to inspect" |
| Tradeoff | What it costs | "No concurrent multi-user writes" |
| Alternative | What else existed | "SQLite database" |
| Review note | What to revisit later | "Move to SQLite if records grow" |

## 💻 Code Example

This example turns decision records into a readable Markdown section for a fictional case study.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class DecisionRecord:
    choice: str
    reason: str
    tradeoff: str
    alternative: str
    revisit_when: str


def review_decision(decision: DecisionRecord) -> list[str]:
    findings: list[str] = []
    if len(decision.choice.split()) < 3:
        findings.append("choice needs a clear action")
    if len(decision.reason.split()) < 6:
        findings.append("reason needs project context")
    if len(decision.tradeoff.split()) < 6:
        findings.append("tradeoff needs a real cost")
    if len(decision.alternative.split()) < 3:
        findings.append("alternative needs another viable option")
    if len(decision.revisit_when.split()) < 5:
        findings.append("revisit condition needs a trigger")
    return findings


def render_decisions(decisions: tuple[DecisionRecord, ...]) -> str:
    lines = ["## Decisions and Tradeoffs", ""]
    for index, decision in enumerate(decisions, start=1):
        lines.extend(
            [
                f"### Decision {index}: {decision.choice}",
                f"- Reason: {decision.reason}",
                f"- Tradeoff: {decision.tradeoff}",
                f"- Alternative considered: {decision.alternative}",
                f"- Revisit when: {decision.revisit_when}",
                "",
            ]
        )
    return "\n".join(lines).strip()


decisions = (
    DecisionRecord(
        choice="Use local JSON storage",
        reason="The learner can inspect the saved records without installing a database.",
        tradeoff="The design is not suitable for simultaneous multi-user writes.",
        alternative="Use SQLite with a small repository layer.",
        revisit_when="The project needs search, transactions, or many saved records.",
    ),
)

print(review_decision(decisions[0]))
print(render_decisions(decisions))
```

Decision sections should sound calm and specific. They should not sound like excuses.

## ⚠️ Common Mistakes

- Saying "I used this because it was easy" without explaining fit.
- Listing tools without describing tradeoffs.
- Hiding alternatives because they were not implemented.
- Claiming a beginner choice is production-grade.
- Using architecture buzzwords that the project does not demonstrate.

## 💡 Reminder

An honest tradeoff can make a project look stronger because it shows judgment.

## 🧼 Clean-Code Lens

- Model decision records with explicit fields.
- Keep rendering separate from validation.
- Write findings as action-oriented review notes.
- Do not mix private project notes into public case-study text.
- Keep alternatives realistic for the learner's current level.

## 🧪 Practice Tasks

1. Write one decision record for using `pathlib` instead of manual path strings.
2. Add a tradeoff for a local-only generated report.
3. Add an alternative you considered but did not build.
4. Write a revisit condition that would justify changing the design.
5. Review whether your wording sounds like reasoning or advertising.

## ✅ Knowledge Check

1. What is a tradeoff?
2. Why should a case study include alternatives?
3. Why is "because it was easy" not enough by itself?
4. What makes a revisit condition useful?
5. How can decision records help in interviews?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: gain, cost, accepted limitation
END

QUESTION 2
BEGIN
  CONSIDER: judgment, comparison, not only one path
END

QUESTION 3
BEGIN
  CONSIDER: context, learner fit, maintainability, inspection
END

QUESTION 4
BEGIN
  CONSIDER: trigger, data growth, users, performance, safety
END

QUESTION 5
BEGIN
  CONSIDER: explain choices, discuss limits, answer why questions
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [GitHub Docs: Best practices for GitHub Docs](https://docs.github.com/en/contributing/writing-for-github-docs/best-practices-for-github-docs)

## 🧭 Takeaways

- Decision writing shows engineering judgment.
- Tradeoffs are expected, especially in beginner projects.
- Alternatives make your reasoning visible.
- Revisit conditions show that you know when the design should evolve.

