# 02 - Problem, Context, Impact, and Constraints

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Describe a project problem without making it too broad.
- Add context that helps a reviewer understand why the project mattered.
- Explain impact with honest evidence instead of invented metrics.
- Identify constraints that shaped the solution.
- Use Python to check whether a problem statement has enough detail.

## 🧠 Layman Explanation

A project story starts before the code. The reader needs to know what was wrong, who cared, what would improve if the project worked, and what limits you had.

Without that context, a project can look like a random script. With context, the same script can show judgment, planning, and problem solving.

> Mental model: the problem section is the map that tells the reader why the code had to exist.

## 🌍 Why This Matters

In real work, engineers rarely write code in a vacuum. They work inside limits: time, data quality, team knowledge, privacy rules, budget, existing systems, performance needs, and maintenance cost.

A beginner case study should not pretend to have enterprise-scale impact. It should show honest local impact, such as:

- reduced repeated manual steps in a fictional workflow,
- clearer validation before saving a file,
- safer generated output,
- better error messages,
- easier review through reports and tests.

## 📚 Concept Walkthrough

| Story Ingredient | Weak Version | Stronger Version |
|---|---|---|
| Problem | "I made an app" | "Study entries were inconsistent and hard to review" |
| Context | "For users" | "For a mentor reviewing fictional learning records" |
| Impact | "It saves time" | "It flags missing topics before writing a report" |
| Constraint | "Had limits" | "Local-only, no accounts, no private personal data" |
| Evidence | "It works" | "Three tests cover clean, missing, and unsafe entries" |

## 💻 Code Example

This example reviews a fictional problem card for specificity. It does not judge the codebase. It checks whether the story has enough context to be useful.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class ProblemCard:
    project: str
    problem: str
    context: str
    impact: str
    constraints: tuple[str, ...]
    evidence: tuple[str, ...]


def word_count(text: str) -> int:
    return len(text.split())


def review_problem_card(card: ProblemCard) -> list[str]:
    findings: list[str] = []

    if word_count(card.problem) < 9:
        findings.append("problem needs a specific workflow pain")
    if word_count(card.context) < 10:
        findings.append("context needs reader, data, or workflow details")
    if word_count(card.impact) < 8:
        findings.append("impact needs an honest observable improvement")
    if len(card.constraints) < 2:
        findings.append("include at least two constraints")
    if len(card.evidence) < 2:
        findings.append("include at least two evidence items")

    if any("real customer" in item.lower() for item in (*card.constraints, *card.evidence, card.context)):
        findings.append("replace real customer details with fictional or anonymized context")

    return findings


card = ProblemCard(
    project="Scope Planner",
    problem="New learners were choosing project ideas too large to finish in one study cycle.",
    context="A fictional mentor needs to review small Python project plans before implementation starts.",
    impact="The planner turns vague ideas into acceptance checks, risks, and next actions.",
    constraints=("local JSON only", "fictional project data", "no delivery-date guarantees"),
    evidence=("sample scope report", "tests for missing users and vague outcomes"),
)

print(review_problem_card(card))
```

The best problem sections are specific enough to be useful and modest enough to be believable.

## ⚠️ Common Mistakes

- Starting with the technology instead of the problem.
- Claiming broad business impact without evidence.
- Hiding constraints because they feel unimpressive.
- Using real workplace or customer details in a public story.
- Treating constraints as excuses instead of engineering context.

## 💡 Reminder

Constraints make the story more credible when they explain why the solution looks the way it does.

## 🧼 Clean-Code Lens

- Use small data structures for story facts.
- Validate story fields before formatting them.
- Keep privacy checks near the data they inspect.
- Make each finding specific enough to act on.
- Avoid scores when clear findings are easier for a beginner to use.

## 🧪 Practice Tasks

1. Write a problem statement for a fictional file organizer.
2. Add two constraints that would affect its design.
3. Replace an invented impact metric with an observable local improvement.
4. Add one test or report artifact as evidence.
5. Explain why a project story can mention constraints without sounding weak.

## ✅ Knowledge Check

1. Why should a case study start with the problem instead of the tool?
2. What makes context useful to a reviewer?
3. Why are constraints part of the engineering story?
4. What is an honest local impact example?
5. Why should real customer details stay out of a beginner portfolio story?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: purpose first, code serves workflow, reviewer understands need
END

QUESTION 2
BEGIN
  CONSIDER: reader, data, user, workflow, environment
END

QUESTION 3
BEGIN
  CONSIDER: design pressure, privacy, time, local-only, maintainability
END

QUESTION 4
BEGIN
  CONSIDER: validation report, fewer missing fields, clearer review, tests
END

QUESTION 5
BEGIN
  CONSIDER: privacy, permission, anonymization, fictional examples
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: built-in types](https://docs.python.org/3.14/library/stdtypes.html)
- [GitHub Docs: Writing on GitHub](https://docs.github.com/en/get-started/writing-on-github)

## 🧭 Takeaways

- A technical story needs problem, context, impact, constraints, and evidence.
- Honest constraints help reviewers understand engineering choices.
- Local impact is valid when it is observable and not inflated.
- Privacy-safe examples should use fictional or anonymized facts.

