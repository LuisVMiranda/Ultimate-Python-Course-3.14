# 05 - Documentation, Versioning, and Release Checks

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Write a useful README for a small command-line package.
- Explain basic semantic versioning in practical terms.
- Describe what should happen before a package is shared.
- Create a lightweight release checklist.
- Avoid documentation and release mistakes that reduce trust.

## 🧠 Layman Explanation

Packaging makes a project installable. Documentation makes it usable. Versioning tells users how much the project changed.

A package without documentation is like a tool with no label, no safety warning, and no instructions. People might guess correctly, but a professional developer does not force them to guess.

> Mental model: documentation is part of the product, not a decoration after the code is done.

## 🌍 Why This Matters

In job-market projects, reviewers often read the README before the code. They want to know:

- What does the project do?
- Why does it exist?
- How do I install it?
- How do I run it?
- How do I test it?
- What inputs are safe?
- What limitations should I expect?

Documentation also helps future you. If you cannot explain how to install and test the project, it is not ready to share.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| README | First instruction page | Install, run, test, examples |
| Changelog | History of notable changes | What changed between versions |
| Version | Public change label | `0.1.0`, `0.2.0`, `1.0.0` |
| Release checklist | Repeatable safety review | Tests, metadata, docs, build |
| Exit code docs | Meaning of command results | Helps automation use the tool |
| Limitations | Honest boundaries | File size, supported input format |

Versioning is communication. A changed version tells users that something changed and gives maintainers a way to discuss behavior precisely.

## 💻 README Example

A beginner package README should be direct:

````markdown
# taskcheck

`taskcheck` summarizes Markdown task list markers.

## Requirements

- Python 3.14 or newer.

## Install for local development

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
```

## Run

```powershell
taskcheck tasks.md
```

## Exit codes

| Code | Meaning |
|---:|---|
| 0 | File was read and no malformed task markers were found. |
| 1 | File was read, but malformed task markers were found. |
| 2 | Input was invalid or the file could not be read. |
````

The README does not need to be long. It needs to answer the first questions a user will have.

## 🔢 Practical Versioning

Many Python projects use semantic versioning style:

| Version Part | Plain Meaning | Example Change |
|---|---|---|
| Major | Breaking change | Remove an old command option |
| Minor | New compatible feature | Add `--json` output |
| Patch | Compatible fix | Fix malformed-line counting |

Before `1.0.0`, teams often treat the project as still evolving. Still, version numbers should change when behavior changes.

```text
0.1.0 - First usable local CLI.
0.2.0 - Add --fail-on-malformed.
0.2.1 - Fix Windows path handling in error messages.
```

## 🧪 Realistic Example: Release Checklist Script

A tiny release check can verify files exist before a learner builds the package:

```python
from pathlib import Path


REQUIRED_RELEASE_FILES = [
    "README.md",
    "pyproject.toml",
    "src/taskcheck/__init__.py",
    "src/taskcheck/cli.py",
    "src/taskcheck/parser.py",
]


def find_missing_release_files(project_root: Path) -> list[str]:
    missing = []
    for relative_path in REQUIRED_RELEASE_FILES:
        if not (project_root / relative_path).exists():
            missing.append(relative_path)
    return missing
```

This is not a replacement for tests or packaging tools. It is a beginner-friendly guardrail.

## 🧪 Release Checks to Run

Before sharing a package, run a repeatable checklist:

| Check | Why It Matters |
|---|---|
| Run tests | Confirms expected behavior still works |
| Inspect README commands | Prevents broken first-user experience |
| Check `pyproject.toml` metadata | Avoids wrong names, versions, and command targets |
| Install in a clean virtual environment | Catches missing files and hidden local assumptions |
| Run the installed command | Confirms the entry point works |
| Review included files | Prevents private data or caches from being shipped |
| Build locally if publishing | Confirms source and wheel artifacts can be created |

For early portfolio projects, local installation and clear documentation matter more than rushing to publish publicly.

## 🔐 Safety and Trust Lens

Release work can leak information:

- Do not include tokens in README examples.
- Do not paste private file paths into public troubleshooting text.
- Do not publish customer data as sample input.
- Do not include `.venv/`, `.env`, `__pycache__/`, build folders, or private reports.
- Do not upload to public package indexes until the name, metadata, license, and ownership are intentional.

If publishing to a package index later, use scoped tokens and test on TestPyPI first.

## ⚠️ Common Mistakes

- Writing a README that says what the project is but not how to run it.
- Forgetting to document exit codes.
- Changing behavior without changing the version.
- Building from a dirty folder that contains generated junk.
- Testing only by running `python src/...` instead of the installed command.
- Publishing a package name that was copied from a tutorial.
- Treating release as a single command instead of a checklist.

## 💡 Reminder

The first user of your package should not need to reverse-engineer your project.

## 🧼 Clean-Code Lens

- Keep README commands copyable and current.
- Document inputs, outputs, errors, and limitations.
- Keep changelog entries short and behavior-focused.
- Make release checks repeatable.
- Use examples that do not expose real private data.
- Prefer a small honest `0.1.0` over a polished-looking but untested `1.0.0`.

## 🧪 Practice Tasks

1. Draft a README for `taskcheck` with requirements, install, run, test, and exit-code sections.
2. Write a three-line changelog for versions `0.1.0`, `0.2.0`, and `0.2.1`.
3. Write `find_missing_release_files` for the capstone project.
4. List five files or folders that should not be included in a package release.
5. Explain why local clean-environment installation is a stronger check than only running from the source folder.

## ✅ Knowledge Check

1. Why is documentation part of package quality?
2. What does a minor version change usually communicate?
3. Why should README commands be tested?
4. What kind of information should not appear in public examples?
5. Why should release checks be repeatable?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: purpose, Python version, install command, run command, tests, exit codes
END

TASK 2
BEGIN
  CONSIDER: first release, compatible feature, patch fix
END

TASK 3
BEGIN
  CONSIDER: Path, required list, exists check, missing output
END

TASK 4
BEGIN
  CONSIDER: .venv, .env, __pycache__, dist, private data, logs
END

TASK 5
BEGIN
  CONSIDER: hidden local imports, missing package files, installed command
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: usability, compatible feature, trust, secrets and private data, consistent process
END
```

## 🔗 Resources

- [Python Packaging User Guide: Making a PyPI-friendly README](https://packaging.python.org/en/latest/guides/making-a-pypi-friendly-readme/)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Python Packaging User Guide: Using TestPyPI](https://packaging.python.org/en/latest/guides/using-testpypi/)
- [Semantic Versioning](https://semver.org/)

## 🧭 Takeaways

- Documentation is part of the user experience.
- Version numbers communicate behavior changes.
- Release checks reduce avoidable mistakes.
- Public examples must not leak private data.
- A package is not ready until it installs, runs, tests, and explains itself clearly.
