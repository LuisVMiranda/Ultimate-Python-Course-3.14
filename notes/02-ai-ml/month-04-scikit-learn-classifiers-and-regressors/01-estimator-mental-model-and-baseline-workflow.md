# Estimator Mental Model And Baseline Workflow

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the scikit-learn estimator pattern in everyday language.
- Separate features `X` from target values `y`.
- Train dummy classification and regression baselines.
- Compare a real model idea against a simple reference point.
- Identify early leakage and privacy mistakes before modeling begins.

## 🧠 Layman Explanation

A scikit-learn model is like a trainee. You show it examples during `fit`, then ask it for predictions during `predict`. The model should only learn from the training examples you allow it to see.

> Key mental model: `fit` is learning from past examples; `predict` is making a decision for examples the model should not already know.

Before training a serious model, professionals build a baseline. A baseline is a boring reference model, such as "always predict the most common class" or "always predict the median value." If your trained model cannot beat that, the project is not ready for more complexity.

## 🌍 Why This Matters

Beginner ML projects often celebrate the first model that runs. Real teams ask a harder question: did this model beat a simple, honest alternative? Baselines prevent expensive false confidence. They also help reviewers understand whether the data contains useful signal or whether the model is only memorizing convenient patterns.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Estimator | A scikit-learn object that can learn from data | Classifiers, regressors, transformers |
| `fit` | Learn from training examples | Build the model's internal rules |
| `predict` | Generate outputs for examples | Class labels or numeric values |
| `X` | Feature table | Inputs available before the decision |
| `y` | Target values | Labels or numbers the model tries to predict |
| Dummy baseline | Simple reference model | Checks whether complexity is justified |

## 💻 Code Example

```python
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.metrics import accuracy_score, mean_absolute_error
from sklearn.model_selection import train_test_split


def classification_baseline() -> float:
    features = [
        [84, 120],
        [240, 14],
        [35, 460],
        [120, 90],
        [70, 300],
        [180, 20],
        [55, 800],
        [145, 45],
    ]
    labels = [False, True, False, True, False, True, False, True]

    x_train, x_valid, y_train, y_valid = train_test_split(
        features,
        labels,
        test_size=0.25,
        random_state=42,
        stratify=labels,
    )

    baseline = DummyClassifier(strategy="most_frequent")
    baseline.fit(x_train, y_train)
    predictions = baseline.predict(x_valid)
    return accuracy_score(y_valid, predictions)


def regression_baseline() -> float:
    features = [
        [3, 10],
        [8, 25],
        [2, 5],
        [15, 40],
        [6, 18],
        [12, 30],
        [4, 12],
        [20, 55],
    ]
    target_minutes = [18, 45, 12, 70, 30, 58, 22, 95]

    x_train, x_valid, y_train, y_valid = train_test_split(
        features,
        target_minutes,
        test_size=0.25,
        random_state=42,
    )

    baseline = DummyRegressor(strategy="median")
    baseline.fit(x_train, y_train)
    predictions = baseline.predict(x_valid)
    return mean_absolute_error(y_valid, predictions)


print(f"Classification baseline accuracy: {classification_baseline():.2f}")
print(f"Regression baseline MAE: {regression_baseline():.2f} minutes")
```

This code does not claim to solve a business problem. It creates a reference point so later models can be judged honestly.

## 🔍 Baseline Choices

| Task Type | Target Example | Useful Baseline | What It Tests |
|---|---|---|---|
| Classification | Escalated or not | Most frequent class | Does the model beat guessing the common outcome? |
| Classification | Category label | Stratified dummy | Does the model beat label distribution guessing? |
| Regression | Resolution minutes | Median value | Does the model beat a robust central value? |
| Regression | Monthly spend | Mean value | Does the model beat an average estimate? |

## ⚠️ Common Mistakes

- Training a model before defining the baseline.
- Including identifiers such as `ticket_id`, email, or customer name in `X`.
- Calling validation data "test data" and then tuning decisions against it repeatedly.
- Comparing classification and regression models with the wrong metric.
- Treating a good-looking baseline as proof that the model is safe for real decisions.

## 💡 Reminder

Every model needs a boring opponent before it earns attention.

## 🧼 Clean-Code Lens

- Keep feature-building separate from model training.
- Name `features`, `labels`, and `target` clearly.
- Set `random_state` in teaching examples so results are reproducible.
- Keep identifiers out of feature arrays unless there is a reviewed reason.
- Return metrics from functions instead of only printing them.

## 🧪 Practice Tasks

1. Change the classification baseline to `strategy="stratified"` and set `random_state=42`.
2. Add a short comment explaining what each feature column means.
3. Replace the regression target with estimated support cost and choose a baseline.
4. Write a two-sentence note explaining why `ticket_id` should not be in `features`.
5. Add a guard that rejects an empty feature list before training.

## ✅ Knowledge Check

1. What does `fit` do in the scikit-learn workflow?
2. Why should a learner train a dummy baseline before a complex model?
3. What is the difference between `X` and `y`?
4. Why can identifiers create privacy or memorization risk?
5. Which baseline would you choose for a numeric target and why?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: DummyClassifier, stratified, random_state, compare accuracy
END

TASK 2
BEGIN
  CONSIDER: message_words, account_age_days, available before prediction
END

TASK 3
BEGIN
  CONSIDER: numeric target, DummyRegressor, median or mean, MAE
END

TASK 4
BEGIN
  CONSIDER: identifier, privacy, memorization, no general pattern
END

TASK 5
BEGIN
  CONSIDER: if not features, raise ValueError, fail early
END
```

## 🔗 Resources

- [Python 3.14 data structures tutorial](https://docs.python.org/3.14/tutorial/datastructures.html)
- [scikit-learn Getting Started](https://scikit-learn.org/stable/getting_started.html)
- [scikit-learn `DummyClassifier`](https://scikit-learn.org/stable/modules/generated/sklearn.dummy.DummyClassifier.html)
- [scikit-learn `DummyRegressor`](https://scikit-learn.org/stable/modules/generated/sklearn.dummy.DummyRegressor.html)
- [scikit-learn `train_test_split`](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.train_test_split.html)

## 🧭 Takeaways

- scikit-learn models usually follow the `fit` then `predict` workflow.
- Features and targets have different responsibilities.
- Baselines protect learners from overvaluing the first model that runs.
- Privacy and leakage checks start before model training.

