# Reproducible Experiments And Random State

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain reproducibility in plain language.
- Use `random_state` intentionally in scikit-learn examples.
- Record experiment settings in a JSON-friendly structure.
- Separate reproducible learning examples from production guarantees.
- Identify sources of drift that a random seed cannot solve.

## 🧠 Layman Explanation

Reproducibility means another person can follow your recipe and get the same kind of result. In ML, it does not mean the world never changes. It means your experiment leaves enough instructions to rerun the training path and understand the evidence.

> Key mental model: a random seed makes the shuffle repeatable; it does not make the model permanently true.

If you split data randomly today and differently tomorrow, a score change might come from the split, not the model. A fixed `random_state` makes small learning projects easier to compare.

## 🌍 Why This Matters

Portfolio projects often show a final score without enough context. Professional reviewers care about how the score was produced: data version, feature list, split settings, random state, estimator configuration, package versions, and evaluation method.

Reproducibility is also a reliability topic. If a model gets worse after retraining, the team needs enough evidence to decide whether the data changed, the code changed, or the evaluation changed.

## 📚 Concept Walkthrough

| Reproducibility Item | What It Controls | What It Does Not Control |
|---|---|---|
| `random_state` | Shuffle and model randomness in supported estimators | Real-world data drift |
| Data version | Which rows were used | Whether labels are correct |
| Feature list | Which inputs were used | Whether features are fair or useful |
| Package version | Which implementation ran | Future library behavior |
| Metric policy | How model quality was judged | Whether deployment is safe |

Seeds are useful, but they are not magic. Some hardware, parallel settings, external services, and changing datasets can still affect reproducibility.

## 💻 Code Example

```python
import json
from dataclasses import asdict, dataclass
from pathlib import Path

from sklearn.datasets import make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


@dataclass(frozen=True)
class ExperimentSettings:
    experiment_name: str
    data_version: str
    random_state: int
    validation_size: float
    metric: str
    estimator: str


def run_experiment(settings: ExperimentSettings) -> dict[str, object]:
    features, labels = make_classification(
        n_samples=80,
        n_features=5,
        n_informative=3,
        n_redundant=0,
        random_state=settings.random_state,
    )
    x_train, x_valid, y_train, y_valid = train_test_split(
        features,
        labels,
        test_size=settings.validation_size,
        random_state=settings.random_state,
        stratify=labels,
    )

    pipeline = make_pipeline(
        StandardScaler(),
        LogisticRegression(max_iter=1_000, random_state=settings.random_state),
    )
    pipeline.fit(x_train, y_train)
    predictions = pipeline.predict(x_valid)

    return {
        "settings": asdict(settings),
        "validation": {
            "rows": len(x_valid),
            "f1": f1_score(y_valid, predictions),
        },
        "risk_notes": [
            "Synthetic data is useful for code practice, not business claims.",
            "A fixed random state supports comparison but does not prove deployment readiness.",
        ],
    }


settings = ExperimentSettings(
    experiment_name="support-ticket-reproducibility-demo",
    data_version="synthetic-demo-v1",
    random_state=42,
    validation_size=0.25,
    metric="f1",
    estimator="StandardScaler + LogisticRegression",
)
report = run_experiment(settings)
Path("experiment-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps(report, indent=2))
```

The report stores settings beside results. That makes the score easier to interpret and compare later.

## ⚠️ Common Mistakes

- Saying "reproducible" while leaving the data source unnamed.
- Changing the random seed until the score looks better.
- Comparing two models that used different splits.
- Forgetting that synthetic data does not prove real-world usefulness.
- Treating package versions and environment assumptions as irrelevant.

## 💡 Reminder

Reproducibility is evidence discipline, not just a random seed.

## 🧼 Clean-Code Lens

- Store experiment settings in one object.
- Write settings and results to the same report.
- Use the same split policy for model comparisons.
- Make synthetic data warnings explicit.
- Do not use reproducibility language to hide small-data limitations.

## 🧪 Practice Tasks

1. Add `package_notes` to the experiment report.
2. Add `training_rows` to the validation section.
3. Run two reports with different random states and compare the F1 scores.
4. Add a warning when validation rows are fewer than 20.
5. Write a portfolio note explaining the limits of synthetic data.

## ✅ Knowledge Check

1. What does `random_state` make easier to repeat?
2. Why should data version appear in an experiment report?
3. Why is changing seeds until a score improves dishonest?
4. What can a fixed random seed fail to control?
5. Why should synthetic data results be labeled clearly?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: sklearn version note, Python version note, environment note
END

TASK 2
BEGIN
  CONSIDER: len(x_train), report structure, stable key
END

TASK 3
BEGIN
  CONSIDER: same settings except seed, compare reports, avoid cherry-picking
END

TASK 4
BEGIN
  CONSIDER: if len(x_valid) < 20, add risk note
END

TASK 5
BEGIN
  CONSIDER: code practice, not business evidence, no production claim
END
```

## 🔗 Resources

- [Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [scikit-learn glossary: random_state](https://scikit-learn.org/stable/glossary.html#term-random_state)
- [scikit-learn user guide: Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html)

## 🧭 Takeaways

- Reproducibility requires settings, data context, and evaluation context.
- Random seeds support fair comparisons but do not remove drift.
- Reports should make experiment assumptions visible.
- Honest reproducibility language improves portfolio credibility.

