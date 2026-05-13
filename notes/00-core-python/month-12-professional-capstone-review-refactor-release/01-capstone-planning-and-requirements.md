# 01 - Capstone Planning and Requirements

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Turn a vague Python project idea into a clear project contract.
- Define inputs, outputs, users, non-goals, and success criteria.
- Identify security, privacy, and reliability risks before writing code.
- Write capstone requirements that are small enough to finish and strong enough for a portfolio.

## 🧠 Layman Explanation

Starting a capstone without requirements is like starting a road trip by saying "drive somewhere useful." You may move for hours, but you will not know whether you arrived. Requirements give the project a destination, a route, and rules for deciding when the work is done.

This month uses a project called `taskaudit`. It reads work-task records from a CSV file, finds risky tasks, and writes a short Markdown report. The idea is intentionally ordinary: many real junior Python jobs involve cleaning files, validating records, and creating useful summaries.

> Mental model: a professional project starts with a promise small enough to keep.

## 🌍 Why This Matters

Employers rarely judge beginners by how many Python features they can list. They judge whether the developer can take a small messy problem and deliver something reliable. A clear capstone plan helps you:

- Avoid building features nobody asked for.
- Make tests meaningful because the expected behavior is known.
- Protect private data by deciding what the program should never print or store.
- Explain the finished project in interviews.
- Keep the project scope realistic instead of endlessly expanding it.

## 📚 Project Contract

| Contract Part | `taskaudit` Decision | Why It Matters |
|---|---|---|
| User | A team lead reviewing exported task data | Gives examples a real audience |
| Input | CSV file with task records | Keeps the first release simple |
| Output | Markdown risk report | Easy to read, diff, and attach to a portfolio |
| Main behavior | Flag overdue, blocked, or high-priority tasks | Creates useful business value |
| Non-goal | Connecting to live task apps | Avoids credentials, APIs, and broad scope |
| Safety rule | Do not print full private task descriptions in errors | Reduces privacy leakage |
| Done means | Tests pass, docs explain usage, report examples are sanitized | Creates release-quality evidence |

## 💻 Requirements Example

Use plain text before code. A beginner-friendly requirement should be readable by a non-programmer and precise enough for a test.

```text
TASK-001
The program must read a CSV file containing id, title, owner, due_date, priority, and status.

TASK-002
The program must reject rows with missing id, title, due_date, priority, or status.

TASK-003
The program must treat status values as one of: todo, doing, blocked, done.

TASK-004
The program must mark a task as risky when it is overdue, blocked, or high priority.

TASK-005
The program must write a Markdown report containing totals and risk categories.
```

These are not implementation steps. They describe behavior. Later tests can prove whether the behavior exists.

## 💻 Small Planning Helper

This tiny helper shows how a requirement can become a structured record. It is not the whole capstone; it is a way to keep project notes organized.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Requirement:
    code: str
    behavior: str
    risk: str


def format_requirement(requirement: Requirement) -> str:
    return f"{requirement.code}: {requirement.behavior} [risk: {requirement.risk}]"


example = Requirement(
    code="TASK-004",
    behavior="Mark overdue, blocked, or high-priority tasks as risky.",
    risk="Incorrect risk logic could hide urgent work.",
)

print(format_requirement(example))
```

The important habit is not the dataclass itself. The habit is naming behavior and risk before code spreads across files.

## 🔐 Safety and Privacy Planning

Task data can contain names, customer references, internal deadlines, and private descriptions. Treat it as sensitive even in a beginner project.

| Risk | Safer Project Choice |
|---|---|
| Printing full rows in tracebacks | Report row numbers and field names instead |
| Using real company exports as examples | Create fake sample data |
| Overwriting input files | Write reports to a separate output path |
| Adding live API credentials | Keep first release file-based |
| Hiding invalid rows silently | Count invalid rows and fail clearly |

## ⚠️ Common Mistakes

- Writing code before deciding what "done" means.
- Adding database, web, and API features before the file-based tool works.
- Writing requirements that describe implementation instead of behavior.
- Using personal or company data in sample files.
- Treating validation as an optional feature.
- Forgetting non-goals, which makes the project expand forever.

## 💡 Reminder

Good requirements protect focus. They tell you what to build, what to test, and what to ignore for the first release.

## 🧼 Clean-Code Lens

- Write behavior requirements before module names.
- Keep the first version small and file-based.
- Give every requirement one reason it matters.
- Convert repeated requirements into tests later.
- Record non-goals so scope decisions are visible.
- Treat input data as untrusted from the first design note.

## 🧪 Practice Tasks

1. Write a one-paragraph project pitch for `taskaudit`.
2. Define six behavior requirements for the first release.
3. Write three explicit non-goals.
4. List five invalid input cases the program must handle.
5. Create a privacy checklist for sample files, logs, and reports.

## ✅ Knowledge Check

1. Why should a capstone include non-goals?
2. What is the difference between a behavior requirement and an implementation step?
3. Why is CSV input still a security and privacy boundary?
4. What should "done" mean for a beginner professional package?
5. Why should sample data be fake?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: user, task data, risk report, portfolio value
END

TASK 2
BEGIN
  CONSIDER: input fields, validation, risk rules, output report, errors, tests
END

TASK 3
BEGIN
  CONSIDER: no live API, no database, no authentication, no real company data
END

TASK 4
BEGIN
  CONSIDER: missing field, bad date, unknown status, empty id, invalid priority
END

TASK 5
BEGIN
  CONSIDER: fake samples, row numbers, no full private rows, separate output path
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: scope, behavior, untrusted input, tests plus docs, privacy
END
```

## 🔗 Resources

- [Python 3.14 `csv` documentation](https://docs.python.org/3.14/library/csv.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [GitHub Docs: About READMEs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes)

## 🧭 Takeaways

- A capstone plan is a behavior promise, not a feature wish list.
- Requirements make tests easier to write and project scope easier to defend.
- File-based tools still need privacy and validation rules.
- Non-goals are a professional tool for finishing.
- Portfolio projects are stronger when they explain decisions and tradeoffs.

