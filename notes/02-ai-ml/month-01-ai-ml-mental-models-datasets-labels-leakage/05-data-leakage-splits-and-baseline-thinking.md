# Data Leakage, Splits, And Baseline Thinking

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain data leakage in plain language.
- Identify columns that reveal the answer too directly.
- Explain train, validation, and test splits.
- Build a simple majority-class baseline.
- Describe why a model can score well during practice and fail in production.

## 🧠 Layman Explanation

Data leakage happens when your model gets information during training or evaluation that it would not have at the moment of real prediction. It is like letting a student see the answer key before taking the exam.

> Key mental model: if the future or the answer sneaks into the features, the score is a mirage.

For example, imagine predicting whether a ticket is urgent. A column named `resolved_in_minutes` may reveal urgency because urgent tickets were handled faster. But when a new ticket arrives, you do not know how long it will take to resolve. That column leaks future information.

## 🌍 Why This Matters

Leakage is one of the most damaging ML mistakes because it creates false confidence. Teams may ship a model that looked excellent in experiments but collapses when real users arrive. Leakage can come from:

- Future information.
- Duplicated rows across train and test data.
- Columns created after the outcome.
- User IDs that memorize people instead of patterns.
- Preprocessing that learned from the full dataset before splitting.
- Labels accidentally included in feature columns.

Professional teams fight leakage with careful split rules, feature review, and simple baselines.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Leakage | Unfair information reaches the model | `closed_reason` used to predict priority |
| Train split | Data used to learn patterns | Past tickets used for fitting |
| Validation split | Data used to compare choices | Tune thresholds or features |
| Test split | Final held-back check | Estimate behavior on unseen data |
| Baseline | Simple comparison method | Predict most common label |
| Temporal split | Split by time order | Train on old tickets, test on newer tickets |

## 💻 Code Example

This example creates a majority-label baseline. If a future model cannot beat this simple baseline in meaningful ways, the project needs more work.

```python
from collections import Counter


def majority_label(labels: list[str]) -> str:
    if not labels:
        raise ValueError("At least one label is required.")

    counts = Counter(labels)
    return counts.most_common(1)[0][0]


def baseline_accuracy(labels: list[str]) -> float:
    prediction = majority_label(labels)
    correct = sum(1 for label in labels if label == prediction)
    return correct / len(labels)


training_labels = ["normal", "normal", "normal", "billing", "urgent"]

print(f"Baseline prediction: {majority_label(training_labels)}")
print(f"Baseline accuracy: {baseline_accuracy(training_labels):.0%}")
```

This baseline is intentionally simple. Its job is to reveal whether a more complex approach is actually adding value.

## 🕵️ Leakage Review Table

| Column | Leakage Risk | Reason |
|---|---|---|
| `reviewed_priority` | Always exclude as feature | This is the label |
| `resolved_in_minutes` | High | Known after the ticket is handled |
| `agent_reply_count` | Medium to high | May be known only after work begins |
| `customer_plan` | Context-dependent | Available early, but may encode business priority |
| `subject` | Usually acceptable | Available when ticket arrives |
| `created_at` | Useful with care | Enables temporal splits and drift checks |

## ⚠️ Common Mistakes

- Splitting data after sorting by label instead of shuffling or using time logic.
- Letting duplicate records appear in both train and test splits.
- Using post-outcome columns as features.
- Comparing a model to no baseline.
- Calling validation results "final" after tuning decisions on them.

## 💡 Reminder

A trustworthy evaluation should feel like the real future: the model only gets information that would be available at prediction time.

## 🧼 Clean-Code Lens

- Keep feature allowlists explicit.
- Write a leakage-review note for every suspicious column.
- Split data before learning statistics used for modeling.
- Use deterministic split rules so reports can be reproduced.
- Keep baseline code simple enough to audit.

## 🧪 Practice Tasks

1. Review five possible ticket columns and mark each as safe, suspicious, or leaking.
2. Explain why `resolved_at` should usually not be used to predict ticket priority at creation time.
3. Calculate the majority-class baseline for labels: `normal`, `normal`, `urgent`, `billing`, `normal`.
4. Design a time-based split for one year of monthly ticket data.
5. Write one sentence explaining why a high score with leakage is worse than a modest honest score.

## ✅ Knowledge Check

1. What is data leakage?
2. Why do teams use train, validation, and test splits?
3. What does a majority-class baseline measure?
4. Why can duplicate rows across splits inflate results?
5. When is a temporal split better than a random split?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: prediction-time availability, label copy, future information
END

TASK 2
BEGIN
  CONSIDER: known after outcome, not available at creation
END

TASK 3
BEGIN
  CONSIDER: count labels, most common normal, compare all labels
END

TASK 4
BEGIN
  CONSIDER: older months train, later month validation, final newest month test
END

TASK 5
BEGIN
  CONSIDER: false confidence, production failure, trust damage
END
```

## 🔗 Resources

- [Python 3.14 `collections.Counter` documentation](https://docs.python.org/3.14/library/collections.html#collections.Counter)
- [Python 3.14 `random` documentation](https://docs.python.org/3.14/library/random.html)
- [Google Machine Learning Crash Course: Training and Test Sets](https://developers.google.com/machine-learning/crash-course/training-and-test-sets/splitting-data)
- [scikit-learn documentation: Common pitfalls and recommended practices](https://scikit-learn.org/stable/common_pitfalls.html)

## 🧭 Takeaways

- Leakage makes evaluation look better than reality.
- Splits simulate future use when designed carefully.
- Baselines protect teams from overvaluing complexity.
- Honest modest results are more useful than impressive leaked results.

