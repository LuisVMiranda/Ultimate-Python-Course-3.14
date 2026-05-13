# 04 - Documentation, CLI, and User Experience

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a command-line interface that gives clear help and errors.
- Write documentation that helps a new user install, run, and trust the package.
- Use examples that are useful without exposing real private data.
- Explain limitations honestly in a project README.

## 🧠 Layman Explanation

User experience is not only for web pages. A command-line tool also has a user experience. The user sees the command names, help text, errors, examples, output files, and README. If those are confusing, the program feels unreliable even when the code is correct.

Documentation is the user's map. The CLI is the front door. Both should tell the truth about what the project does.

> Mental model: a tool is not finished until someone else can run it without you standing beside them.

## 🌍 Why This Matters

Junior developers often create tools for teammates: data cleanup scripts, log analyzers, report generators, test helpers, and automation commands. These tools need:

- Predictable command names.
- Clear required arguments.
- Safe defaults.
- Useful error messages.
- Copyable examples.
- Honest limitations.

Good documentation also becomes interview material. It shows how you think, not only what you typed.

## 📚 CLI Design Choices

| Choice | Good Default | Reason |
|---|---|---|
| Program name | `taskaudit` | Short and specific |
| Positional arguments | `input_csv` and `output_md` | Required files are visible |
| Optional flags | `--today YYYY-MM-DD` | Makes tests and examples repeatable |
| Error style | Field name and row number | Helpful without exposing full private rows |
| Exit status | Nonzero for failed validation | Works with automation |
| Help text | One sentence per option | Easier for beginners and reviewers |

## 💻 CLI Example

This parser focuses on user clarity. It keeps options minimal and names them after user intent.

```python
from argparse import ArgumentParser
from datetime import date
from pathlib import Path


def parse_iso_date(value: str) -> date:
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError("Use date format YYYY-MM-DD.") from exc


def build_parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="taskaudit",
        description="Audit task CSV files and write a Markdown risk report.",
    )
    parser.add_argument("input_csv", type=Path, help="Path to the task CSV file.")
    parser.add_argument("output_md", type=Path, help="Path for the Markdown report.")
    parser.add_argument(
        "--today",
        type=parse_iso_date,
        default=date.today(),
        help="Date used for overdue checks, in YYYY-MM-DD format.",
    )
    return parser
```

The `--today` option may seem unusual, but it makes examples and tests repeatable. A report run tomorrow should not surprise the learner during practice.

## 📄 README Structure

| Section | Purpose |
|---|---|
| Project summary | Explain the tool in two or three sentences |
| Features | List what the first release actually does |
| Install | Show local development install steps |
| Usage | Provide copyable commands with fake sample data |
| Input format | Describe required CSV columns |
| Tests | Show the quality command |
| Limitations | Say what the tool does not do yet |
| Privacy notes | Explain sample data and report safety |
| Portfolio notes | Explain what the project demonstrates |

## 💻 README Usage Example

Use fake data and stable commands.

```text
python -m taskaudit examples/tasks.csv reports/task-risk-report.md --today 2026-05-01
python -m unittest discover
```

The first command shows how a user runs the tool. The second shows how a reviewer checks behavior.

## 🔐 Documentation Safety

Documentation can leak data too. Avoid these mistakes:

- Do not paste real customer names into examples.
- Do not include screenshots with private folder paths or tokens.
- Do not tell users to run shell commands that delete files.
- Do not hide limitations such as "CSV only" or "local files only."
- Do not promise production security if the tool is a learning capstone.

## ⚠️ Common Mistakes

- Writing a README that explains the code but not how to run the tool.
- Showing commands that do not match the actual CLI.
- Using examples with real private data.
- Returning unclear errors like `invalid input`.
- Adding too many flags before the main workflow is polished.
- Forgetting to document test commands.

## 💡 Reminder

Documentation is part of the product. If the README is unclear, the package is harder to trust.

## 🧼 Clean-Code Lens

- Let `argparse` generate consistent help text.
- Keep option names user-centered.
- Make sample commands copyable.
- Keep examples fake, short, and realistic.
- Document expected input columns.
- Explain limitations without apologizing for focused scope.

## 🧪 Practice Tasks

1. Write the README summary for `taskaudit`.
2. Draft the CLI help text for each argument and option.
3. Create a fake `examples/tasks.csv` with five rows.
4. Write two copyable usage commands.
5. Add a limitations section with three honest non-features.

## ✅ Knowledge Check

1. Why does a command-line tool still need user experience design?
2. What makes a README usage command trustworthy?
3. Why is `--today` useful for a task-audit report?
4. What privacy risks can appear in documentation?
5. Why should limitations be documented?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: CSV input, risk detection, Markdown report, local package
END

TASK 2
BEGIN
  CONSIDER: input path, output path, today option, clear help
END

TASK 3
BEGIN
  CONSIDER: fake titles, fake owners, varied statuses, no private data
END

TASK 4
BEGIN
  CONSIDER: run report, run tests, stable paths
END

TASK 5
BEGIN
  CONSIDER: no live sync, no database, no authentication
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: front door, copyable, repeatable date, example leaks, honest scope
END
```

## 🔗 Resources

- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `datetime` documentation](https://docs.python.org/3.14/library/datetime.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [GitHub Docs: About READMEs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes)

## 🧭 Takeaways

- CLI design is user experience design.
- Good help text, safe errors, and copyable examples build trust.
- README files should explain installation, usage, tests, input, and limitations.
- Documentation must use fake data and avoid leaking secrets or private records.
- A focused tool is stronger when it clearly says what it does not do.
