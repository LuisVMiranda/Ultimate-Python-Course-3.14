# Portfolio Scope And Architecture

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Choose a desktop capstone scope that is realistic for a portfolio.
- Describe the user, workflow, data, and risks before writing widgets.
- Split a local desktop app into core, storage, UI, and handoff layers.
- Avoid portfolio projects that look impressive but hide fragile engineering.
- Create a small architecture plan that future code can follow.

## 🧠 Layman Explanation

A desktop portfolio app is like a small workshop tool. It does not need to run a giant company, but it should help one person do one real job clearly. If the tool is too vague, the code becomes random. If the tool is too large, the learner spends all their energy pretending to finish features instead of building the important parts well.

This month uses a local service-case tracker. Imagine a small repair desk, lab, school office, or internal support team. They need to record cases, set priorities, update statuses, and review the current queue. That is enough to show useful desktop engineering without pretending to be a full enterprise system.

> Key mental model: a portfolio capstone should prove disciplined decisions, not just a crowded screen.

## 🌍 Why This Matters

Hiring reviewers usually cannot spend hours exploring a beginner project. They look for signals. A clear desktop capstone shows that you can understand a user, shape a workflow, protect data, test logic, and explain tradeoffs.

| Portfolio Signal | Weak Version | Strong Version |
|---|---|---|
| Scope | "A management app" | "A local service-case tracker for fictional repair requests" |
| Architecture | Everything in one callback | Core, repository, UI helpers, Tkinter shell |
| Storage | Random text file writes | SQLite repository with parameterized queries |
| Safety | Raw errors and private paths | Friendly messages and local-only data |
| Testing | Manual clicking only | Headless core and repository tests |
| Handoff | Screenshot only | README, test command, known limits, next steps |

## 📚 Concept Walkthrough

Start with the workflow, then map it to modules. This prevents the UI from deciding the architecture by accident.

| Layer | Responsibility | Example In This Month |
|---|---|---|
| Domain model | Represents valid business data | `ServiceCase` |
| Validation | Rejects unusable input early | blank title, invalid priority, invalid status |
| Repository | Saves and loads records | SQLite queries |
| Presentation helpers | Formats rows and status text | display labels, counts, summaries |
| Tkinter shell | Owns widgets and event binding | form, table, buttons |
| Handoff | Explains how to run and review | tests, demo, manual GUI checklist |

## 💻 Code Example: Architecture Sketch

Save this as `architecture_sketch.py`.

```python
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AppScope:
    user: str
    job: str
    data_kept: tuple[str, ...]
    must_not_do: tuple[str, ...]


def describe_scope(scope: AppScope) -> str:
    data = ", ".join(scope.data_kept)
    limits = "; ".join(scope.must_not_do)
    return (
        f"User: {scope.user}\n"
        f"Job: {scope.job}\n"
        f"Local data: {data}\n"
        f"Boundaries: {limits}"
    )


def layer_plan() -> list[str]:
    return [
        "domain.py: validated ServiceCase records",
        "repository.py: SQLite persistence with parameterized SQL",
        "presenters.py: display rows and user-facing summaries",
        "app.py: Tkinter shell, explicit --show launch",
        "tests.py: headless model and repository checks",
    ]


def main() -> None:
    scope = AppScope(
        user="Fictional repair-desk coordinator",
        job="Track open service cases on one local computer",
        data_kept=("case title", "priority", "status", "short note"),
        must_not_do=(
            "store real customer secrets",
            "upload data",
            "run shell commands",
            "hide database paths from reviewers",
        ),
    )
    print(describe_scope(scope))
    print("\nPlanned layers:")
    for item in layer_plan():
        print(f"- {item}")


if __name__ == "__main__":
    main()
```

The example is small because scope planning should be boring and precise. A reviewer should understand the project before opening the GUI.

## ⚠️ Common Mistakes

- Starting with colors and layout before defining the user's job.
- Choosing a capstone that requires real private data to look useful.
- Mixing database code into button callbacks.
- Claiming production readiness when the app has only been clicked manually.
- Hiding limits instead of documenting them professionally.

## 💡 Reminder

Your capstone can be small. It cannot be vague.

## 🧼 Clean-Code Lens

- Name the user and workflow before naming files.
- Keep one responsibility per module.
- Make validation independent from Tkinter widgets.
- Keep storage local, explicit, and testable.
- Document limits as engineering honesty, not weakness.

## 🧪 Practice Tasks

1. Write a one-paragraph scope for a local inventory viewer.
2. List three pieces of data your capstone should never store.
3. Draw a five-layer architecture plan for a notes manager.
4. Identify which layer should format a table row for display.
5. Write one sentence explaining why GUI callbacks should not own SQL.

## ✅ Knowledge Check

1. Why should a portfolio desktop app start with a named user and workflow?
2. What problem appears when validation lives only inside Tkinter callbacks?
3. Which layer should own SQLite queries?
4. Why is "local-only" still a privacy-sensitive design?
5. What makes a documented limitation better than an implied promise?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  INCLUDE: user, job, data, boundary
  SEPARATE: model, repository, presenters, UI
  WATCH: private data, hidden paths, untested callbacks
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: scope clarity, testability, repository ownership, local privacy, honest handoff
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: tkinter](https://docs.python.org/3.14/library/tkinter.html)
- [Official Python 3.14 documentation: sqlite3](https://docs.python.org/3.14/library/sqlite3.html)
- [TkDocs: Tkinter tutorial](https://tkdocs.com/tutorial/)

## 🧭 Takeaways

- A strong capstone begins with a narrow, useful workflow.
- Architecture should make testing and handoff easier.
- Desktop apps can be local and still need privacy boundaries.
- Reviewers value clear tradeoffs more than feature sprawl.
