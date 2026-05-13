# Selecting, Polishing, And Documenting Projects

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Choose portfolio projects using evidence-based criteria.
- Improve README summaries without exaggerating the work.
- Check whether a project has runnable, reviewable proof.
- Use Python to score project documentation readiness.

## 🧠 Layman Explanation

Selecting portfolio projects is like choosing dishes for a small tasting menu. You do not serve every ingredient in the kitchen. You choose a few examples that show skill, care, and clear purpose.

> Key mental model: a portfolio project is ready when a stranger can understand, run, and evaluate it without guessing.

## 🌍 Why This Matters

Reviewers have limited time. Three clear projects usually work better than twelve vague ones. The best projects show a useful problem, readable code, tests or checks, realistic data boundaries, and a README that explains setup and limitations.

| Selection Criterion | Strong Signal | Weak Signal |
|---|---|---|
| Purpose | Solves a realistic local problem | Exists only because a tutorial said so |
| Documentation | Has setup, usage, examples, and limits | Has only a title |
| Reliability | Includes tests, validation, or review checks | Requires trust without proof |
| Safety | Uses fictional or sanitized data | Mentions private users or secrets |
| Scope | Explains what is finished and unfinished | Claims production readiness broadly |

## 📚 Concept Walkthrough

Polishing does not mean rewriting everything. It means making the existing work inspectable:

1. Add a one-paragraph project purpose.
2. Add setup and usage notes.
3. Add one short example output.
4. Add test or validation instructions.
5. Add a limitations section.
6. Remove private or misleading details.

## 💻 Code Example

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class ProjectReadiness:
    name: str
    has_readme: bool
    has_usage_example: bool
    has_tests_or_checks: bool
    has_limitations: bool
    uses_sanitized_data: bool


def readiness_score(project: ProjectReadiness) -> int:
    checks = (
        project.has_readme,
        project.has_usage_example,
        project.has_tests_or_checks,
        project.has_limitations,
        project.uses_sanitized_data,
    )
    return sum(1 for check in checks if check)


def review_label(project: ProjectReadiness) -> str:
    score = readiness_score(project)
    if score == 5:
        return "strong_candidate"
    if score >= 3:
        return "needs_polish"
    return "not_ready"


projects = [
    ProjectReadiness("Fictional Task Auditor", True, True, True, True, True),
    ProjectReadiness("Old Practice Script", False, False, False, False, True),
]

for project in projects:
    print(project.name, readiness_score(project), review_label(project))
```

## ⚠️ Common Mistakes

- Choosing the most complex project even when it is hard to explain.
- Hiding limitations because they feel negative.
- Forgetting that a README is part of the product experience.
- Saying "tested" without naming the checks or test command.
- Sharing real data files to make a project look realistic.

## 💡 Reminder

A polished small project can teach more about professional habits than a large unfinished project.

## 🧼 Clean-Code Lens

- Make readiness checks explicit and easy to change.
- Prefer simple boolean criteria before complex scoring.
- Keep selection logic separate from display logic.
- Do not scrape or inspect private repositories in a beginner portfolio tool.
- Use fictional names and sanitized examples in public-facing summaries.

## 🧪 Practice Tasks

1. Pick five candidate projects and score them with the five readiness checks.
2. Choose the best three projects for a final package.
3. Write one missing README section for the weakest selected project.
4. Add a limitations sentence to each selected project.
5. Remove one private or overly specific detail from a project summary.

## ✅ Knowledge Check

1. Why is a smaller selected set often better than a long project list?
2. What does a usage example prove to a reviewer?
3. Why should limitations appear in a portfolio README?
4. What does `readiness_score()` count in the code example?
5. Why should selection logic stay separate from display or publishing logic?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: reviewer attention, clarity, strongest evidence
END

QUESTION 2
BEGIN
  CONSIDER: run behavior, expected output, practical use
END

QUESTION 3
BEGIN
  WATCH: honest scope, trust, unfinished areas
END

QUESTION 4
BEGIN
  CONSIDER: README, usage, tests, limitations, sanitized data
END

QUESTION 5
BEGIN
  WATCH: testability, human review, avoiding accidental public actions
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: functions](https://docs.python.org/3.14/library/functions.html)
- [GitHub Docs: Basic writing and formatting syntax](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax)

## 🧭 Takeaways

- Project selection should be evidence-based.
- Documentation is part of portfolio quality.
- Tests, examples, and limitations make claims easier to trust.
- Sanitized examples protect privacy while still showing useful work.
