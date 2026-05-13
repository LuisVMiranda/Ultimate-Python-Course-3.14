# 04 - Small Utility Design With Python

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a small local utility around one workflow.
- Separate data preparation, validation, formatting, and file output.
- Write generated files into a controlled folder.
- Keep sample data fictional and portfolio-safe.
- Explain why utility design should stay boring before it becomes polished.

## 🧠 Layman Explanation

A small utility is a helper tool. It should do one useful job reliably before it tries to look impressive.

For a beginner portfolio, a boring useful utility is better than a flashy unfinished app. A reviewer can run it, read it, and understand the tradeoffs.

> Mental model: a good first utility has one clear job and very few hiding places.

## 🌍 Why This Matters

Many junior-level Python tasks involve small tools: formatting reports, checking files, summarizing records, or preparing evidence. Scoping these utilities well shows discipline.

| Design Choice | Strong Habit | Why It Helps |
|---|---|---|
| One workflow | Generate one planning brief | Easy to explain |
| Local files | Write under `generated/` | Avoids risky side effects |
| Fictional data | Practice without private records | Safer portfolio sharing |
| Separate functions | Validate, format, write | Easier to test |
| Plain output | Markdown and JSON | Easy to inspect |

## 📚 Concept Walkthrough

Design the utility in layers. Each layer should answer one question.

| Layer | Question | Example Function |
|---|---|---|
| Data | What facts describe the project? | `sample_project()` |
| Validation | Is the scope safe and complete? | `validate_project()` |
| Formatting | What should a reader see? | `format_scope_brief()` |
| Output | Where do files go? | `write_scope_pack()` |

## 💻 Code Example

This utility writes a small Markdown scope brief for a fictional practice project.

```python
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SmallUtility:
    name: str
    audience: str
    workflow: str
    outputs: tuple[str, ...]
    limits: tuple[str, ...]


def validate_project(project: SmallUtility) -> list[str]:
    issues: list[str] = []
    if len(project.outputs) == 0:
        issues.append("At least one output is required.")
    if len(project.outputs) > 3:
        issues.append("Too many outputs for a first version.")
    if not project.limits:
        issues.append("At least one project limit is required.")
    if "fictional" not in " ".join(project.limits).lower():
        issues.append("Limits should mention fictional data.")
    return issues


def format_scope_brief(project: SmallUtility, issues: list[str]) -> str:
    output_lines = "\n".join(f"- {item}" for item in project.outputs)
    limit_lines = "\n".join(f"- {item}" for item in project.limits)
    issue_lines = "\n".join(f"- {item}" for item in issues) or "- No blocking issues found."
    return (
        f"# {project.name} Scope Brief\n\n"
        f"## Audience\n\n{project.audience}\n\n"
        f"## Workflow\n\n{project.workflow}\n\n"
        f"## Outputs\n\n{output_lines}\n\n"
        f"## Limits\n\n{limit_lines}\n\n"
        f"## Review Issues\n\n{issue_lines}\n"
    )


def write_scope_pack(output_dir: Path, markdown: str) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / "scope-brief.md"
    target.write_text(markdown, encoding="utf-8")
    return target


project = SmallUtility(
    name="Practice Summary Helper",
    audience="beginner Python learners",
    workflow="Turn local fictional practice entries into a weekly Markdown summary.",
    outputs=("Markdown scope brief", "weekly summary draft"),
    limits=("Fictional data only", "No accounts", "No cloud sync"),
)

issues = validate_project(project)
brief = format_scope_brief(project, issues)
path = write_scope_pack(Path("generated/month03-small-utility-design"), brief)
print(path)
```

The utility is intentionally small. It creates a file the learner can inspect, revise, and discuss in a portfolio story.

## ⚠️ Common Mistakes

- Mixing validation, formatting, and file writing in one large function.
- Writing output into unpredictable folders.
- Using real names, private paths, or real customer examples.
- Designing five output formats before one works.
- Confusing "small" with "careless."

## 💡 Reminder

Small utilities still deserve clean design, privacy boundaries, and readable output.

## 🧼 Clean-Code Lens

- Keep side effects in one output function.
- Use `Path` for cross-platform filesystem paths.
- Keep generated files under a predictable folder.
- Let validation return issues that formatting can display.
- Choose plain Markdown before custom presentation formats.

## 🧪 Practice Tasks

1. Add a `required_input` field to `SmallUtility`.
2. Add a validation rule that rejects more than four limits.
3. Add a `## First Version` section to the Markdown output.
4. Explain why output should stay under `generated/`.
5. Rename one function to make its responsibility clearer.

## ✅ Knowledge Check

1. Why should a small utility have one workflow?
2. Why should file writing be isolated?
3. Why is Markdown a useful first output format?
4. Why should generated files stay in a predictable folder?
5. What does the validation function check in this lesson?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: focus, reviewability, finishable first version
END

QUESTION 2
BEGIN
  CONSIDER: side effects, testing, safer changes
END

QUESTION 3
BEGIN
  CONSIDER: readable, portable, portfolio-friendly
END

QUESTION 4
BEGIN
  CONSIDER: cleanup, safe paths, predictable output
END

QUESTION 5
BEGIN
  CONSIDER: outputs, limits, fictional data, feature count
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: reading and writing files](https://docs.python.org/3.14/tutorial/inputoutput.html#reading-and-writing-files)

## 🧭 Takeaways

- A small utility should have one clear workflow.
- Clean design separates data, validation, formatting, and output.
- Local generated files are safer and easier to inspect.
- Portfolio projects should prefer honest usefulness over complexity.

