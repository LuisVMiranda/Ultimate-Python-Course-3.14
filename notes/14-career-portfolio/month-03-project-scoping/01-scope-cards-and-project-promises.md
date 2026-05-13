# 01 - Scope Cards And Project Promises

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain a project scope in plain language.
- Write a small project promise without inflated claims.
- Separate a useful first version from future ideas.
- Represent a scope card with Python data.
- Review whether a project is small enough for a beginner portfolio.

## 🧠 Layman Explanation

A project scope is a fence around an idea. It says what you will build, who it helps, and what you will leave out for now.

Without scope, a simple idea like "make a study tracker" can become accounts, charts, reminders, mobile sync, exports, dashboards, and login screens. With scope, it becomes "a local tool that turns fictional study entries into a weekly summary."

> Mental model: a scoped project is a promise you can actually keep.

## 🌍 Why This Matters

Hiring reviewers, mentors, and clients do not only judge whether your code works. They also judge whether you can choose a realistic problem, communicate limits, and finish a useful version.

| Scope Item | Good Version | Risky Version |
|---|---|---|
| Audience | "Python learners tracking practice" | "Everyone" |
| Promise | "Summarizes local study entries" | "Manages all learning" |
| First version | One file input, one report output | Full web platform |
| Limit | Fictional local data only | Real private student records |
| Evidence | Validation and tests | "Trust me" |

## 📚 Concept Walkthrough

A scope card is a short planning artifact. It should fit on one screen and answer the questions a reviewer will ask first.

| Field | Meaning | Portfolio Benefit |
|---|---|---|
| `name` | Project title | Makes the idea memorable |
| `audience` | Who benefits | Avoids vague usefulness |
| `promise` | What the tool does | Controls expectations |
| `included` | First-version features | Guides implementation |
| `excluded` | Future or out-of-scope items | Prevents uncontrolled growth |

## 💻 Code Example

This example checks whether a fictional scope card has the minimum pieces needed for a small portfolio utility.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class ScopeCard:
    name: str
    audience: str
    promise: str
    included: tuple[str, ...]
    excluded: tuple[str, ...]


def review_scope(card: ScopeCard) -> list[str]:
    issues: list[str] = []
    if len(card.audience.split()) < 2:
        issues.append("Audience is too vague.")
    if len(card.promise.split()) < 5:
        issues.append("Promise needs more detail.")
    if not card.included:
        issues.append("At least one first-version feature is required.")
    if len(card.included) > 4:
        issues.append("First version has too many features.")
    if not card.excluded:
        issues.append("Name at least one out-of-scope item.")
    return issues


scope = ScopeCard(
    name="Practice Summary Helper",
    audience="Python learners",
    promise="turn fictional practice entries into a weekly progress summary",
    included=("Read local JSON entries", "Create a Markdown summary"),
    excluded=("User accounts", "Cloud sync", "Real private records"),
)

problems = review_scope(scope)
print("ready for planning" if not problems else problems)
```

The function does not prove the project is perfect. It only catches early scope problems before the learner starts coding.

## ⚠️ Common Mistakes

- Describing the project as useful for "everyone."
- Listing every future idea as a first-version feature.
- Making claims like "production ready" before evidence exists.
- Hiding privacy or data limits.
- Writing scope after the project is already too large.

## 💡 Reminder

Small scope is not weak scope. It is how beginners finish work that can be reviewed.

## 🧼 Clean-Code Lens

- Use dataclasses when a planning object has named fields.
- Keep review rules separate from display formatting.
- Return a list of issues instead of printing inside the review function.
- Use tuples for fixed planning lists.
- Prefer honest names like `review_scope()` over exaggerated names like `approve_project()`.

## 🧪 Practice Tasks

1. Write a scope card for a local grocery-list formatter.
2. Add a rule that rejects the phrase "for everyone" in the audience.
3. Add one excluded feature to keep the project small.
4. Explain why a first version with eight features is risky.
5. Rewrite one inflated project promise into a realistic one.

## ✅ Knowledge Check

1. What is a project scope?
2. Why should a scope card include excluded items?
3. Why is "everyone" a weak audience?
4. What does `review_scope()` prove and not prove?
5. Why should first-version features be limited?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: boundary, promise, included work, excluded work
END

QUESTION 2
BEGIN
  CONSIDER: future ideas, growth control, reviewer trust
END

QUESTION 3
BEGIN
  CONSIDER: vague needs, unclear workflow, hard design choices
END

QUESTION 4
BEGIN
  CONSIDER: basic completeness, not final quality, human review
END

QUESTION 5
BEGIN
  CONSIDER: finishable, testable, beginner portfolio evidence
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: tuples and sequences](https://docs.python.org/3.14/tutorial/datastructures.html#tuples-and-sequences)
- [GitHub Docs: About READMEs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes)

## 🧭 Takeaways

- Scope turns a vague idea into a finishable promise.
- Excluded work protects the first version.
- Portfolio projects should be honest, small, and reviewable.
- Python can help validate scope before implementation starts.

