# Label Quality, Bias, And Ground Truth

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a label means in supervised learning.
- Recognize that "ground truth" can still be imperfect.
- Measure simple label distribution and disagreement.
- Identify label bias risks in real workflows.
- Recommend label-review improvements before modeling.

## 🧠 Layman Explanation

A label is the answer key a model studies. If the answer key is messy, unfair, outdated, or inconsistent, the model learns that mess.

> Key mental model: labels are not automatically truth; they are recorded human or system decisions.

Imagine training a ticket-priority model from old support tickets. If the old team often marked enterprise customers urgent but ignored smaller customers with the same problem, the model may learn the old unfair pattern. It can look "accurate" because it matches history, while still being bad for users.

## 🌍 Why This Matters

Labels come from human reviewers, business rules, sensors, logs, surveys, or external systems. Each source can be wrong in a different way:

- Human reviewers can disagree.
- Old rules can encode outdated policy.
- Logs can reflect broken systems.
- Surveys can underrepresent certain groups.
- A "resolved" ticket may mean closed quickly, not solved well.

Professional AI work asks whether the label is suitable for the decision, not just whether the label exists.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Label | Recorded answer used for training | `urgent`, `normal`, `billing` |
| Ground truth | The best available known answer | Reviewed priority after quality check |
| Noisy label | Label that may be wrong | Rushed reviewer decision |
| Label bias | Systematic unfair or misleading label pattern | VIP customers labeled urgent more often |
| Inter-reviewer agreement | How often reviewers match | Two agents classify same ticket |
| Label policy | Rules for assigning labels | What qualifies as urgent |

## 💻 Code Example

This example compares two reviewers on the same small set of tickets. Agreement is not the whole story, but low agreement is a signal that the label policy needs work.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class ReviewPair:
    ticket_id: str
    reviewer_a: str
    reviewer_b: str


def calculate_agreement(reviews: list[ReviewPair]) -> float:
    if not reviews:
        raise ValueError("At least one review pair is required.")

    matches = 0
    for review in reviews:
        if review.reviewer_a == review.reviewer_b:
            matches += 1

    return matches / len(reviews)


sample_reviews = [
    ReviewPair("T-100", "urgent", "urgent"),
    ReviewPair("T-101", "billing", "normal"),
    ReviewPair("T-102", "normal", "normal"),
]

agreement = calculate_agreement(sample_reviews)
print(f"Reviewer agreement: {agreement:.0%}")
```

If reviewers disagree often, the next step is not a more complex model. The next step is usually clearer labeling rules and review examples.

## 🧭 Label Quality Checklist

| Check | Good Sign | Risky Sign |
|---|---|---|
| Clear policy | Reviewers know each label definition | Labels depend on mood or queue pressure |
| Recent examples | Labels match current workflow | Old labels reflect retired policy |
| Multiple reviewers | Disagreements can be found | One unchecked source defines truth |
| Edge-case notes | Ambiguous cases are documented | Hard cases are silently guessed |
| Fairness review | Groups are not systematically mislabeled | History reflects unequal treatment |

## ⚠️ Common Mistakes

- Treating old business decisions as objective truth.
- Ignoring reviewer disagreement.
- Using labels that were created for a different purpose.
- Hiding ambiguous examples instead of documenting them.
- Measuring only overall accuracy and missing harm to smaller groups.

## 💡 Reminder

Before asking a model to learn labels, ask whether a careful person would trust those labels.

## 🧼 Clean-Code Lens

- Keep label names consistent across files and reports.
- Store label-policy notes beside the dataset report.
- Validate labels against an allowlist.
- Raise errors for unknown labels instead of silently accepting them.
- Keep fairness and quality questions visible in the analysis output.

## 🧪 Practice Tasks

1. Write definitions for `urgent`, `billing`, and `normal` support-ticket labels.
2. Create five sample tickets and assign labels using your definitions.
3. Ask what might cause two reviewers to disagree on one sample.
4. Design one rule for resolving ambiguous labels.
5. Add an allowlist check for valid labels in a dataset inspection plan.

## ✅ Knowledge Check

1. Why can "ground truth" still be imperfect?
2. What does reviewer agreement help reveal?
3. How can label bias appear in historical support-ticket data?
4. Why should unknown labels raise a review warning?
5. What should a team improve before modeling if labels are inconsistent?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: clear criteria, examples, exclusions
END

TASK 2
BEGIN
  CONSIDER: consistent policy, edge cases, documented uncertainty
END

TASK 3
BEGIN
  CONSIDER: vague definitions, missing context, customer status bias
END

TASK 4
BEGIN
  CONSIDER: second review, escalation rule, label notes
END

TASK 5
BEGIN
  CONSIDER: allowed_labels set, unknown counter, report warning
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `statistics` documentation](https://docs.python.org/3.14/library/statistics.html)
- [Google Machine Learning Crash Course: Classification](https://developers.google.com/machine-learning/crash-course/classification)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)

## 🧭 Takeaways

- Labels are recorded decisions, not guaranteed truth.
- Label quality controls model quality.
- Reviewer disagreement is evidence, not embarrassment.
- Bias can live inside labels even when code is clean.

