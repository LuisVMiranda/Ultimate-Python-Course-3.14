# 04 - Project Board Columns and Flow

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a project board as a view of work state.
- Design simple columns for beginner portfolio projects.
- Move issues through states without losing acceptance checks.
- Use Python to detect unclear or overloaded board columns.
- Keep board status honest and review-friendly.

## 🧠 Layman Explanation

A project board is a table or board that shows where work currently sits. It is like a kitchen counter with labeled areas: ingredients to prepare, food cooking, dishes ready to serve, and dishes waiting for review.

If the labels are unclear, the board becomes decoration. If the labels are simple, the board tells you what to do next.

> Mental model: a board column should describe the current state of work, not your hopes for the work.

## 🌍 Why This Matters

GitHub Projects can show work as tables, boards, or roadmaps and can integrate with issues and pull requests. Professional teams customize those views to plan and track work.

For a learner, a small board is enough:

| Column | Meaning | Exit Rule |
|---|---|---|
| Backlog | Worth considering later | Issue is scoped and ready |
| Ready | Clear enough to start | Work begins |
| In Progress | Currently being changed | Acceptance checks pass locally |
| Review | Needs human review | Feedback is handled |
| Done | Completed for this milestone | Evidence is recorded |

## 📚 Concept Walkthrough

| Board Rule | Why It Helps |
|---|---|
| Keep columns few | Reduces process overhead |
| Define entry and exit rules | Prevents random movement |
| Limit in-progress work | Helps finish before starting more |
| Keep blocked work visible | Avoids silent delays |
| Record review evidence | Supports portfolio storytelling |

The board is not a replacement for Git history, tests, README evidence, or code review. It is a planning surface.

## 💻 Code Example

This example checks whether a local board has valid columns and too much work in progress.

```python
from dataclasses import dataclass
from collections import Counter


VALID_COLUMNS = ("Backlog", "Ready", "In Progress", "Review", "Done")
MAX_IN_PROGRESS = 2


@dataclass(frozen=True)
class BoardIssue:
    title: str
    column: str
    acceptance_checks: tuple[str, ...]
    evidence_note: str


def count_columns(issues: tuple[BoardIssue, ...]) -> Counter[str]:
    return Counter(issue.column for issue in issues)


def review_board_flow(issues: tuple[BoardIssue, ...]) -> list[str]:
    blockers: list[str] = []
    counts = count_columns(issues)
    for issue in issues:
        if issue.column not in VALID_COLUMNS:
            blockers.append(f"Invalid column for {issue.title}: {issue.column}")
        if issue.column in {"Review", "Done"} and len(issue.acceptance_checks) < 2:
            blockers.append(f"Reviewable issue lacks checks: {issue.title}")
        if issue.column == "Done" and not issue.evidence_note.strip():
            blockers.append(f"Done issue lacks evidence note: {issue.title}")
    if counts["In Progress"] > MAX_IN_PROGRESS:
        blockers.append("Too many issues are in progress.")
    return blockers


board = (
    BoardIssue(
        title="Draft README privacy note",
        column="Review",
        acceptance_checks=("Mentions fictional data.", "Avoids private paths."),
        evidence_note="README section drafted locally.",
    ),
    BoardIssue(
        title="Add missing-topic validation",
        column="In Progress",
        acceptance_checks=("Missing topic is rejected.", "Message explains fix."),
        evidence_note="",
    ),
)

print(count_columns(board))
print(review_board_flow(board))
```

The code keeps the board local and deterministic. It teaches board review without depending on any live account or remote project.

## ⚠️ Common Mistakes

- Creating too many columns for a small project.
- Leaving work in progress while starting more work.
- Moving items to done without evidence.
- Using "Review" when there are no acceptance checks.
- Treating board movement as a substitute for testing.

## 💡 Reminder

Move a card because its evidence changed, not because you want the board to look cleaner.

## 🧼 Clean-Code Lens

- Store allowed columns in one constant.
- Keep counting logic independent from review rules.
- Use exact column names to avoid ambiguous states.
- Make overloaded work visible with a simple threshold.
- Require evidence notes only when the status claims completion.

## 🧪 Practice Tasks

1. Add a `Blocked` column and define its exit rule.
2. Add a warning when the backlog has more than seven items.
3. Require a review note for every issue in `Review`.
4. Change `MAX_IN_PROGRESS` and explain the tradeoff.
5. Draw a small board for your current practice project.

## ✅ Knowledge Check

1. What does a project board show?
2. Why should a beginner board have few columns?
3. Why limit work in progress?
4. What should be true before an issue moves to `Done`?
5. Why is a board not a replacement for tests?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: work state, visibility, next action
END

QUESTION 2
BEGIN
  CONSIDER: clarity, low overhead, easier decisions
END

QUESTION 3
BEGIN
  CONSIDER: finish work, reduce switching, reveal blockers
END

QUESTION 4
BEGIN
  CONSIDER: checks, evidence, review note
END

QUESTION 5
BEGIN
  CONSIDER: planning surface, not behavior proof
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: collections.Counter](https://docs.python.org/3.14/library/collections.html#collections.Counter)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [GitHub Docs: About Projects](https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects)

## 🧭 Takeaways

- A board is a view of work state.
- Simple columns are better than an impressive process nobody follows.
- `Done` should mean evidence exists, not just that the card moved.

