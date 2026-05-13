# Reproducibility And Analysis Contracts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain reproducibility in everyday language.
- Describe an analysis contract before writing code.
- Build a small repeatable summary from tabular data.
- Identify hidden choices that make reports hard to trust.
- Write report wording that avoids exposing private records.

## 🧠 Layman Explanation

Reproducibility means another careful person can follow your steps and get the same result from the same inputs. It is like a recipe: if the ingredients, tools, and steps are clear, the dish should not depend on the chef remembering a secret move.

In data work, the "recipe" includes input files, column names, cleaning rules, filters, calculations, software versions, and output files. An analysis contract writes those expectations down so the code can check them.

> Key mental model: reproducible analysis is a promise that the result can be rebuilt, not just admired.

## 🌍 Why This Matters

Analysts often need to refresh weekly reports, explain why a number changed, hand work to a teammate, or defend a finding during a review. A notebook full of manual clicks and hidden assumptions can collapse under pressure. A repeatable workflow gives teams a way to inspect inputs, rerun calculations, and compare outputs.

This lesson uses synthetic support tickets. The same habits apply to sales dashboards, survey summaries, incident reports, finance reconciliations, public datasets, and portfolio projects.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Professional Use |
|---|---|---|
| Input contract | What files and columns must exist | Reject wrong data early |
| Transformation rule | How raw data becomes metrics | Make calculations reviewable |
| Output artifact | The report, table, chart, or metadata file | Create evidence that can be shared |
| Rerun check | Proof the workflow can run again | Catch hidden manual steps |
| Privacy boundary | What raw values must not appear in public output | Protect users and employers |

An analysis contract does not need to be complicated. It should answer: what do we need, what do we create, what do we refuse, and what do we warn about?

## 💻 Code Example

```python
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


REQUIRED_COLUMNS = {"ticket_id", "team", "priority", "status", "hours_to_first_reply"}


@dataclass(frozen=True)
class SupportMetric:
    team: str
    ticket_count: int
    urgent_open_count: int
    average_first_reply_hours: float


def validate_columns(frame: pd.DataFrame) -> None:
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        names = ", ".join(sorted(missing))
        raise ValueError(f"Missing required column(s): {names}")


def summarize_support(frame: pd.DataFrame) -> list[SupportMetric]:
    validate_columns(frame)
    clean = frame.copy()
    clean["hours_to_first_reply"] = pd.to_numeric(
        clean["hours_to_first_reply"],
        errors="raise",
    )
    clean["is_urgent_open"] = (
        clean["priority"].eq("Urgent") & clean["status"].eq("open")
    )

    grouped = clean.groupby("team", sort=True).agg(
        ticket_count=("ticket_id", "count"),
        urgent_open_count=("is_urgent_open", "sum"),
        average_first_reply_hours=("hours_to_first_reply", "mean"),
    )

    return [
        SupportMetric(
            team=str(index),
            ticket_count=int(row.ticket_count),
            urgent_open_count=int(row.urgent_open_count),
            average_first_reply_hours=round(float(row.average_first_reply_hours), 2),
        )
        for index, row in grouped.iterrows()
    ]


def build_public_lines(metrics: list[SupportMetric]) -> list[str]:
    lines = ["# Support Summary", ""]
    for metric in metrics:
        lines.append(
            f"- {metric.team}: {metric.ticket_count} ticket(s), "
            f"{metric.urgent_open_count} urgent open ticket(s), "
            f"{metric.average_first_reply_hours:.2f} average reply hour(s)."
        )
    return lines
```

The code checks the input contract before calculating. It also reports by team, not by individual customer or ticket details.

## ⚠️ Common Mistakes

- Saving a final report without saving the input rules.
- Trusting column positions instead of column names.
- Mixing exploration, cleanup, reporting, and file writing in one long cell.
- Publishing raw ticket IDs or private comments in a portfolio report.
- Re-running only part of the notebook and calling the result reproducible.

## 💡 Reminder

Before writing the analysis, write the contract in plain English: input, transformation, output, refusal, warning.

## 🧼 Clean-Code Lens

- Keep validation separate from calculation.
- Keep calculation separate from report wording.
- Return structured values instead of loose rows when the output shape matters.
- Use aggregate report lines for public artifacts.
- Treat every generated number as something a teammate may audit later.

## 🧪 Practice Tasks

1. Add a required `created_month` column to the contract.
2. Add a warning when a team has fewer than three tickets.
3. Add a report line that explains what input file was used.
4. Add a validation rule that rejects negative reply hours.
5. Rewrite the contract for a sales report instead of a support report.

## ✅ Knowledge Check

1. What does reproducibility mean in data analysis?
2. Why should required columns be checked before grouping?
3. Why does the example copy the `DataFrame` before adding a derived column?
4. What privacy rule does the public report follow?
5. What belongs in an analysis contract?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: rebuild same result, schema check, avoid mutation surprises, aggregate output, input-transform-output rules
  WATCH: raw identifiers and hidden notebook state
END

PRACTICE
BEGIN
  ADD: created_month, low-count warning, input note, negative check, sales vocabulary
  KEEP: contract first, report second
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `typing` documentation](https://docs.python.org/3.14/library/typing.html)
- [pandas essential basic functionality guide](https://pandas.pydata.org/pandas-docs/stable/user_guide/basics.html)
- [pandas `DataFrame.groupby` documentation](https://pandas.pydata.org/pandas-docs/stable/reference/api/pandas.DataFrame.groupby.html)

## 🧭 Takeaways

- Reproducibility starts with visible assumptions.
- Input contracts protect reports from quiet data drift.
- Public analysis artifacts should summarize private data without exposing raw records.
