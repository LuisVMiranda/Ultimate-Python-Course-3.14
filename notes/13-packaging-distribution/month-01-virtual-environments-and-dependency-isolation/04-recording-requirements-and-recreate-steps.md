# Recording Requirements And Recreate Steps

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a requirements file is for.
- Distinguish direct dependency intent from a full environment dump.
- Write recreate steps that another learner can follow.
- Avoid storing secrets, private paths, or local machine details in shared setup files.
- Review a small requirements list for beginner-safe formatting.

## 🧠 Layman Explanation

A virtual environment is disposable, so you need a shopping list. A requirements file is that list. It tells someone which packages the project needs so they do not have to guess from your already-built environment.

> Key mental model: commit the recipe for the environment, not the cooked environment.

## 🌍 Why This Matters

Professional projects need repeatable setup. A reviewer, teammate, CI job, or future version of you should be able to recreate the environment from source-controlled instructions. Without that, a project becomes tied to one machine.

| Artifact | Purpose | Commit It? |
|---|---|---|
| `.venv/` | Local installed environment | Usually no |
| `requirements.txt` | Dependency recreate list | Yes, when used |
| `SETUP.md` | Human setup instructions | Yes |
| Secret token | Private credential | No |
| Local absolute path | Machine-specific detail | Usually no |

## 📚 Concept Walkthrough

A beginner-friendly requirements file might start with direct dependencies only:

```text
requests>=2.32,<3
rich>=13,<14
```

Later, advanced projects may use lock files, constraints, dependency groups, or tool-specific files. The professional habit starts now: make dependency intent explicit and keep private data out of shared files.

Recreate steps should answer:

1. Which Python version?
2. How do I create `.venv`?
3. How do I install dependencies?
4. How do I verify the setup?
5. What should not be committed?

## 💻 Code Example

This parser reviews a small requirements text without installing anything.

```python
from __future__ import annotations


DISALLOWED_FRAGMENTS = ("http://", "https://", "file:", "${", "%", "\\Users\\", "/home/")


def clean_requirement_lines(text: str) -> list[str]:
    cleaned: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if any(fragment in line for fragment in DISALLOWED_FRAGMENTS):
            raise ValueError(f"requirement contains a private or risky fragment: {line}")
        if line.startswith(("-r ", "--requirement", "-c ", "--constraint")):
            raise ValueError("nested requirement files are beyond this beginner checklist")
        cleaned.append(line)
    return cleaned


def main() -> None:
    sample = """
    # Direct project dependencies
    requests>=2.32,<3
    rich>=13,<14
    """
    for requirement in clean_requirement_lines(sample):
        print(requirement)


if __name__ == "__main__":
    main()
```

The parser is intentionally conservative for beginner practice. It teaches learners to inspect dependency text before sharing it.

## ⚠️ Common Mistakes

- Committing `.venv` instead of a requirements file.
- Freezing every transitive package without knowing which packages the project directly uses.
- Adding private package-index URLs with credentials.
- Writing setup steps that only work on one person's machine.
- Forgeting to include a verification command.

## 💡 Reminder

Good recreate steps are part of the project. They are not optional notes after the "real" code.

## 🧼 Clean-Code Lens

- Keep requirements readable.
- Separate direct dependency intent from advanced lock-file workflows.
- Prefer version ranges when appropriate for beginner projects.
- Add comments only when they clarify why a dependency exists.
- Keep setup files free of secrets, private URLs, and local absolute paths.

## 🧪 Practice Tasks

1. Draft a `requirements.txt` with two fictional direct dependencies.
2. Write a `SETUP.md` with create, activate, install, and verify steps.
3. Add a warning that `.venv/` should not be committed.
4. Review your requirements text for private URLs or local paths.
5. Explain what command would install from the requirements file.

## ✅ Knowledge Check

1. Why commit requirements instead of `.venv`?
2. What is the purpose of recreate steps?
3. Why can `pip freeze` output be noisy for beginners?
4. What kinds of information should not appear in shared requirements?
5. What verification step proves the environment can run Python?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  KEYWORDS: environment recipe, repeatable setup, transitive noise, no secrets or local paths, version/import check
  WATCH: requirements should support recreation, not hide machine-specific state
END

PRACTICE
BEGIN
  CONSIDER: two dependencies, setup sequence, .gitignore warning, text review, python -m pip install -r
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: `venv`](https://docs.python.org/3.14/library/venv.html)
- [Python Packaging User Guide: Installing Packages](https://packaging.python.org/en/latest/tutorials/installing-packages/)
- [pip documentation: Requirements File Format](https://pip.pypa.io/en/stable/reference/requirements-file-format/)
- [Python Packaging User Guide: pylock.toml specification](https://packaging.python.org/en/latest/specifications/pylock-toml/)

## 🧭 Takeaways

- Commit recreate instructions, not the environment folder.
- Requirements files explain dependency intent.
- Setup notes should include verification.
- Shared dependency files must not leak secrets or local machine paths.
- Later packaging tools build on the same recreation habit.
