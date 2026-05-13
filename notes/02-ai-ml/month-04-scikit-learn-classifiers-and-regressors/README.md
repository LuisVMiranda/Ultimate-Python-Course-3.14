# Month 04: scikit-learn Classifiers And Regressors

## 🎯 Month Goal

By the end of this month, learners can train first practical scikit-learn classification and regression models, compare them against honest baselines, avoid validation leakage, and produce a small reproducible model report.

## Required Prior Knowledge

- Core Python functions, lists, dictionaries, files, exceptions, and small modules.
- AI/ML Month 01 concepts: datasets, labels, leakage, privacy, and baseline thinking.
- AI/ML Month 02 concepts: NumPy arrays, shape, dtype, vectorized thinking, and training-only transformations.
- AI/ML Month 03 concepts: pandas data contracts, cleaning decisions, feature tables, and reproducible exports.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | scikit-learn estimator mental model and dummy baselines | Fit simple baseline models and explain why they matter. |
| 2 | Classification with logistic regression | Train a first classifier and compare it with a majority-class baseline. |
| 3 | Regression with tree-based models | Train a first regressor and compare it with a median-value baseline. |
| 4 | Leakage-safe splits, reports, and capstone | Produce a reproducible baseline prediction model package. |

## 📚 Lessons

1. `01-estimator-mental-model-and-baseline-workflow.md`
2. `02-classification-with-logistic-regression.md`
3. `03-regression-with-random-forest-baselines.md`
4. `04-train-test-splits-and-leakage-safe-fitting.md`
5. `05-model-reports-reproducibility-and-safe-artifacts.md`
6. `06-baseline-prediction-model-capstone.md`

## 🧪 Capstone

Build a **baseline prediction model** for a cleaned support-ticket dataset. The project should:

- Load a reviewed feature table from earlier data-preparation work.
- Separate identifiers, features, and labels before modeling.
- Split data into training and validation sets deterministically.
- Train a dummy baseline and one real scikit-learn estimator.
- Compare model performance with simple metrics.
- Save a JSON model report with assumptions, metrics, features, risks, and next steps.
- Explain why the baseline is or is not good enough for a real decision.

## 🧼 Quality Gates

- Learner can explain the scikit-learn `fit` and `predict` pattern.
- Learner can choose classification versus regression based on the target.
- Learner can compare a trained model against a simple dummy baseline.
- Learner can keep validation data out of training-only fitting decisions.
- Learner can document metrics, feature choices, privacy risks, and limitations.
- Learner can describe why a model artifact must not be loaded from an untrusted source.

## 🔗 Core References

- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [scikit-learn Getting Started](https://scikit-learn.org/stable/getting_started.html)
- [scikit-learn User Guide](https://scikit-learn.org/stable/user_guide.html)
- [scikit-learn `DummyClassifier`](https://scikit-learn.org/stable/modules/generated/sklearn.dummy.DummyClassifier.html)
- [scikit-learn `DummyRegressor`](https://scikit-learn.org/stable/modules/generated/sklearn.dummy.DummyRegressor.html)
- [scikit-learn `train_test_split`](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.train_test_split.html)

