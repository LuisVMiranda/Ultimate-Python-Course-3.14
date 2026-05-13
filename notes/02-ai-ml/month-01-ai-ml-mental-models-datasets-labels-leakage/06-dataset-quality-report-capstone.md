# Dataset Quality Report Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Combine dataset inspection, privacy review, label review, and leakage review.
- Generate a structured dataset quality report as JSON.
- Recommend whether a dataset is ready for modeling.
- Explain limitations honestly for portfolio use.
- Keep the project modular and testable.

## 🧠 Layman Explanation

A dataset quality report is a pre-flight checklist for ML. Before a pilot takes off, they check the aircraft. Before an ML engineer trains a model, they check the data.

> Key mental model: a quality report turns "I think this dataset is fine" into reviewable evidence.

The report does not need to be perfect. It should make the important risks visible: missing values, label imbalance, sensitive fields, leakage-prone columns, and unclear assumptions.

## 🌍 Why This Matters

This capstone is portfolio-friendly because it proves a rare beginner skill: restraint. Many projects jump straight to a model. A stronger project shows that you can inspect data, protect users, document limitations, and decide not to train when the evidence is weak.

In real teams, this kind of report helps data scientists, engineers, managers, security reviewers, and domain experts discuss the same facts.

## 📚 Concept Walkthrough

| Report Section | Purpose | Example Question |
|---|---|---|
| Dataset shape | Understand size and structure | How many rows and columns exist? |
| Missing values | Spot incomplete evidence | Which columns are often blank? |
| Label balance | Find dominant labels | Is one class overwhelming the others? |
| Privacy review | Reduce harm and exposure | Which fields identify people? |
| Leakage review | Protect evaluation honesty | Which fields reveal the answer or future? |
| Recommendation | Decide next action | Train later, collect more labels, or revise scope? |

## 💻 Code Example

This compact version reads a CSV and writes a JSON report. In a real project, you would add tests and more domain-specific review rules.

```python
import csv
import json
from collections import Counter
from pathlib import Path


SENSITIVE_HINTS = {"email", "phone", "address", "token", "password"}
LEAKAGE_HINTS = {"resolved", "closed", "reviewed_priority", "outcome"}


def read_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        columns = list(reader.fieldnames or [])
        rows = [dict(row) for row in reader]
    return columns, rows


def count_missing(columns: list[str], rows: list[dict[str, str]]) -> dict[str, int]:
    missing: Counter[str] = Counter({column: 0 for column in columns})
    for row in rows:
        for column in columns:
            if not row.get(column, "").strip():
                missing[column] += 1
    return dict(missing)


def find_columns_by_hint(columns: list[str], hints: set[str]) -> list[str]:
    flagged: list[str] = []
    for column in columns:
        normalized = column.lower()
        if any(hint in normalized for hint in hints):
            flagged.append(column)
    return flagged


def build_quality_report(path: Path, label_column: str) -> dict[str, object]:
    columns, rows = read_rows(path)
    if label_column not in columns:
        raise ValueError(f"Missing label column: {label_column}")

    feature_columns = [column for column in columns if column != label_column]
    labels = Counter(row.get(label_column, "").strip() or "<missing>" for row in rows)
    sensitive_columns = find_columns_by_hint(feature_columns, SENSITIVE_HINTS)
    leakage_columns = find_columns_by_hint(feature_columns, LEAKAGE_HINTS)

    ready_for_modeling = bool(rows) and not sensitive_columns and not leakage_columns

    return {
        "dataset": str(path),
        "row_count": len(rows),
        "columns": columns,
        "candidate_feature_columns": feature_columns,
        "label_column": label_column,
        "missing_by_column": count_missing(columns, rows),
        "label_distribution": dict(labels),
        "privacy_review": {"sensitive_columns": sensitive_columns},
        "leakage_review": {"suspicious_columns": leakage_columns},
        "recommendation": (
            "Proceed to baseline modeling only after human review."
            if ready_for_modeling
            else "Do not train yet; resolve flagged data risks first."
        ),
    }


report = build_quality_report(Path("support_tickets.csv"), "reviewed_priority")
Path("dataset-quality-report.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8",
)
```

The recommendation is conservative on purpose. A beginner report should avoid pretending that automated checks replace human review.

## 🧪 Suggested Test Cases

| Test | Expected Result |
|---|---|
| Missing label column | Raises a clear `ValueError` |
| Empty CSV with headers | Reports zero rows and no false confidence |
| Sensitive column name | Flags the column for privacy review |
| Leakage-like column name | Flags the column before modeling |
| Mixed labels | Counts each label category correctly |

## ⚠️ Common Mistakes

- Writing a report that only says "looks good."
- Treating automatic privacy hints as complete privacy review.
- Saving reports with raw private examples.
- Training anyway after finding leakage.
- Forgetting to include limitations and next steps.

## 💡 Reminder

The best capstone report is useful to a reviewer who has not seen your code.

## 🧼 Clean-Code Lens

- Keep reading, counting, flagging, and report-building in separate functions.
- Use `dict[str, object]` for flexible report output, but keep internal helper functions precise.
- Raise errors for invalid inputs instead of producing misleading reports.
- Save JSON with indentation so humans can review it.
- Do not include raw message bodies in public reports.

## 🧪 Practice Tasks

1. Create a small `support_tickets.csv` file with at least six rows.
2. Run the report builder and inspect the JSON output.
3. Add one sensitive column and confirm it is flagged.
4. Add one leakage-prone column and write a recommendation explaining why it should be excluded.
5. Draft a portfolio README section summarizing the report honestly.

## ✅ Knowledge Check

1. Why is a dataset quality report useful before model training?
2. What does the capstone report check automatically?
3. Why should the report avoid raw private examples?
4. Why is the recommendation conservative?
5. What human review is still needed after this automated report?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: headers, rows, label column, missing value, safe fake data
END

TASK 2
BEGIN
  CONSIDER: row_count, missing_by_column, label_distribution, recommendation
END

TASK 3
BEGIN
  CONSIDER: email-like name, privacy_review, sensitive_columns
END

TASK 4
BEGIN
  CONSIDER: resolved, closed, future information, exclude from features
END

TASK 5
BEGIN
  CONSIDER: purpose, checks, risks found, next steps, no exaggerated claims
END
```

## 🔗 Resources

- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Google Machine Learning Crash Course: Data](https://developers.google.com/machine-learning/crash-course/data-numerical)
- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework)

## 🧭 Takeaways

- A dataset quality report is evidence, not decoration.
- Missing values, label balance, privacy risks, and leakage risks belong in the first ML month.
- Conservative recommendations protect users and project credibility.
- The capstone prepares you to train models later with better judgment.
