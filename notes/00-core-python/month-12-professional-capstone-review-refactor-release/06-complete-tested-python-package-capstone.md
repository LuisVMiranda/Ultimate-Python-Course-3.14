# 06 - Complete Tested Python Package Capstone

## 🎯 Learning Outcomes

By the end of this capstone, you will be able to:

- Build a small Python package from requirements to local release review.
- Combine parsing, validation, analysis, reporting, CLI design, and tests.
- Document a package so another person can run and evaluate it.
- Present the project as portfolio evidence with honest tradeoffs.

## 🧠 Layman Explanation

This capstone is the final "show your work" project for Core Python. It is not about using every feature in the language. It is about proving you can deliver a complete, understandable, tested tool.

The project is `taskaudit`: a package that reads a CSV export of tasks, finds risky work, and writes a Markdown report. It should feel like a tool a team lead, project coordinator, QA analyst, or operations teammate could use on a fake exported file.

> Mental model: a portfolio capstone should show judgment, not just code volume.

## 🌍 Why This Matters

A finished package demonstrates several job-ready skills at once:

- Planning scope.
- Modeling data.
- Validating input.
- Handling files safely.
- Writing small functions.
- Testing behavior.
- Creating a CLI.
- Documenting usage.
- Preparing release notes.
- Explaining limitations.

This is the bridge from "I learned Python syntax" to "I can complete a small professional Python project."

## 📚 Capstone Contract

| Requirement | Evidence |
|---|---|
| Project uses `src/` package layout | Folder tree and `pyproject.toml` |
| CLI accepts input CSV and output Markdown paths | `argparse` parser and README command |
| CSV rows are validated | Tests for missing fields and bad statuses |
| Risk rules are separated from file I/O | `analyzer.py` or equivalent module |
| Markdown report is generated | Sample report with fake data |
| Tests are discoverable | `python -m unittest discover` passes |
| README is reviewer-friendly | Install, usage, input, tests, limits |
| Release notes exist | `docs/release-notes.md` or README section |
| Privacy risks are addressed | Fake examples and safe error messages |

## 🗂️ Suggested Project Layout

```text
taskaudit/
  pyproject.toml
  README.md
  src/
    taskaudit/
      __init__.py
      cli.py
      models.py
      parsing.py
      analyzer.py
      reporting.py
  tests/
    test_analyzer.py
    test_parsing.py
    test_reporting.py
  examples/
    tasks.csv
  docs/
    release-notes.md
    portfolio-summary.md
```

Keep this structure boring. Boring structure is easy for reviewers to understand.

## 💻 Core Model Starter

The model layer should contain stable data shapes, not command-line parsing.

```python
from dataclasses import dataclass
from datetime import date


ALLOWED_PRIORITIES = {"low", "normal", "high"}
ALLOWED_STATUSES = {"todo", "doing", "blocked", "done"}


@dataclass(frozen=True)
class Task:
    task_id: str
    title: str
    owner: str
    due_date: date
    priority: str
    status: str


@dataclass(frozen=True)
class RiskSummary:
    total_tasks: int
    risky_tasks: int
    overdue_tasks: int
    blocked_tasks: int
    high_priority_open_tasks: int
```

These classes are simple on purpose. The capstone should prove clean thinking before clever abstractions.

## 💻 Analysis Starter

The analyzer should accept validated tasks. It should not parse CSV or write Markdown.

```python
from datetime import date


def is_overdue(task: Task, today: date) -> bool:
    return task.due_date < today and task.status != "done"


def is_high_priority_open(task: Task) -> bool:
    return task.priority == "high" and task.status != "done"


def is_risky(task: Task, today: date) -> bool:
    return task.status == "blocked" or is_overdue(task, today) or is_high_priority_open(task)
```

This code is small enough to test directly and clear enough to explain.

## 💻 Test Starter

Tests should prove behavior, not folder layout trivia.

