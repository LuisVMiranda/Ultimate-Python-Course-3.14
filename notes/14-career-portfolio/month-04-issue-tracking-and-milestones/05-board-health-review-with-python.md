# 05 - Board Health Review With Python

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Turn board-quality expectations into a repeatable Python review.
- Validate issue counts, blocked markers, labels, milestones, and acceptance checks.
- Write a local JSON board-health report.
- Explain the limits of automated project-management checks.
- Keep review output safe for portfolio use.

## 🧠 Layman Explanation

A board-health review is like checking your backpack before leaving for class. It does not prove you will succeed, but it catches obvious omissions: missing notebook, missing charger, missing assignment.

Python can do the same for a project board. It can say: "This issue has no milestone," "This done item has no evidence," or "This public issue contains a blocked private marker."

> Mental model: automation catches missing structure; humans still judge whether the work is meaningful.

## 🌍 Why This Matters

Professional planning often includes lightweight quality checks: required fields, missing owners, blocked work, stale items, or missing acceptance criteria. A beginner can practice that habit locally before using live tools.

| Health Check | Example Finding | Human Follow-Up |
|---|---|---|
| Missing milestone | Issue has no delivery group | Decide whether it belongs |
| Missing checks | Issue cannot be reviewed | Add observable outcomes |
| Too much in progress | Four cards active | Finish or pause work |
| Privacy marker | Text includes `.env` | Remove unsafe detail |
| Done without evidence | Closed item has no note | Add proof or reopen |

## 📚 Concept Walkthrough

| Function | Responsibility | Why It Is Separate |
|---|---|---|
| `review_issue()` | Check one issue | Easy to test |
| `review_board()` | Combine issue checks | Central report logic |
| `write_report()` | Save JSON | Isolates file output |
| `summarize_columns()` | Count status groups | Supports board review |

The review report should use clear language. Avoid fields named `approved` unless a real reviewer approved the work.

## 💻 Code Example

This script writes a local board-health report for fictional issues.

```python
from dataclasses import dataclass
from pathlib import Path
from collections import Counter
import json


BLOCKED_TERMS = ("password", "secret", "token", ".env", "home address")
VALID_COLUMNS = {"Backlog", "Ready", "In Progress", "Review", "Done"}


@dataclass(frozen=True)
class BoardCard:
    title: str
    column: str
    labels: tuple[str, ...]
    milestone: str
    acceptance_checks: tuple[str, ...]
    evidence_note: str


def card_text(card: BoardCard) -> str:
    return " ".join((card.title, *card.labels, card.milestone, *card.acceptance_checks, card.evidence_note)).lower()


def review_card(card: BoardCard) -> list[str]:
    findings: list[str] = []
    if card.column not in VALID_COLUMNS:
        findings.append("invalid column")
    if not card.milestone.strip():
        findings.append("missing milestone")
    if len(card.acceptance_checks) < 2:
        findings.append("missing acceptance checks")
    if card.column == "Done" and not card.evidence_note.strip():
        findings.append("done without evidence note")
    text = card_text(card)
    for term in BLOCKED_TERMS:
        if term in text:
            findings.append(f"blocked private marker: {term}")
    return findings


def review_board(cards: tuple[BoardCard, ...]) -> dict[str, object]:
    findings_by_title = {card.title: review_card(card) for card in cards}
    column_counts = Counter(card.column for card in cards)
    blockers = {
        title: findings
        for title, findings in findings_by_title.items()
        if findings
    }
    return {
        "ready_for_human_review": not blockers,
        "column_counts": dict(column_counts),
        "findings": blockers,
    }


def write_report(path: Path, report: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")


cards = (
    BoardCard(
        title="Add README limitation note",
        column="Done",
        labels=("type:docs", "size:small"),
        milestone="Portfolio README v1",
        acceptance_checks=("Mentions local-only use.", "Mentions fictional data."),
        evidence_note="README limitation section updated.",
    ),
)

report = review_board(cards)
write_report(Path("generated/month04-board-health/board-health.json"), report)
print(report["ready_for_human_review"])
```

The report is a review aid. A passing report means the board has enough structure for a human to inspect.

## ⚠️ Common Mistakes

- Calling the report "approved" instead of "ready for human review."
- Checking labels but ignoring issue descriptions.
- Writing generated reports into random folders.
- Blocking private markers only in titles.
- Forgetting that humans must still judge usefulness and clarity.

## 💡 Reminder

Automated board review should make revision easier, not replace thoughtful planning.

## 🧼 Clean-Code Lens

- Keep card review pure: input card, output findings.
- Keep JSON writing in one function.
- Use UTF-8 for generated reports.
- Include status counts so board shape is visible.
- Name readiness fields honestly.

## 🧪 Practice Tasks

1. Add a warning when there are zero cards in `Review`.
2. Add a rule requiring a `type:` label.
3. Add a test card with a blocked private marker and review the report.
4. Change the output path to a different local generated folder.
5. Write a short note explaining what the report cannot judge.

## ✅ Knowledge Check

1. What does a board-health review catch?
2. Why should file writing be separate from review logic?
3. Why does the report use `ready_for_human_review`?
4. Why check blocked terms across multiple fields?
5. What does a passing report not prove?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: missing fields, unsafe markers, weak done claims
END

QUESTION 2
BEGIN
  CONSIDER: testability, side effects, clear responsibilities
END

QUESTION 3
BEGIN
  CONSIDER: honest boundary, no approval, still needs judgment
END

QUESTION 4
BEGIN
  CONSIDER: title, labels, milestone, checks, evidence note
END

QUESTION 5
BEGIN
  CONSIDER: usefulness, correctness, portfolio quality, approval
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: collections.Counter](https://docs.python.org/3.14/library/collections.html#collections.Counter)
- [GitHub Docs: About Projects](https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects)

## 🧭 Takeaways

- Python can make board review repeatable.
- Structure checks are helpful but limited.
- Safe generated reports can support portfolio evidence without claiming final approval.

