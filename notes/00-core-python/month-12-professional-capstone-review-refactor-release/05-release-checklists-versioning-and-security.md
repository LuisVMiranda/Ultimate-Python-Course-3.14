# 05 - Release Checklists, Versioning, and Security

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Prepare a small Python package for a local release review.
- Explain version numbers and release notes in practical terms.
- Build a security checklist for files, examples, dependencies, and artifacts.
- Avoid publishing private data or unfinished claims.

## 🧠 Layman Explanation

A release is like handing someone a finished package. Before you hand it over, you check that the box contains the right item, the label is correct, nothing private is inside, and the instructions make sense. A Python package needs the same kind of check.

For this course, release readiness does not mean uploading to a public package index. It means the project is structured, documented, tested, and safe enough for a reviewer to install locally and understand.

> Mental model: a release is a repeatable handoff, not a lucky copy of your current folder.

## 🌍 Why This Matters

Professional teams care about release discipline because mistakes can spread quickly. Even a small learning package can teach good habits:

- Version numbers communicate change.
- Release notes explain why the version exists.
- Build artifacts should not contain secrets or local junk.
- Sample data should be fake.
- Dependencies should be intentional.
- Tests should pass before the handoff.

These habits prepare learners for packaging, DevOps, QA, and backend workflows.

## 📚 Release Checklist

| Area | Check | Why It Matters |
|---|---|---|
| Tests | `python -m unittest discover` passes | Behavior is protected |
| Package metadata | `pyproject.toml` has name, version, description, Python requirement | Install tools know what the project is |
| README | Install, usage, input, tests, and limits are documented | Reviewer can run the project |
| Examples | Sample data is fake and small | Avoid privacy leaks |
| Reports | Generated examples do not contain real private records | Protect user data |
| Artifacts | Build output is ignored or reviewed | Avoid shipping junk |
| Version | Version matches release notes | Avoid confusing reviewers |

## 💻 `pyproject.toml` Example

This example is a starting point, not a full publishing contract.

```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "taskaudit"
version = "0.1.0"
description = "Audit task CSV files and write Markdown risk reports."
readme = "README.md"
requires-python = ">=3.14"
license = "MIT"
authors = [
  { name = "Your Name" }
]

[project.scripts]
taskaudit = "taskaudit.cli:main"
```

The important decisions are visible: package name, version, Python baseline, description, and command entry point.

## 📦 Versioning for Beginners

| Version | Meaning in This Course |
|---|---|
| `0.1.0` | First usable learning release |
| `0.2.0` | Adds a feature while still early |
| `0.2.1` | Fixes a bug without changing the main feature set |
| `1.0.0` | Stable public promise, not usually needed for this capstone |

Do not inflate the version number. A clear `0.1.0` capstone is more honest than pretending a learning project is production-proven.

## 🔐 Security Review

Before release, scan the project like a cautious reviewer.

| Question | Safer Answer |
|---|---|
| Are secrets in the repository? | No tokens, passwords, API keys, or private exports |
| Are sample files fake? | Yes, examples use invented data |
| Do errors leak full task descriptions? | No, errors use row number and field names |
| Are dependencies needed? | Keep first release standard-library-only unless justified |
| Can output overwrite input? | Path validation rejects same resolved path |
| Are shell commands used on user paths? | No shell processing of supplied file paths |

## 💻 Release Notes Example

```text
# taskaudit 0.1.0

First learning release.

Included:
- CSV task parsing with required-field validation.
- Risk detection for overdue, blocked, and high-priority tasks.
- Markdown report output.
- Command-line interface.
- Unit tests for risk rules and invalid rows.

Known limits:
- Local CSV files only.
- No live task-manager integration.
- No authentication or multi-user storage.
```

Release notes should be short, accurate, and tied to actual behavior.

## ⚠️ Common Mistakes

- Publishing or sharing artifacts before tests pass.
- Including real work exports as examples.
- Forgetting to update the version after meaningful changes.
- Claiming "secure" or "production-ready" without evidence.
- Adding dependencies because they are popular, not because they are needed.
- Leaving build folders, caches, or local reports mixed with source files.

## 💡 Reminder

Release quality is about trust. A reviewer should know what changed, how to run it, and what risks were considered.

## 🧼 Clean-Code Lens

- Keep metadata accurate and boring.
- Use fake data for examples and demos.
- Keep dependencies minimal.
- Write release notes in user-facing language.
- Run tests before calling a release ready.
- Review generated files before sharing them.

## 🧪 Practice Tasks

1. Draft a `pyproject.toml` for `taskaudit`.
2. Write release notes for version `0.1.0`.
3. Create a release checklist with at least eight checks.
4. Review sample data for privacy risks.
5. Explain why this capstone should not claim to be production-ready.

## ✅ Knowledge Check

1. What is the purpose of a release checklist?
2. Why is `0.1.0` a reasonable first capstone version?
3. What package metadata should a reviewer see quickly?
4. Why should sample data be fake before sharing a project?
5. Why can unnecessary dependencies increase risk?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: build-system, project name, version, description, requires-python, scripts
END

TASK 2
BEGIN
  CONSIDER: included behavior, known limits, first release
END

TASK 3
BEGIN
  CONSIDER: tests, README, metadata, examples, privacy, artifacts, version, commands
END

TASK 4
BEGIN
  CONSIDER: names, customers, private descriptions, tokens, local paths
END

TASK 5
BEGIN
  CONSIDER: learning scope, no live integration, limited security review, no operations evidence
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: repeatable handoff, honest early version, metadata, privacy, supply chain
END
```

## 🔗 Resources

- [Python Packaging User Guide: Writing your `pyproject.toml`](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Python Packaging User Guide: `pyproject.toml` specification](https://packaging.python.org/en/latest/specifications/pyproject-toml/)
- [Python 3.14 `venv` documentation](https://docs.python.org/3.14/library/venv.html)

## 🧭 Takeaways

- A release is a repeatable handoff.
- Version numbers should communicate honestly.
- Release notes should match real behavior.
- Security review includes examples, logs, artifacts, and dependencies.
- A strong capstone can be professional without pretending to be production software.

