# 03 - Setup, Usage, and Example Sections

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Write setup instructions that a stranger can follow.
- Separate installation, usage, and example output.
- Avoid unsafe copy-paste instructions in beginner READMEs.
- Explain prerequisites without assuming hidden local knowledge.
- Use Python to check whether required README sections are present.

## 🧠 Layman Explanation

Setup instructions are like a recipe. A recipe that says "cook it the usual way" only works for someone who already knows the dish. A README should not assume the reader has your folders, your terminal history, or your memory.

Usage instructions show what the project does after setup. Example output shows what success looks like.

> Mental model: setup gets the reader to the door; usage shows what happens after they open it.

## 🌍 Why This Matters

Professional projects are easier to review when setup is boring and predictable. Even for a small learner project, clear instructions show respect for the reader's time.

| Section | Reader Need | Portfolio Signal |
|---|---|---|
| Prerequisites | What must already exist | Environment awareness |
| Setup | How to prepare locally | Reproducibility mindset |
| Usage | How to run the project | Practical clarity |
| Example output | What success looks like | Testable communication |
| Troubleshooting | What to check if it fails | Support mindset |

## 📚 Concept Walkthrough

| Term | Plain Definition | README Example |
|---|---|---|
| Prerequisite | Required tool or knowledge | Python 3.14 |
| Setup | Preparation before running | Create sample input file |
| Usage | Main command or workflow | Run the script with a path |
| Example output | Expected result | Generated Markdown file |

Avoid instructions that ask readers to paste secrets, run unknown remote scripts, or modify global settings for a tiny portfolio project. Beginner READMEs should prefer local, reversible practice.

## 💻 Code Example

This checker looks for common setup and usage headings. It keeps the rule simple so a beginner can understand the feedback.

```python
REQUIRED_HEADINGS = (
    "## Prerequisites",
    "## Setup",
    "## Usage",
    "## Example Output",
)


def missing_headings(markdown: str) -> list[str]:
    return [heading for heading in REQUIRED_HEADINGS if heading not in markdown]


def review_setup_sections(markdown: str) -> str:
    missing = missing_headings(markdown)
    if missing:
        return "Missing sections: " + ", ".join(missing)
    return "Setup and usage sections are present."


draft = """# Study Ledger

## Prerequisites

- Python 3.14

## Setup

Create a local `generated/` folder for practice output.

## Usage

Run the script from the project root.

## Example Output

The script writes `PUBLIC_LEARNING_LOG.md`.
"""

print(review_setup_sections(draft))
```

This script checks section presence, not correctness. A human still needs to read the instructions.

## ⚠️ Common Mistakes

- Writing "install dependencies" without naming them.
- Showing usage before setup.
- Including commands that depend on private local folders.
- Omitting example output, so the reader cannot tell success from failure.
- Treating "works on my machine" as documentation.

## 💡 Reminder

Good setup instructions name the starting point, the action, and the expected result.

## 🧼 Clean-Code Lens

- Keep heading checks explicit and readable.
- Return missing items as data before turning them into a message.
- Avoid executing shell commands from README validation scripts.
- Use conservative rules that help revision instead of pretending to prove correctness.

## 🧪 Practice Tasks

1. Draft prerequisites, setup, usage, and example output for a fictional CSV cleaner.
2. Add `## Troubleshooting` to `REQUIRED_HEADINGS`.
3. Write a missing-heading test case by hand.
4. Identify one setup instruction that would be unsafe in a public beginner README.

## ✅ Knowledge Check

1. Why should setup and usage be separate sections?
2. What does example output help the reader verify?
3. Why should beginner READMEs avoid hidden local paths?
4. What does the checker prove?
5. What does the checker not prove?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: preparation, action, reader sequence
END

QUESTION 2
BEGIN
  CONSIDER: success signal, expected file, expected text
END

QUESTION 3
BEGIN
  CONSIDER: portability, privacy, reproducibility
END

QUESTION 4
BEGIN
  CONSIDER: headings present, simple structure
END

QUESTION 5
BEGIN
  CONSIDER: command accuracy, dependency reality, human review
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: string methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [GitHub Docs: About READMEs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes)
- [GitHub Docs: Relative links and image paths in README files](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes#relative-links-and-image-paths-in-markdown-files)

## 🧭 Takeaways

- Setup prepares the environment; usage runs the project.
- Example output gives the reader a success target.
- README instructions should be local, reversible, and privacy-safe.
- A Python checker can catch missing structure before human proofreading.

