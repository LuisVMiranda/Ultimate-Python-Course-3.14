# 05 - README Quality Checklist With Python

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Turn README quality expectations into a structured checklist.
- Validate required sections and risky wording.
- Produce a review report that supports revision.
- Keep README review local and deterministic.
- Explain the limits of automated writing checks.

## 🧠 Layman Explanation

A checklist is a memory aid. It does not make you a better writer by itself, but it helps you avoid skipping important steps when you are tired or focused on code.

Python can turn a README checklist into repeatable feedback. The script can answer: "Which sections are missing? Did I use blocked claims? Did I include a privacy note?" It cannot answer: "Is this the best explanation?"

> Mental model: use automation to catch omissions, then use human judgment to improve the message.

## 🌍 Why This Matters

Professional teams often use review checklists for pull requests, releases, incident reports, and documentation. A beginner can practice that same habit with a README.

| Checklist Area | Example Rule | Why It Helps |
|---|---|---|
| Structure | Required sections exist | Prevents missing basics |
| Safety | No private markers | Reduces public-sharing risk |
| Honesty | No inflated claims | Protects portfolio trust |
| Evidence | Tests or sample output mentioned | Supports project claims |
| Maintenance | Known next steps documented | Shows realistic ownership |

## 📚 Concept Walkthrough

| Function | Responsibility | Clean-Code Benefit |
|---|---|---|
| `check_sections()` | Find missing headings | Small, testable rule |
| `check_blocked_terms()` | Find risky terms | Separate safety concern |
| `review_readme()` | Combine checks | One review entry point |
| `write_report()` | Save feedback | Side effect isolated |

This structure keeps reading, reviewing, and writing separate.

## 💻 Code Example

This script reviews a Markdown string and writes a JSON report. It uses local output only.

```python
from pathlib import Path
import json


REQUIRED_SECTIONS = (
    "# ",
    "## Project Summary",
    "## Features",
    "## Prerequisites",
    "## Setup",
    "## Usage",
    "## Evidence",
    "## Limitations",
    "## Privacy Notes",
)
BLOCKED_TERMS = ("password", "secret", "token", ".env", "production ready", "guaranteed")


def check_sections(markdown: str) -> list[str]:
    return [section for section in REQUIRED_SECTIONS if section not in markdown]


def check_blocked_terms(markdown: str) -> list[str]:
    lowered = markdown.lower()
    return [term for term in BLOCKED_TERMS if term in lowered]


def review_readme(markdown: str) -> dict[str, object]:
    missing_sections = check_sections(markdown)
    blocked_terms = check_blocked_terms(markdown)
    return {
        "missing_sections": missing_sections,
        "blocked_terms": blocked_terms,
        "ready_for_human_review": not missing_sections and not blocked_terms,
    }


def write_report(path: Path, report: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")


sample_readme = """# Study Ledger

## Project Summary

Study Ledger helps Python learners keep public learning evidence clear.

## Features

- Generates a Markdown learning log.

## Prerequisites

- Python 3.14

## Setup

Create a local generated folder.

## Usage

Run the script from the project root.

## Evidence

- Includes deterministic validation checks.

## Limitations

- Local-only practice project.

## Privacy Notes

- Use fictional data only.
"""

report = review_readme(sample_readme)
write_report(Path("generated/month02-readme-quality/readme-review.json"), report)
print(report["ready_for_human_review"])
```

The report gives revision data. A passing report means the draft is ready for human review, not ready for publication.

## ⚠️ Common Mistakes

- Letting the checklist become a substitute for proofreading.
- Checking exact headings but ignoring whether the content is useful.
- Blocking words too broadly without reviewing context.
- Saving reports outside a predictable generated folder.
- Forgetting to explain what "ready" means.

## 💡 Reminder

Automated README review should produce revision clues, not final approval.

## 🧼 Clean-Code Lens

- Keep constants near the rules that use them.
- Return dictionaries or dataclasses for structured reports.
- Keep file writing in one function.
- Use UTF-8 for Markdown and JSON.
- Give boolean fields names that explain their boundary.

## 🧪 Practice Tasks

1. Add `## Troubleshooting` as an optional section and report whether it is present.
2. Add a warning when the README has fewer than 200 characters.
3. Write a test case for a README missing `## Evidence`.
4. Explain why `ready_for_human_review` is safer than `approved`.

## ✅ Knowledge Check

1. Why is a checklist useful for README writing?
2. Why should file writing be separate from review logic?
3. What does `ready_for_human_review` mean?
4. Why are exact-heading checks limited?
5. What should a learner do after receiving a failed report?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: omissions, repeatability, revision habit
END

QUESTION 2
BEGIN
  CONSIDER: testability, side effects, focused functions
END

QUESTION 3
BEGIN
  CONSIDER: structure passed, blocked terms absent, still review
END

QUESTION 4
BEGIN
  CONSIDER: content quality, wording variations, context
END

QUESTION 5
BEGIN
  CONSIDER: missing sections, blocked terms, revise draft
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: dictionaries](https://docs.python.org/3.14/tutorial/datastructures.html#dictionaries)
- [GitHub Docs: About READMEs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes)

## 🧭 Takeaways

- README quality can be supported by repeatable checks.
- The checklist should catch missing structure and obvious risk.
- A passing automated report is not publication approval.
- Good review code separates checks, reports, and file writing.

