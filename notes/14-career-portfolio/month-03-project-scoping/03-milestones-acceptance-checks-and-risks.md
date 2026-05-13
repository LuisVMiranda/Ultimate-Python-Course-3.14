# 03 - Milestones, Acceptance Checks, And Risks

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Break a small utility into realistic milestones.
- Write acceptance checks before implementation.
- Identify common scope risks.
- Use Python to review milestone quality.
- Explain why a plan should include evidence, not only tasks.

## 🧠 Layman Explanation

A milestone is a checkpoint. It says, "When this part is done, we can prove it by checking these results."

A task like "make the report better" is fuzzy. A milestone like "generate a Markdown report with title, summary, and three bullet items" is testable. Good project scoping turns fuzzy hopes into visible checks.

> Mental model: a milestone is not done until its acceptance checks can be observed.

## 🌍 Why This Matters

Professional teams use acceptance criteria to reduce misunderstandings. A beginner can use the same habit at a smaller scale: define what done means before starting.

| Planning Item | Weak Example | Strong Example |
|---|---|---|
| Milestone | "Build parser" | "Read local JSON entries into validated records" |
| Acceptance check | "Works well" | "Rejects entries missing date or topic" |
| Risk | "Might be hard" | "Input format may change during practice" |
| Evidence | "I tested it" | "Unit test covers missing required field" |

## 📚 Concept Walkthrough

A useful project plan links milestones, checks, risks, and evidence.

| Part | Question It Answers | Example |
|---|---|---|
| Milestone | What work comes next? | Generate Markdown summary |
| Acceptance check | How will we know it works? | Summary includes total minutes |
| Risk | What could break scope? | Adding charts before basics |
| Evidence | What can be shown? | Test output or generated file |

## 💻 Code Example

This script reviews whether milestones include at least one acceptance check and one visible evidence item.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Milestone:
    title: str
    acceptance_checks: tuple[str, ...]
    risks: tuple[str, ...]
    evidence: tuple[str, ...]


def review_milestones(milestones: tuple[Milestone, ...]) -> list[str]:
    issues: list[str] = []
    if not milestones:
        return ["At least one milestone is required."]
    if len(milestones) > 5:
        issues.append("Too many milestones for a first version.")
    for milestone in milestones:
        if not milestone.acceptance_checks:
            issues.append(f"{milestone.title}: missing acceptance checks.")
        if not milestone.evidence:
            issues.append(f"{milestone.title}: missing evidence.")
        if not milestone.risks:
            issues.append(f"{milestone.title}: missing risk note.")
    return issues


plan = (
    Milestone(
        title="Validate entries",
        acceptance_checks=("Reject entries without date", "Reject negative minutes"),
        risks=("Input format may grow too soon",),
        evidence=("Unit test for invalid entry",),
    ),
    Milestone(
        title="Write Markdown summary",
        acceptance_checks=("Include title, totals, and next action"),
        risks=("Report may become too decorative",),
        evidence=("Generated sample summary file",),
    ),
)

print(review_milestones(plan))
```

The review encourages small visible progress. It does not replace implementation tests later.

## ⚠️ Common Mistakes

- Treating tasks as milestones without acceptance checks.
- Writing checks that cannot be observed.
- Planning six months of work for a beginner portfolio utility.
- Ignoring privacy and data risks because the project is small.
- Adding polish milestones before the core workflow works.

## 💡 Reminder

An acceptance check should let another person decide whether a milestone is done.

## 🧼 Clean-Code Lens

- Keep milestones as structured data.
- Make review rules deterministic.
- Use specific issue messages so the plan is easy to revise.
- Limit first-version milestone count.
- Keep risk notes practical rather than dramatic.

## 🧪 Practice Tasks

1. Write three milestones for a local habit-summary utility.
2. Add one acceptance check to each milestone.
3. Add one risk that could cause feature creep.
4. Add one evidence item that a reviewer could inspect.
5. Modify the code to reject acceptance checks shorter than four words.

## ✅ Knowledge Check

1. What is an acceptance check?
2. Why should a milestone include evidence?
3. Why can too many milestones be risky?
4. What is a feature-creep risk?
5. What does the milestone reviewer not prove?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: observable condition, done boundary, reviewer check
END

QUESTION 2
BEGIN
  CONSIDER: proof, portfolio artifact, trust
END

QUESTION 3
BEGIN
  CONSIDER: first version, time, focus, finishability
END

QUESTION 4
BEGIN
  CONSIDER: extra features, unclear limits, delayed completion
END

QUESTION 5
BEGIN
  CONSIDER: code correctness, full quality, human judgment
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: lists](https://docs.python.org/3.14/tutorial/datastructures.html#more-on-lists)
- [GitHub Docs: About issues](https://docs.github.com/en/issues/tracking-your-work-with-issues/about-issues)

## 🧭 Takeaways

- Milestones should be small, observable, and evidence-backed.
- Acceptance checks define what done means.
- Risk notes help prevent uncontrolled project growth.
- Planning quality can be reviewed with simple Python functions.

