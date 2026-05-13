# Skill-Gap Analysis And Learning Roadmaps

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Describe skill gaps without turning them into discouragement.
- Prioritize gaps by importance, current confidence, and project value.
- Build a small roadmap from structured gap data.
- Keep roadmap tasks specific enough to finish.

## 🧠 Layman Explanation

A skill gap is a missing bridge, not a personal defect. Once you name it clearly, you can decide whether to build it now, later, or not at all.

> Key mental model: a roadmap turns "I need to learn everything" into "I know the next honest step."

## 🌍 Why This Matters

Specialization exposes gaps. A learner interested in backend web work may need stronger HTTP, databases, authentication, and testing. A learner interested in data analysis may need statistics, pandas, visualization, and communication. Without a roadmap, every missing skill feels equally urgent.

| Gap Type | Example | Better Next Step |
|---|---|---|
| Concept gap | "I do not understand HTTP status codes." | Build a tiny status-code reference script. |
| Practice gap | "I have not written tests for this project." | Add three regression tests for known cases. |
| Evidence gap | "My README does not show the result." | Add a sanitized sample output section. |
| Safety gap | "I mention real customer data." | Replace it with fictional or anonymized facts. |

## 📚 Concept Walkthrough

A useful roadmap item should include:

- the gap,
- why it matters,
- one small task,
- a visible artifact,
- a review date or check-in point.

Avoid vague tasks like "learn security." Prefer "add input validation and explain one rejected input in the README."

## 💻 Code Example

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class SkillGap:
    skill: str
    importance: int
    confidence: int
    project_value: int
    next_task: str


def priority_score(gap: SkillGap) -> int:
    values = (gap.importance, gap.confidence, gap.project_value)
    if any(value < 1 or value > 5 for value in values):
        raise ValueError("Importance, confidence, and project value must be between 1 and 5.")
    return gap.importance + gap.project_value + (6 - gap.confidence)


def roadmap(gaps: list[SkillGap]) -> list[SkillGap]:
    return sorted(gaps, key=priority_score, reverse=True)


gaps = [
    SkillGap("Input validation", 5, 3, 5, "Add validation tests for three rejected examples."),
    SkillGap("Portfolio wording", 4, 2, 4, "Rewrite claims with evidence and limits."),
    SkillGap("Chart labeling", 3, 4, 3, "Add units and source notes to one chart."),
]

for gap in roadmap(gaps):
    print(f"{gap.skill}: priority {priority_score(gap)} -> {gap.next_task}")
```

## ⚠️ Common Mistakes

- Treating every gap as equally urgent.
- Writing roadmap tasks that are too large to finish.
- Hiding missing skills from yourself or reviewers.
- Confusing confidence with competence.
- Turning a roadmap into a public promise before you have evidence.

## 💡 Reminder

A useful gap is specific enough that you can do one small task this week.

## 🧼 Clean-Code Lens

- Validate score ranges before sorting.
- Keep priority logic in one function.
- Use task names that describe observable work.
- Avoid mutable global roadmap state.
- Keep generated roadmap text separate from private notes.

## 🧪 Practice Tasks

1. List five gaps for your current specialization direction.
2. Give each gap an importance, confidence, and project-value score.
3. Turn your top gap into a one-week task.
4. Name the artifact that will prove the task happened.
5. Add a `review_note` field to the code example.

## ✅ Knowledge Check

1. Why is a skill gap not the same thing as failure?
2. How does low confidence affect the priority score in the example?
3. Why should roadmap tasks be small?
4. What makes "learn testing" weaker than "add three regression tests"?
5. Why should private roadmap notes stay separate from public profile text?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: missing bridge, plan input, normal learning signal
END

QUESTION 2
BEGIN
  CONSIDER: 6 - confidence, lower confidence raises urgency
END

QUESTION 3
BEGIN
  CONSIDER: finishable, reviewable, less vague
END

QUESTION 4
BEGIN
  CONSIDER: specific action, visible artifact, clear scope
END

QUESTION 5
BEGIN
  WATCH: privacy, unfinished goals, public promises
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: sorting HOWTO](https://docs.python.org/3.14/howto/sorting.html)
- [GitHub Docs: About your profile](https://docs.github.com/en/account-and-profile/concepts/personal-profile)

## 🧭 Takeaways

- Skill gaps are planning data.
- Prioritization keeps specialization from becoming overwhelming.
- Small roadmap tasks create visible progress.
- Public positioning should be based on completed evidence, not private intentions.

