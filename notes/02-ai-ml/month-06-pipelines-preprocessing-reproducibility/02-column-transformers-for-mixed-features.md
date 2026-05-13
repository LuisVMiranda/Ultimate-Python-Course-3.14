# Column Transformers For Mixed Features

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why mixed feature types need different preprocessing.
- Use `ColumnTransformer` for numeric and categorical columns.
- Build a small pipeline that accepts pandas DataFrames.
- Keep feature contracts explicit and reviewable.
- Avoid common preprocessing mistakes with categories, missing values, and leakage.

## 🧠 Layman Explanation

Not every feature should go through the same machine. Numbers, categories, and text need different preparation. A `ColumnTransformer` is like a mailroom sorter: numeric columns go to one desk, categorical columns go to another desk, and the prepared results are joined back together for the model.

> Key mental model: a column transformer routes each feature to the preprocessing step that matches its meaning.

If you treat `customer_plan="enterprise"` like a raw number, the model receives nonsense. If you scale category names, the code fails. Mixed data needs a clear map.

## 🌍 Why This Matters

Real business datasets rarely contain only clean numeric arrays. A support-ticket model might use message length, account age, previous ticket count, customer plan, channel, and region. Numeric features often need scaling or imputation. Categorical features often need one-hot encoding.

Professional teams expect this mapping to be explicit. It is part of the data contract and part of the review evidence.

## 📚 Concept Walkthrough

| Feature Type | Example | Preprocessing Need |
|---|---|---|
| Numeric continuous | `account_age_days` | Impute missing values, scale |
| Numeric count | `previous_tickets` | Validate nonnegative values, maybe scale |
| Categorical nominal | `plan` | One-hot encode |
| Categorical source | `channel` | One-hot encode and handle unknown values |
| Excluded field | `customer_email` | Keep out of the model |

`ColumnTransformer` is especially useful with pandas DataFrames because column names stay visible. That makes code easier to review than a bare list of column positions.

## 💻 Code Example

```python
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


NUMERIC_FEATURES = ["message_words", "account_age_days", "previous_tickets"]
CATEGORICAL_FEATURES = ["plan", "channel"]
TARGET = "was_escalated"


def build_ticket_frame() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"message_words": 80, "account_age_days": 120, "previous_tickets": 1, "plan": "basic", "channel": "email", TARGET: 0},
            {"message_words": 240, "account_age_days": 14, "previous_tickets": 6, "plan": "enterprise", "channel": "chat", TARGET: 1},
            {"message_words": 35, "account_age_days": 460, "previous_tickets": 0, "plan": "basic", "channel": "email", TARGET: 0},
            {"message_words": 120, "account_age_days": 90, "previous_tickets": 4, "plan": "pro", "channel": "phone", TARGET: 1},
            {"message_words": 70, "account_age_days": 300, "previous_tickets": 1, "plan": "pro", "channel": "email", TARGET: 0},
            {"message_words": 180, "account_age_days": 20, "previous_tickets": 5, "plan": "enterprise", "channel": "chat", TARGET: 1},
            {"message_words": 55, "account_age_days": 800, "previous_tickets": 0, "plan": "basic", "channel": "email", TARGET: 0},
            {"message_words": 145, "account_age_days": 45, "previous_tickets": 3, "plan": "pro", "channel": "phone", TARGET: 1},
            {"message_words": 90, "account_age_days": 210, "previous_tickets": 2, "plan": "basic", "channel": "chat", TARGET: 0},
            {"message_words": 260, "account_age_days": 10, "previous_tickets": 7, "plan": "enterprise", "channel": "phone", TARGET: 1},
            {"message_words": 40, "account_age_days": 600, "previous_tickets": 0, "plan": "basic", "channel": "email", TARGET: 0},
            {"message_words": 160, "account_age_days": 30, "previous_tickets": 4, "plan": "enterprise", "channel": "chat", TARGET: 1},
        ]
    )


def build_pipeline() -> Pipeline:
    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    preprocessor = ColumnTransformer(
        transformers=[
            ("numeric", numeric_pipeline, NUMERIC_FEATURES),
            ("categorical", categorical_pipeline, CATEGORICAL_FEATURES),
        ]
    )
    return Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", LogisticRegression(max_iter=1_000)),
        ]
    )


data = build_ticket_frame()
features = data[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
labels = data[TARGET]

x_train, x_valid, y_train, y_valid = train_test_split(
    features,
    labels,
    test_size=0.25,
    random_state=42,
    stratify=labels,
)

pipeline = build_pipeline()
pipeline.fit(x_train, y_train)
predictions = pipeline.predict(x_valid)
print({"f1": f1_score(y_valid, predictions)})
```

The categorical encoder uses `handle_unknown="ignore"` so a new category at prediction time does not crash the pipeline. That does not make every new category safe, but it makes the behavior explicit.

## ⚠️ Common Mistakes

- Passing private identifiers such as email addresses into one-hot encoding.
- Forgetting to impute missing values before scaling.
- Using column positions when named columns are available.
- Treating unknown categories as harmless without monitoring them.
- Changing `NUMERIC_FEATURES` without updating the report or tests.

## 💡 Reminder

Feature type is part of feature meaning. Preserve it in code.

## 🧼 Clean-Code Lens

- Keep feature-name constants near the pipeline builder.
- Use named columns instead of magic positions.
- Use one pipeline per feature family.
- Keep target and excluded fields out of the feature list.
- Make unknown-category behavior intentional.

## 🧪 Practice Tasks

1. Add a `region` categorical feature and update the pipeline.
2. Add a validation check that rejects negative `previous_tickets`.
3. Add `customer_email` to the raw data, then deliberately exclude it.
4. Print the feature names produced by the preprocessor after fitting.
5. Add a report field listing numeric and categorical features separately.

## ✅ Knowledge Check

1. Why do numeric and categorical features need different preprocessing?
2. What does `handle_unknown="ignore"` protect against?
3. Why is `customer_email` a bad model feature?
4. Why are named columns easier to review than column positions?
5. What should happen when the feature contract changes?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: CATEGORICAL_FEATURES, raw rows, OneHotEncoder path
END

TASK 2
BEGIN
  CONSIDER: loop rows, compare value < 0, raise ValueError
END

TASK 3
BEGIN
  CONSIDER: raw field allowed, feature list excludes it, privacy note
END

TASK 4
BEGIN
  CONSIDER: fitted preprocessor, get_feature_names_out
END

TASK 5
BEGIN
  CONSIDER: JSON keys, numeric_features, categorical_features
END
```

## 🔗 Resources

- [Python 3.14 documentation: data structures](https://docs.python.org/3.14/tutorial/datastructures.html)
- [scikit-learn user guide: ColumnTransformer for heterogeneous data](https://scikit-learn.org/stable/modules/compose.html#columntransformer-for-heterogeneous-data)
- [scikit-learn user guide: Preprocessing data](https://scikit-learn.org/stable/modules/preprocessing.html)
- [pandas documentation: DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html)

## 🧭 Takeaways

- Mixed feature tables need explicit preprocessing routes.
- Column names make pipelines easier to inspect and maintain.
- Unknown categories, missing values, and excluded identifiers are review topics.
- The feature contract must evolve with tests and report metadata.

