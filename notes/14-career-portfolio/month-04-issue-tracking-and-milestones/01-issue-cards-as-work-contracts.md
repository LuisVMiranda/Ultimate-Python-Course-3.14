# 01 - Issue Cards as Work Contracts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain an issue card as a small work contract.
- Separate a useful issue from a vague reminder.
- Write issue descriptions with context, outcome, constraints, and acceptance checks.
- Model simple issue cards with Python data.
- Avoid private or inflated claims in public portfolio issues.

## 🧠 Layman Explanation

An issue card is like a sticky note with enough detail that your future self can act on it. A bad note says "fix app." A useful issue says what is broken, why it matters, what is in scope, and how you will know the work is done.

For portfolio work, an issue card is also evidence. It shows that you can organize work before touching code.

> Mental model: a good issue card turns "I should do something" into "I know the next reviewable action."

## 🌍 Why This Matters

Professional developers do not keep every task in their head. They write issues so teammates, reviewers, and future maintainers can understand the work.

GitHub describes issues as a way to track ideas, feedback, tasks, and bugs. For a learner, the same habit helps turn a small project into visible professional evidence without pretending it is a production product.

| Weak Note | Strong Issue Card | Why It Is Better |
|---|---|---|
| Fix errors | Validate empty learning-log entries | Names the behavior |
| Add feature | Add weekly summary export | Gives a concrete output |
| Make nice | Improve README limitation section | Points to the artifact |
| Test stuff | Add checks for missing topic and negative minutes | States observable checks |

## 📚 Concept Walkthrough

| Issue Part | Plain Meaning | Portfolio Use |
|---|---|---|
| Title | Short action label | Helps reviewers scan the work |
| Context | Why the work exists | Shows problem understanding |
| Outcome | What should change | Keeps scope narrow |
| Constraints | What is not included | Prevents project bloat |
| Acceptance checks | How done is judged | Supports honest completion |
| Privacy note | What must stay out | Protects public evidence |

An issue should not include secrets, tokens, private customer data, real addresses, or local paths from your machine. Public planning should use fictional examples and safe descriptions.

## 💻 Code Example

This example checks whether a fictional issue card has the minimum parts needed for human review.

```python
from dataclasses import dataclass


BLOCKED_TERMS = ("password", "secret", "token", ".env", "home address")


@dataclass(frozen=True)
class IssueCard:
    title: str
    context: str
    outcome: str
    constraints: tuple[str, ...]
    acceptance_checks: tuple[str, ...]
    privacy_note: str


def combined_text(issue: IssueCard) -> str:
    values = (
        issue.title,
        issue.context,
        issue.outcome,
        *issue.constraints,
        *issue.acceptance_checks,
        issue.privacy_note,
    )
    return " ".join(values).lower()


def review_issue(issue: IssueCard) -> list[str]:
    blockers: list[str] = []
    if not issue.title.strip():
        blockers.append("Missing title.")
    if len(issue.title.split()) < 3:
        blockers.append("Title is too vague.")
    if not issue.context.strip():
        blockers.append("Missing context.")
    if not issue.outcome.strip():
        blockers.append("Missing outcome.")
    if len(issue.acceptance_checks) < 2:
        blockers.append("Add at least two acceptance checks.")
    if "fictional" not in issue.privacy_note.lower():
        blockers.append("Privacy note should say practice data is fictional.")
    text = combined_text(issue)
    for term in BLOCKED_TERMS:
        if term in text:
            blockers.append(f"Blocked private marker found: {term}")
    return blockers


demo_issue = IssueCard(
    title="Validate learning log entries",
    context="The local learning log should reject incomplete fictional entries.",
    outcome="Return clear messages for missing topic and negative minutes.",
    constraints=("No account system", "No cloud sync", "No real personal data"),
    acceptance_checks=(
        "Entry without topic is rejected.",
        "Entry with negative minutes is rejected.",
    ),
    privacy_note="Use fictional practice entries only.",
)

print(review_issue(demo_issue))
```

The empty list means the issue is ready for human review. It does not mean the feature is built, merged, published, or job-ready.

## ⚠️ Common Mistakes

- Writing a title that names a mood instead of an action.
- Forgetting the acceptance checks.
- Mixing future ideas into the first issue.
- Including private data because the issue "is just a note."
- Treating an issue card as proof that the implementation is complete.

## 💡 Reminder

Write issues for the next useful action, not for every possible dream version of the project.

## 🧼 Clean-Code Lens

- Keep issue data separate from review logic.
- Use small validation functions that return clear messages.
- Make blocked privacy terms explicit.
- Prefer tuples for issue fields that should not change during review.
- Name boolean and status fields so their limits are obvious.

## 🧪 Practice Tasks

1. Rewrite "make project better" as a useful issue title.
2. Add a `risk_note` field to the dataclass.
3. Add a blocker when the outcome is longer than four sentences.
4. Write two acceptance checks for a README improvement issue.
5. Explain why a privacy note belongs in public issue planning.

## ✅ Knowledge Check

1. What makes an issue card different from a vague reminder?
2. Why are acceptance checks useful?
3. Why should portfolio issues avoid private data?
4. What does the example's empty blocker list mean?
5. Why should constraints appear before implementation starts?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: action, context, outcome, reviewable detail
END

QUESTION 2
BEGIN
  CONSIDER: done signal, reviewer confidence, scope control
END

QUESTION 3
BEGIN
  CONSIDER: public history, secrets, trust, fictional examples
END

QUESTION 4
BEGIN
  CONSIDER: ready for human review, not built, not approved
END

QUESTION 5
BEGIN
  CONSIDER: boundaries, small version, avoid bloat
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: strings](https://docs.python.org/3.14/library/stdtypes.html#text-sequence-type-str)
- [GitHub Docs: About issues](https://docs.github.com/en/issues/tracking-your-work-with-issues/learning-about-issues/about-issues)

## 🧭 Takeaways

- A useful issue card is a small work contract.
- Context, outcome, constraints, and acceptance checks make work reviewable.
- Public portfolio issues should be safe, fictional where needed, and honest about limits.