```python
from datetime import date
from unittest import TestCase


class AnalyzerTests(TestCase):
    def test_completed_overdue_task_is_not_risky(self) -> None:
        task = Task(
            task_id="T-001",
            title="Archive finished report",
            owner="Avery",
            due_date=date(2026, 4, 1),
            priority="high",
            status="done",
        )

        self.assertFalse(is_risky(task, today=date(2026, 5, 1)))
```

This test documents a business decision: completed work should not remain risky just because its due date is in the past.

## 📄 Portfolio Summary Template

```text
# taskaudit Portfolio Summary

Problem:
Approach:
Main Python skills demonstrated:
Testing strategy:
Security and privacy decisions:
Tradeoffs:
What I would improve next:
```

This summary helps an interviewer understand your decisions quickly.

## 🔐 Final Safety Checklist

- Use fake task records only.
- Do not print full private rows on validation failure.
- Reject same resolved input and output paths.
- Keep report output separate from input data.
- Do not add shell commands around user-provided paths.
- Keep first release standard-library-first unless a dependency is justified.
- Review generated reports before sharing.
- Document that this is a learning package, not a production workflow system.

## ⚠️ Common Mistakes

- Treating the capstone as finished after the first successful run.
- Forgetting tests for invalid rows.
- Putting all code in one `main.py`.
- Making the README a diary instead of user documentation.
- Using real task data in examples.
- Claiming production readiness without deployment, monitoring, or security evidence.
- Adding extra features instead of polishing the core workflow.

## 💡 Reminder

The strongest beginner capstone is complete, tested, documented, and honest about its limits.

## 🧼 Clean-Code Lens

- Keep module responsibilities visible.
- Pass dates explicitly into risk functions for repeatable tests.
- Keep parsing, analysis, and reporting separate.
- Prefer clear names over short clever names.
- Write tests for edge cases before adding features.
- Keep portfolio notes focused on decisions and evidence.

## 🧪 Practice Tasks

1. Create the suggested package layout.
2. Write fake task CSV data with valid and invalid examples.
3. Implement validated parsing from CSV rows into `Task` records.
4. Implement risk analysis and summary counts.
5. Implement Markdown report generation.
6. Add CLI parsing and path validation.
7. Write tests for risk rules, invalid rows, and report output.
8. Write README usage instructions and release notes.
9. Write a portfolio summary explaining tradeoffs.

## ✅ Knowledge Check

1. Why should dates be passed into risk functions instead of hidden inside them?
2. What does the package layout communicate to a reviewer?
3. Why should invalid CSV rows have tests?
4. What belongs in the portfolio summary that does not belong in code comments?
5. Why is a complete small project better than an unfinished large one?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: pyproject, README, src package, tests, examples, docs
END

TASK 2
BEGIN
  CONSIDER: fake owner names, varied statuses, no private descriptions
END

TASK 3
BEGIN
  CONSIDER: required fields, date parsing, allowed priority, allowed status
END

TASK 4
BEGIN
  CONSIDER: overdue, blocked, high priority open, totals
END

TASK 5
BEGIN
  CONSIDER: heading, totals table, risky task list, sanitized output
END

TASK 6
BEGIN
  CONSIDER: argparse, input path, output path, today option, distinct paths
END

TASK 7
BEGIN
  CONSIDER: behavior tests, edge cases, report content, no real files unless temporary
END

TASK 8
BEGIN
  CONSIDER: install, usage, input format, tests, limits, 0.1.0 notes
END

TASK 9
BEGIN
  CONSIDER: problem, approach, tests, privacy, tradeoffs, next improvements
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: repeatability, reviewer signal, validation safety, decision story, finished scope
END
```

## 🔗 Resources

- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Python Packaging User Guide: Writing your `pyproject.toml`](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)

## 🧭 Takeaways

- Month 12 turns Core Python skills into one complete package.
- Clean boundaries make the package easier to test and explain.
- Release readiness includes docs, tests, fake examples, metadata, and limitations.
- Portfolio evidence should explain decisions, tradeoffs, and safety habits.
- A finished, honest, small package is stronger than a broad unfinished demo.

