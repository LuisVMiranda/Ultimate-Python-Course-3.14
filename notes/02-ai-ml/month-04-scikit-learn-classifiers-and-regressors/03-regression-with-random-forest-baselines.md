# Regression With Random Forest Baselines

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Recognize a regression problem from its target.
- Train a basic random forest regressor.
- Compare regression predictions against a median dummy baseline.
- Interpret mean absolute error in plain language.
- Explain why model complexity should be controlled and documented.

## 🧠 Layman Explanation

Regression means predicting a number. Instead of asking "which class is this?", regression asks "how much?" or "how long?" Examples include delivery time, ticket resolution minutes, monthly cost, or expected demand.

> Key mental model: a regressor predicts an amount, and the error should be measured in units people understand.

A random forest regressor combines many decision trees. Each tree makes a prediction, and the forest averages them. It can model non-linear patterns, but it can also become heavy or overfit if you do not control it.

## 🌍 Why This Matters

Many business ML projects are regression projects: forecast cost, estimate wait time, predict usage, or rank expected workload. Professional reviewers care about the size of the error, not just whether the code runs. "Off by 8 minutes" is easier to discuss than an abstract score.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Regression target | Number to predict | Resolution minutes or expected cost |
| Random forest | Many decision trees averaged together | Flexible baseline for tabular data |
| MAE | Average absolute miss | Explains error in target units |
| `random_state` | Reproducibility setting | Makes teaching results stable |
| `max_depth` | Tree complexity limit | Reduces overfitting and memory use |

## 💻 Code Example

```python
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split


FEATURE_NAMES = ["message_words", "account_age_days", "previous_tickets"]


def build_resolution_time_data() -> tuple[list[list[float]], list[float]]:
    features = [
        [40, 600, 0],
        [75, 180, 1],
        [120, 90, 3],
        [220, 20, 6],
        [55, 700, 0],
        [160, 45, 4],
        [95, 240, 2],
        [260, 12, 8],
        [70, 365, 1],
        [140, 80, 4],
        [30, 900, 0],
        [210, 30, 7],
    ]
    resolution_minutes = [18, 30, 50, 95, 20, 70, 38, 120, 28, 62, 14, 105]
    return features, resolution_minutes


def compare_regressor_to_baseline() -> dict[str, float]:
    features, target = build_resolution_time_data()
    x_train, x_valid, y_train, y_valid = train_test_split(
        features,
        target,
        test_size=0.25,
        random_state=42,
    )

    baseline = DummyRegressor(strategy="median")
    baseline.fit(x_train, y_train)
    baseline_predictions = baseline.predict(x_valid)

    regressor = RandomForestRegressor(
        n_estimators=100,
        max_depth=4,
        random_state=42,
    )
    regressor.fit(x_train, y_train)
    regressor_predictions = regressor.predict(x_valid)

    return {
        "baseline_mae_minutes": mean_absolute_error(y_valid, baseline_predictions),
        "regressor_mae_minutes": mean_absolute_error(y_valid, regressor_predictions),
    }


scores = compare_regressor_to_baseline()
print(scores)
```

The score is mean absolute error, or MAE. If MAE is `12.0`, the model misses by about 12 minutes on average for the validation rows.

## 📏 Regression Metrics

| Metric | Plain Meaning | Beginner Use |
|---|---|---|
| MAE | Average absolute miss | Best first metric for explainability |
| RMSE | Larger misses hurt more | Useful when big errors are especially costly |
| R2 | Variance explained compared with a simple baseline | Useful later, but easier to misuse early |
| Median baseline | Always predict the training median | Robust reference for skewed numeric targets |

## ⚠️ Common Mistakes

- Using classification metrics for numeric predictions.
- Reporting MAE without units.
- Training a large forest without setting reproducibility controls.
- Optimizing the validation set repeatedly until it stops being honest.
- Predicting a number that is not actually useful for a real decision.

## 💡 Reminder

Regression errors should be explained in the units of the target.

## 🧼 Clean-Code Lens

- Name target variables with units, such as `resolution_minutes`.
- Limit model complexity in teaching examples.
- Compare against a dummy regressor before celebrating.
- Keep feature names close to feature order.
- Store metric names with units in reports.

## 🧪 Practice Tasks

1. Add `priority_score` as a fourth feature and update `FEATURE_NAMES`.
2. Change the baseline to `strategy="mean"` and compare MAE.
3. Lower `max_depth` to `2` and observe whether validation MAE changes.
4. Write a sentence explaining whether a 20-minute MAE is acceptable for support planning.
5. Add a guard that rejects negative `resolution_minutes` values.

## ✅ Knowledge Check

1. What makes a prediction task regression instead of classification?
2. Why is MAE easier to explain than many other metrics?
3. Why is a median dummy regressor a useful reference?
4. What can happen if a random forest is too complex for a small dataset?
5. Why should metric names include units in reports?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: feature order, numeric value, available before prediction
END

TASK 2
BEGIN
  CONSIDER: DummyRegressor, mean strategy, compare MAE
END

TASK 3
BEGIN
  CONSIDER: max_depth, simpler trees, validation metric
END

TASK 4
BEGIN
  CONSIDER: business tolerance, staffing decision, cost of error
END

TASK 5
BEGIN
  CONSIDER: any value below zero, raise ValueError, invalid target
END
```

## 🔗 Resources

- [Python 3.14 floating point tutorial](https://docs.python.org/3.14/tutorial/floatingpoint.html)
- [scikit-learn `RandomForestRegressor`](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestRegressor.html)
- [scikit-learn `DummyRegressor`](https://scikit-learn.org/stable/modules/generated/sklearn.dummy.DummyRegressor.html)
- [scikit-learn `mean_absolute_error`](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.mean_absolute_error.html)
- [scikit-learn model evaluation guide](https://scikit-learn.org/stable/modules/model_evaluation.html)

## 🧭 Takeaways

- Regression predicts numeric amounts.
- MAE is a practical first metric because it uses target units.
- Random forests are useful but need complexity and reproducibility controls.
- A regressor is not meaningful until it is compared with a simple baseline.

