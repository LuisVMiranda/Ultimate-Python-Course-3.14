# 02 - Labels, Priorities, and Triage

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain labels as search and grouping tools.
- Use priority without pretending every task is urgent.
- Triage issues by type, size, risk, and next action.
- Build a small Python report that groups issue cards.
- Keep public labels professional and privacy-safe.

## 🧠 Layman Explanation

Labels are colored stickers for work. They help you answer questions quickly: "Which issues are bugs?" "Which ones are documentation?" "Which ones are blocked?" "Which ones are small enough for this week?"

Labels are useful only when they reduce confusion. Too many labels turn the board into decoration.

> Mental model: labels should make the next decision easier.

## 🌍 Why This Matters

In real projects, triage is the habit of deciding what something is, how important it is, and what should happen next. A junior developer who can triage clearly looks more prepared than one who only lists tasks.

For a portfolio project, labels can show disciplined thinking:

| Label Type | Example | Good Use |
|---|---|---|
| Work type | `docs`, `bug`, `feature`, `test` | Sort the kind of work |
| Size | `small`, `medium`, `large` | Choose realistic next tasks |
| Risk | `privacy`, `data-quality`, `blocked` | Surface concerns early |
| Priority | `p1`, `p2`, `p3` | Decide order without drama |
| Status helper | `needs-review`, `needs-scope` | Make stuck work visible |

## 📚 Concept Walkthrough

| Triage Question | Example Answer | Why It Matters |
|---|---|---|
| What kind of work is this? | Documentation | Sets reviewer expectations |
| How large is it? | Small | Helps plan a week |
| What risk exists? | Privacy wording | Prevents unsafe public sharing |
| What is the next action? | Rewrite limitation section | Avoids vague board movement |
| What priority is honest? | P2 | Keeps urgent labels rare |

Priority is not a feeling. It should come from impact, deadline, blocker status, and risk.

## 💻 Code Example

This example groups fictional issues by label and identifies tasks that need triage cleanup.

```python
from dataclasses import dataclass
from collections import defaultdict


ALLOWED_PRIORITIES = {"p1", "p2", "p3"}
REQUIRED_LABEL_GROUPS = ("type:", "size:")


@dataclass(frozen=True)
class TriageIssue:
    title: str
    labels: tuple[str, ...]
    priority: str
    next_action: str


def labels_by_prefix(issue: TriageIssue, prefix: str) -> list[str]:
    return [label for label in issue.labels if label.startswith(prefix)]


def review_triage(issue: TriageIssue) -> list[str]:
    blockers: list[str] = []
    if issue.priority not in ALLOWED_PRIORITIES:
        blockers.append("Priority must be p1, p2, or p3.")
    for prefix in REQUIRED_LABEL_GROUPS:
        if not labels_by_prefix(issue, prefix):
            blockers.append(f"Missing {prefix} label.")
    if not issue.next_action.strip():
        blockers.append("Missing next action.")
    if "urgent" in issue.title.lower() and issue.priority != "p1":
        blockers.append("Urgent wording must match priority or be removed.")
    return blockers


def group_by_label(issues: tuple[TriageIssue, ...]) -> dict[str, list[str]]:
    grouped: dict[str, list[str]] = defaultdict(list)
    for issue in issues:
        for label in issue.labels:
            grouped[label].append(issue.title)
    return dict(grouped)


issues = (
    TriageIssue(
        title="Add README privacy note",
        labels=("type:docs", "size:small", "risk:privacy"),
        priority="p2",
        next_action="Draft a short fictional-data warning.",
    ),
    TriageIssue(
        title="Add validation tests for empty topic",
        labels=("type:test", "size:small"),
        priority="p2",
        next_action="Write a failing test for missing topic.",
    ),
)

for issue in issues:
    print(issue.title, review_triage(issue))
print(group_by_label(issues)["size:small"])
```

This script does not connect to a live project board. It teaches local triage thinking with safe fictional data.

## ⚠️ Common Mistakes

- Adding labels that nobody uses for decisions.
- Marking every task as high priority.
- Using labels to hide unclear issue descriptions.
- Letting "blocked" issues sit without a next action.
- Creating public labels that reveal private client or employer context.

## 💡 Reminder

The best label set is small enough to remember and useful enough to change decisions.

## 🧼 Clean-Code Lens

- Keep allowed label and priority rules in named constants.
- Use prefixes to make label families easy to scan.
- Return review messages instead of printing inside validation functions.
- Separate grouping from validation.
- Treat "urgent" as a claim that must be justified.

## 🧪 Practice Tasks

1. Add a `risk:security` label to one fictional issue.
2. Add a warning for tasks marked `size:large`.
3. Write a rule that requires `next_action` to start with a verb.
4. Group the sample issues by priority.
5. Reduce a noisy label set to five useful labels.

## ✅ Knowledge Check

1. What problem do labels solve?
2. Why should high priority be rare?
3. What is triage?
4. Why is a next action important?
5. Why should labels avoid private context?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: grouping, search, review decisions
END

QUESTION 2
BEGIN
  CONSIDER: signal, trust, impact, blockers
END

QUESTION 3
BEGIN
  CONSIDER: classify, prioritize, choose next step
END

QUESTION 4
BEGIN
  CONSIDER: blocked work, actionability, board movement
END

QUESTION 5
BEGIN
  CONSIDER: public repo, employer data, client names, secrets
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: collections.defaultdict](https://docs.python.org/3.14/library/collections.html#collections.defaultdict)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [GitHub Docs: About issues](https://docs.github.com/en/issues/tracking-your-work-with-issues/learning-about-issues/about-issues)

## 🧭 Takeaways

- Labels and priorities are decision tools, not decoration.
- Triage connects work type, size, risk, priority, and next action.
- Public portfolio boards should use professional labels that do not leak private context.

