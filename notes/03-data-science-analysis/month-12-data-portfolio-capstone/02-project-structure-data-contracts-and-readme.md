# Project Structure, Data Contracts, And README

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Organize a data portfolio project into predictable folders.
- Write a small data contract for expected input columns.
- Generate a README outline from project metadata.
- Keep raw data, prepared data, reports, and tests separate.
- Explain why folder structure is part of reproducibility.

## 🧠 Layman Explanation

A project folder is like a labeled workshop. If every tool is thrown into one box, you may still finish once, but nobody can repeat your work confidently. A clear structure tells future you, reviewers, and teammates where the data came from, where outputs go, and how to rerun the project.

> Key mental model: reproducibility starts when a stranger can find the input, the rules, the output, and the tests.

## 🌍 Why This Matters

Analyst portfolios often fail because the final report looks finished but the project cannot be rerun. Files have unclear names, charts are disconnected from data, and the README says what happened without explaining how to verify it.

Professional data work uses contracts. A data contract is a written expectation about columns, types, allowed values, privacy boundaries, and output artifacts. It does not need to be complicated to be valuable.

## 📚 Concept Walkthrough

| Folder Or File | Purpose | Portfolio Habit |
|---|---|---|
| `data/raw/` | Original synthetic input | Do not edit manually after creation |
| `data/prepared/` | Cleaned analysis-ready data | Rebuild from the pipeline |
| `reports/` | Markdown, JSON, charts, manifests | Publish only safe artifacts |
| `src/` | Reusable project code | Keep logic out of notebooks |
| `tests/` | Verification checks | Prove the pipeline still works |
| `README.md` | Project explanation | Explain rerun steps and limitations |

For this course repository, you are not creating these folders yet as real project files. You are learning the structure that the capstone code will generate in a workspace-local verification folder.

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


REQUIRED_COLUMNS = {
    "account_id": "Stable synthetic account identifier",
    "segment": "Customer segment used for grouping",
    "monthly_revenue": "Monthly recurring revenue in whole dollars",
    "support_tickets": "Ticket count during the analysis window",
    "usage_score": "Product usage score from 0 to 100",
    "renewed": "Whether the account renewed during the window",
}


@dataclass(frozen=True)
class ProjectMetadata:
    title: str
    audience: str
    decision: str
    limitation: str


def planned_paths(root: Path) -> dict[str, Path]:
    return {
        "raw_data": root / "data" / "raw" / "accounts.csv",
        "prepared_data": root / "data" / "prepared" / "accounts_prepared.csv",
        "report": root / "reports" / "portfolio-report.md",
        "manifest": root / "reports" / "manifest.json",
    }


def render_data_contract() -> str:
    rows = ["| Column | Meaning |", "|---|---|"]
    for column, meaning in REQUIRED_COLUMNS.items():
        rows.append(f"| `{column}` | {meaning} |")
    return "\n".join(rows)


def render_readme(metadata: ProjectMetadata) -> str:
    return f"""# {metadata.title}

## Audience

{metadata.audience}

## Decision

{metadata.decision}

## Data Contract

{render_data_contract()}

## Reproducibility

Run the pipeline from raw synthetic data to prepared data, report, and manifest.

## Limitation

{metadata.limitation}
"""


metadata = ProjectMetadata(
    title="Customer Retention Portfolio Analysis",
    audience="Customer success manager",
    decision="Prioritize which customer segment needs retention review.",
    limitation="Synthetic data supports portfolio practice, not real business policy.",
)

for label, path in planned_paths(Path("portfolio-project")).items():
    print(f"{label}: {path.as_posix()}")

print(render_readme(metadata))
```

This example separates path planning from README rendering. In a larger project, the same metadata can feed documentation, validation, and report generation.

## ⚠️ Common Mistakes

- Keeping generated reports beside raw data.
- Editing prepared files by hand and losing the ability to rebuild them.
- Writing a README that explains findings but not rerun steps.
- Using column names in code without documenting the data contract.
- Publishing raw data because it looks synthetic but was not checked.

## 💡 Reminder

If a reviewer cannot tell which files are inputs and which files are outputs, the project is not portfolio-ready yet.

## 🧼 Clean-Code Lens

- Use path-building functions instead of scattered string paths.
- Keep data contracts in one place.
- Generate documentation from project metadata where practical.
- Make output paths predictable and easy to delete/rebuild.

## 🧪 Practice Tasks

1. Add a `charts` output path to `planned_paths`.
2. Add an `analysis_window` field to `ProjectMetadata`.
3. Add an allowed-values note for the `renewed` column.
4. Write a README limitation for a public dataset with missing demographic fields.
5. Explain why `data/prepared/` should be rebuildable.

## ✅ Knowledge Check

1. What problem does a data contract solve?
2. Why should raw and prepared data live in different folders?
3. What should a portfolio README explain besides findings?
4. Why is predictable path planning safer than hardcoded scattered paths?
5. What is the risk of manually editing generated prepared data?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: contract, rerun path, raw versus generated output, README evidence
  WATCH: a nice report is weak if nobody can rebuild it
END

PRACTICE
BEGIN
  EXTEND: paths, metadata, allowed values, limitations
  EXPLAIN: prepared files are outputs, not manual source records
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [pandas user guide: IO tools](https://pandas.pydata.org/pandas-docs/stable/user_guide/io.html)

## 🧭 Takeaways

- Project structure is a reproducibility feature.
- A data contract makes expected columns and meanings reviewable.
- A strong README explains scope, rerun steps, outputs, and limitations.
