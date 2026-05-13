# 02 - Project Summary, Features, and Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Separate a project summary from a feature list.
- Write feature bullets that describe user-visible behavior.
- Document boundaries so the README does not overpromise.
- Recognize when a feature needs evidence or a limitation note.
- Use Python to format a small project summary from structured facts.

## 🧠 Layman Explanation

A project summary is the map. A feature list is the list of places on that map. If the summary is missing, readers see scattered details without knowing what journey the project supports.

Boundaries matter because every project has limits. A beginner portfolio README becomes more trustworthy when it says what the project does not do yet.

> Mental model: features say what exists; boundaries protect the reader from assuming more than exists.

## 🌍 Why This Matters

In real teams, unclear feature descriptions cause confused users, oversized tasks, and bad handoffs. In a portfolio, unclear features make reviewers wonder whether the author understands the project.

| README Part | Good Example | Weak Example |
|---|---|---|
| Summary | "Generates a Markdown learning log from local JSON entries." | "A Python project." |
| Feature | "Validates required fields before writing output." | "Has validation." |
| Boundary | "Does not upload files or sync to a remote service." | "More features soon." |
| Evidence | "Includes unit tests for missing fields and private markers." | "Works well." |

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Summary | One short explanation of the project | Helps readers orient quickly |
| Feature | A behavior the project provides | Shows what can be tried |
| Boundary | A clear non-goal or limitation | Prevents false expectations |
| Evidence link | A pointer to tests, screenshots, or sample output | Supports the feature claim |

Good README writing keeps these pieces separate. A feature should not secretly contain a limitation, and a limitation should not be hidden in a footnote.

## 💻 Code Example

This formatter turns structured project facts into a README summary section. It keeps feature bullets and boundary bullets separate.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class ProjectFacts:
    name: str
    audience: str
    purpose: str
    features: tuple[str, ...]
    boundaries: tuple[str, ...]


def bullet_list(items: tuple[str, ...]) -> str:
    if not items:
        return "- Not documented yet.\n"
    return "".join(f"- {item}\n" for item in items)


def format_summary(facts: ProjectFacts) -> str:
    return (
        f"# {facts.name}\n\n"
        f"{facts.name} helps {facts.audience} {facts.purpose}.\n\n"
        "## Features\n\n"
        f"{bullet_list(facts.features)}\n"
        "## Current Boundaries\n\n"
        f"{bullet_list(facts.boundaries)}"
    )


facts = ProjectFacts(
    name="Study Ledger",
    audience="Python learners",
    purpose="turn local practice records into a safe public learning log",
    features=(
        "Validates required learning-entry fields.",
        "Writes Markdown output under a controlled generated folder.",
        "Blocks obvious private markers before public sharing.",
    ),
    boundaries=(
        "Does not publish to GitHub automatically.",
        "Does not prove job readiness or production readiness.",
    ),
)

print(format_summary(facts))
```

The example uses a dataclass because project facts have a stable shape. The formatter is small enough to test later.

## ⚠️ Common Mistakes

- Calling implementation details features when the reader needs behavior.
- Writing feature bullets that start with "uses" instead of "does."
- Forgetting to say what the project does not handle.
- Hiding weak evidence behind confident language.
- Mixing future plans into the current feature list.

## 💡 Reminder

Describe current behavior first. Put future plans and limitations in their own section.

## 🧼 Clean-Code Lens

- Use structured data for repeated README pieces.
- Keep formatting functions pure: input facts in, Markdown string out.
- Avoid hidden file writes inside formatting functions.
- Prefer explicit empty-state text over silent missing sections.

## 🧪 Practice Tasks

1. Write three user-visible features for a fictional expense tracker.
2. Write two boundaries for the same project.
3. Modify `bullet_list()` so it rejects empty strings.
4. Add an `evidence` field to `ProjectFacts` and format it as a separate section.

## ✅ Knowledge Check

1. How is a project summary different from a feature list?
2. Why should README boundaries be visible?
3. What makes a feature bullet user-visible?
4. Why is a pure formatter easier to test?
5. Where should future plans go?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: overview, details, reader orientation
END

QUESTION 2
BEGIN
  CONSIDER: trust, scope, false assumptions
END

QUESTION 3
BEGIN
  CONSIDER: behavior, reader action, observable result
END

QUESTION 4
BEGIN
  CONSIDER: same input, same output, no side effects
END

QUESTION 5
BEGIN
  CONSIDER: roadmap, limitations, separate from current features
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: text sequence type](https://docs.python.org/3.14/library/stdtypes.html#text-sequence-type-str)
- [GitHub Docs: About READMEs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes)
- [GitHub Docs: Basic writing and formatting syntax](https://docs.github.com/en/get-started/writing-on-github/basic-writing-and-formatting-syntax)

## 🧭 Takeaways

- A summary explains the whole project in one useful paragraph.
- Feature bullets should describe behavior, not just tools.
- Boundaries make beginner projects more credible.
- Structured facts make README generation easier to review.

