# Classification With Logistic Regression

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Recognize a classification problem from its target.
- Train a basic logistic regression classifier with scikit-learn.
- Use a pipeline to scale numeric features before fitting.
- Compare classifier accuracy against a dummy baseline.
- Explain why a classifier should not be trusted only because it runs.

## 🧠 Layman Explanation

Classification means choosing a category. A spam filter chooses spam or not spam. A support model chooses escalated or not escalated. A medical triage tool might choose low, medium, or high risk, but it needs serious review before real use.

> Key mental model: a classifier predicts a label, not a measured amount.

Logistic regression is a common first classifier. Despite the name, it is used for classification. It learns weights for features and turns those weights into class predictions.

## 🌍 Why This Matters

Many job-market ML tasks begin with classification: churn risk, fraud flags, ticket routing, content moderation, defect detection, or lead scoring. A good beginner classifier should be boring in the right ways: clear features, deterministic split, baseline comparison, and documented limits.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Class label | Category to predict | `True` for escalated, `False` for not escalated |
| Logistic regression | Linear classifier with regularization | First practical classifier baseline |
| Scaling | Put numeric features on comparable ranges | Helps many linear models train reliably |
| Pipeline | Ordered model workflow | Fit preprocessing and model together |
| Accuracy | Fraction of correct predictions | Simple first metric for balanced labels |

## 💻 Code Example

```python
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


FEATURE_NAMES = ["message_words", "account_age_days", "previous_tickets"]


def build_support_ticket_data() -> tuple[list[list[float]], list[bool]]:
    features = [
        [84, 120, 1],
        [240, 14, 6],
        [35, 460, 0],
        [120, 90, 4],
        [70, 300, 1],
        [180, 20, 5],
        [55, 800, 0],
        [145, 45, 3],
        [90, 210, 2],
        [260, 10, 7],
        [40, 600, 0],
        [160, 30, 4],
    ]
    was_escalated = [
        False,
        True,
        False,
        True,
        False,
        True,
        False,
        True,
        False,
        True,
        False,
        True,
    ]
    return features, was_escalated


def compare_classifier_to_baseline() -> dict[str, float]:
    features, labels = build_support_ticket_data()
    x_train, x_valid, y_train, y_valid = train_test_split(
        features,
        labels,
        test_size=0.25,
        random_state=42,
        stratify=labels,
    )

    baseline = DummyClassifier(strategy="most_frequent")
    baseline.fit(x_train, y_train)
    baseline_predictions = baseline.predict(x_valid)

    classifier = make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=1_000),
    )
    classifier.fit(x_train, y_train)
    classifier_predictions = classifier.predict(x_valid)

    return {
        "baseline_accuracy": accuracy_score(y_valid, baseline_predictions),
        "classifier_accuracy": accuracy_score(y_valid, classifier_predictions),
    }


scores = compare_classifier_to_baseline()
print(scores)
```

The pipeline fits the scaler only on training data because the scaler is inside the model workflow. That is safer than manually scaling the full dataset before splitting.

## 🔍 Classification Review Table

| Review Question | Good Sign | Risk Sign |
|---|---|---|
| Is the target categorical? | Values are classes such as `True` or `"billing"` | Target is a continuous number |
| Are labels balanced enough for accuracy? | Both classes appear in useful amounts | One class dominates heavily |
| Are features available before prediction? | Message length and account age are known | Future resolution outcome is included |
| Is there a baseline? | Dummy classifier score is reported | Only the trained model score appears |
| Are identifiers excluded? | Ticket IDs are kept out of `features` | Emails or IDs become model input |

## ⚠️ Common Mistakes

- Forgetting that logistic regression is a classifier.
- Scaling all rows before the train/validation split.
- Reporting accuracy without comparing it to a majority-class baseline.
- Using labels that are created after the decision point as features.
- Treating a tiny teaching dataset as proof of real-world performance.

## 💡 Reminder

A classifier is only useful when its features are available, lawful, relevant, and better than a baseline.

## 🧼 Clean-Code Lens

- Put feature and label construction in a named function.
- Keep `FEATURE_NAMES` beside the feature order.
- Use a pipeline when preprocessing must be learned from training data.
- Return metric dictionaries for reports.
- Document which label value counts as the positive class.

## 🧪 Practice Tasks

1. Add a fourth feature named `customer_tier_score` and document what it means.
2. Change the baseline to `strategy="stratified"` with `random_state=42`.
3. Print both validation labels and classifier predictions for review.
4. Explain why `resolution_minutes` would be leakage if the goal is early escalation prediction.
5. Add a check that `len(FEATURE_NAMES)` matches the number of values in each feature row.

## ✅ Knowledge Check

1. What makes a problem a classification task?
2. Why does this lesson use `StandardScaler` inside a pipeline?
3. Why is a dummy classifier still useful when it seems too simple?
4. What kind of feature would create leakage in this support-ticket example?
5. Why is accuracy not enough for serious model approval?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: numeric score, known before escalation decision, feature order
END

TASK 2
BEGIN
  CONSIDER: DummyClassifier, stratified, random_state, compare score
END

TASK 3
BEGIN
  CONSIDER: y_valid, classifier_predictions, side-by-side review
END

TASK 4
BEGIN
  CONSIDER: future outcome, unavailable at prediction time, leakage
END

TASK 5
BEGIN
  CONSIDER: loop through rows, len row, raise ValueError
END
```

## 🔗 Resources

- [Python 3.14 data structures tutorial](https://docs.python.org/3.14/tutorial/datastructures.html)
- [scikit-learn `LogisticRegression`](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html)
- [scikit-learn `Pipeline`](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.Pipeline.html)
- [scikit-learn `StandardScaler`](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html)
- [scikit-learn `accuracy_score`](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.accuracy_score.html)

## 🧭 Takeaways

- Classification predicts categories.
- Logistic regression is a strong first classifier when features are numeric and reviewed.
- Pipelines help keep learned preprocessing inside the training workflow.
- A classifier must beat a baseline and survive leakage review before it deserves trust.

