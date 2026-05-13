# 03 - Milestones and Acceptance Checks

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a milestone as a group of issues with a shared delivery goal.
- Write milestone descriptions that set scope and review expectations.
- Connect issues to acceptance checks.
- Use Python to review milestone health.
- Avoid claiming that a milestone equals production readiness.

## 🧠 Layman Explanation

A milestone is a box for related work. Instead of seeing ten loose issue cards, you can say: "These five issues belong to the first portfolio-ready version of my learning log."

The milestone does not do the work for you. It helps you see whether the work belongs together and whether it has enough checks to review.

> Mental model: a milestone is a promise about a group of issues, not a trophy for unfinished work.

## 🌍 Why This Matters

GitHub milestones can track progress across issues and pull requests. In professional work, milestones help teams see whether a release, sprint, or project phase is moving.

For a beginner portfolio, milestones show that you can group work into reviewable batches:

| Milestone Habit | Portfolio Signal |
|---|---|
| Clear title | You understand the delivery goal |
| Description | You can explain why the batch matters |
| Due date or target | You can plan with constraints |
| Linked issues | You can break down the work |
| Acceptance checks | You can define reviewable completion |

## 📚 Concept Walkthrough

| Term | Plain Meaning | Practical Rule |
|---|---|---|
| Milestone | A delivery group | Keep it small enough to finish |
| Scope | What belongs inside | Exclude unrelated ideas |
| Acceptance check | How completion is judged | Make it observable |
| Progress | Open versus closed work | Do not fake completion |
| Review note | Human explanation | State limits honestly |

A portfolio milestone should avoid exaggerated labels such as "production launch" unless the project truly has production operations, monitoring, security review, and user support.

## 💻 Code Example

This example reviews whether a milestone has a clear description and enough acceptance checks across its issues.

```python
from dataclasses import dataclass


BLOCKED_CLAIMS = ("production ready", "enterprise grade", "guaranteed")


@dataclass(frozen=True)
class MilestoneIssue:
    title: str
    acceptance_checks: tuple[str, ...]
    closed: bool


@dataclass(frozen=True)
class Milestone:
    title: str
    description: str
    issues: tuple[MilestoneIssue, ...]
    review_note: str


def milestone_progress(milestone: Milestone) -> dict[str, int]:
    total = len(milestone.issues)
    closed = sum(1 for issue in milestone.issues if issue.closed)
    return {"total": total, "closed": closed, "open": total - closed}


def review_milestone(milestone: Milestone) -> list[str]:
    blockers: list[str] = []
    if not milestone.title.strip():
        blockers.append("Missing milestone title.")
    if len(milestone.description.split()) < 8:
        blockers.append("Milestone description is too thin.")
    if not milestone.issues:
        blockers.append("Milestone has no issues.")
    for issue in milestone.issues:
        if len(issue.acceptance_checks) < 2:
            blockers.append(f"Issue needs more acceptance checks: {issue.title}")
    combined = f"{milestone.title} {milestone.description} {milestone.review_note}".lower()
    for claim in BLOCKED_CLAIMS:
        if claim in combined:
            blockers.append(f"Inflated claim found: {claim}")
    return blockers


milestone = Milestone(
    title="Learning Log Reviewable Version",
    description="Prepare the fictional learning log for local review and README evidence.",
    issues=(
        MilestoneIssue(
            title="Validate missing topic",
            acceptance_checks=("Missing topic is rejected.", "Message explains the fix."),
            closed=True,
        ),
        MilestoneIssue(
            title="Write limitation note",
            acceptance_checks=("README states local-only use.", "README states fictional data only."),
            closed=False,
        ),
    ),
    review_note="This milestone prepares portfolio evidence, not production approval.",
)

print(milestone_progress(milestone))
print(review_milestone(milestone))
```

The progress report is useful because it separates closed work from open work. The blocker list protects clarity and honesty.

## ⚠️ Common Mistakes

- Making one milestone cover the whole year.
- Closing issues without checking acceptance criteria.
- Using a due date as a substitute for scope.
- Calling a portfolio milestone a launch.
- Hiding unfinished work by writing vague issue titles.

## 💡 Reminder

A milestone should help a reviewer understand what changed, what remains open, and what the learner can prove.

## 🧼 Clean-Code Lens

- Keep progress calculation separate from milestone review.
- Make inflated-claim checks explicit.
- Treat each issue's acceptance checks as review data.
- Return structured counts instead of formatting too early.
- Use frozen dataclasses when review inputs should stay stable.

## 🧪 Practice Tasks

1. Add a milestone target date as plain text and validate that it is present.
2. Add a warning when more than half the issues are still open.
3. Write three acceptance checks for a documentation milestone.
4. Replace an inflated milestone title with honest wording.
5. Explain what a milestone does not prove.

## ✅ Knowledge Check

1. What is a milestone?
2. Why should a milestone contain related issues?
3. What makes an acceptance check useful?
4. Why is "production ready" risky portfolio wording?
5. What does progress counting show?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: grouped issues, delivery goal, review batch
END

QUESTION 2
BEGIN
  CONSIDER: coherence, planning, review scope
END

QUESTION 3
BEGIN
  CONSIDER: observable behavior, done signal, testable claim
END

QUESTION 4
BEGIN
  CONSIDER: operations, security review, user support, honesty
END

QUESTION 5
BEGIN
  CONSIDER: total, closed, open, remaining work
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: dictionaries](https://docs.python.org/3.14/tutorial/datastructures.html#dictionaries)
- [GitHub Docs: About milestones](https://docs.github.com/en/issues/using-labels-and-milestones-to-track-work/about-milestones)

## 🧭 Takeaways

- A milestone groups related issues around a delivery goal.
- Acceptance checks keep completion honest.
- Milestones are planning evidence, not proof of production readiness.

