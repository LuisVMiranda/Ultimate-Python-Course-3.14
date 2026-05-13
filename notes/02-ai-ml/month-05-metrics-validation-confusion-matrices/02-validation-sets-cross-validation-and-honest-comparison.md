# Validation Sets, Cross-Validation, And Honest Comparison

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain training, validation, and test data in plain language.
- Use validation scores to compare model candidates.
- Use cross-validation for a more stable estimate on small datasets.
- Avoid tuning a model on final-test results.
- Write a repeatable comparison script with clear scoring.

## 🧠 Layman Explanation

Training data is practice. Validation data is a rehearsal. Test data is the final exam. If you keep checking the final exam while changing your answers, it stops being a final exam.

> Key mental model: validation helps you choose; final test helps you confirm.

Cross-validation repeats the rehearsal several times by splitting the data differently. It does not magically remove bias, but it gives a less fragile view than one lucky split.

## 🌍 Why This Matters

Hiring managers, clients, and technical reviewers do not just want a high score. They want to know whether the score was earned honestly. A model comparison that changes preprocessing, thresholds, or hyperparameters after looking at final-test performance is no longer a clean evaluation.

For privacy, only share aggregate validation results unless you have permission and a clear reason to show examples.

## 📚 Concept Walkthrough

| Data Split | Plain Meaning | Used For | Do Not Use For |
|---|---|---|---|
| Training | Examples the model learns from | Fitting model parameters | Final proof |
| Validation | Held-out rehearsal data | Choosing models, thresholds, and features | Public victory claims |
| Test | Final untouched check | Final estimate after decisions are frozen | Repeated tuning |
| Cross-validation | Several validation rehearsals | More stable comparison | Replacing independent review |

## 💻 Code Example

```python
from __future__ import annotations

from statistics import mean, stdev

from sklearn.datasets import make_classification
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def compare_classifiers() -> dict[str, dict[str, float]]:
    features, labels = make_classification(
        n_samples=80,
        n_features=5,
        n_informative=3,
        n_redundant=0,
        weights=[0.7, 0.3],
        random_state=42,
    )

    models = {
        "dummy_most_frequent": DummyClassifier(strategy="most_frequent"),
        "logistic_regression": make_pipeline(
            StandardScaler(),
            LogisticRegression(max_iter=1_000),
        ),
    }
    splitter = StratifiedKFold(n_splits=4, shuffle=True, random_state=42)

    results: dict[str, dict[str, float]] = {}
    for name, model in models.items():
        scores = cross_val_score(
            model,
            features,
            labels,
            cv=splitter,
            scoring="f1",
        )
        results[name] = {
            "mean_f1": mean(scores),
            "stdev_f1": stdev(scores),
        }
    return results


print(compare_classifiers())
```

This script compares a real candidate against a dummy baseline with the same split strategy. The scoring choice is explicit, and the scaler lives inside the pipeline so it is fitted only on each training fold.

## ⚠️ Common Mistakes

- Scaling or imputing the whole dataset before cross-validation.
- Picking the final metric after reading all model scores.
- Reporting one lucky split as if it proves the model is stable.
- Comparing models with different split rules.
- Treating cross-validation as permission to skip a final untouched test.

## 💡 Reminder

Every transformation that learns from data belongs inside the validation workflow.

## 🧼 Clean-Code Lens

- Store split settings in one obvious place.
- Keep baselines and candidate models in the same comparison function.
- Use a pipeline for learned preprocessing.
- Return mean and spread, not just the best-looking number.
- Make `random_state` explicit for reproducible learning exercises.

## 🧪 Practice Tasks

1. Explain training, validation, and test data to a nontechnical manager.
2. Modify the comparison script to use `accuracy` and explain what changes.
3. Add a third model name placeholder without changing the validation logic.
4. Write a warning comment about not fitting scalers outside the pipeline.

## ✅ Knowledge Check

1. Why does checking the final test set repeatedly weaken the evaluation?
2. What problem does cross-validation reduce?
3. Why should learned preprocessing live inside a pipeline?
4. What does standard deviation tell you about validation scores?
5. Why should the dummy baseline use the same split strategy as the candidate model?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: practice, rehearsal, final exam
END

TASK 2
BEGIN
  CONSIDER: scoring name, imbalance risk, comparison note
END

TASK 3
BEGIN
  CONSIDER: models dictionary, same cv, same scoring
END

TASK 4
BEGIN
  CONSIDER: leakage, training fold only, pipeline
END
```

## 🔗 Resources

- [Python 3.14 documentation: statistics](https://docs.python.org/3.14/library/statistics.html)
- [scikit-learn user guide: Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html)
- [scikit-learn user guide: Pipelines and composite estimators](https://scikit-learn.org/stable/modules/compose.html)
- [scikit-learn API: cross_val_score](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.cross_val_score.html)

## 🧭 Takeaways

- Validation is for decisions; final testing is for confirmation.
- Cross-validation gives a more stable estimate than one split.
- Pipelines prevent common preprocessing leakage.
- Honest comparison uses the same rules for every candidate.

