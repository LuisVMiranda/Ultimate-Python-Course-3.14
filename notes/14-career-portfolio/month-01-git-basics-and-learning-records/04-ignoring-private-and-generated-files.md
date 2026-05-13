# 04 - Ignoring Private and Generated Files

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why `.gitignore` exists.
- Identify private, local, and generated files that do not belong in public history.
- Design a beginner-safe ignore checklist.
- Use Python to scan a practice file list for risky paths.
- Explain why ignoring a file is not the same as removing it from existing history.

## 🧠 Layman Explanation

Your project folder can contain many things: source code, notes, caches, test outputs, downloaded files, screenshots, and local settings. Git should not save all of them.

`.gitignore` is like a "do not include this in snapshots" sign. It helps Git skip files that are private, temporary, generated, or machine-specific.

> Mental model: `.gitignore` prevents accidental tracking; it does not erase mistakes that were already committed.

## 🌍 Why This Matters

A portfolio repository is public evidence. Accidentally publishing secrets, private notes, real addresses, credentials, client names, or machine-specific files can harm trust and privacy. Even generated clutter can make a project look careless.

Security-aware developers treat public repositories as permanent records. They design boundaries before sharing work.

## 📚 Concept Walkthrough

| File Type | Example | Public Portfolio Decision |
|---|---|---|
| Source code | `learning_log.py` | Usually commit |
| Documentation | `README.md` | Usually commit |
| Test file | `tests/test_learning_log.py` | Usually commit |
| Secret config | `.env` | Ignore and keep private |
| Cache | `__pycache__/` | Ignore |
| Build output | `dist/`, `build/` | Usually ignore for beginner projects |
| Personal notes | `private-notes.md` | Keep outside public repository or ignore |
| Generated demo output | `generated/learning-log.md` | Decide intentionally and document why |

## 💻 Basic `.gitignore` Starter

For beginner Python learning projects, start with a small ignore file:

```text
__pycache__/
.pytest_cache/
.mypy_cache/
.venv/
venv/
.env
*.pyc
private-*.md
local-*.json
generated/
```

This list is not universal. Some projects intentionally commit generated documentation or sample outputs. The key is to decide deliberately.

## 💻 Code Example

This Python scanner reviews a list of paths before public sharing. It uses conservative warnings because beginner repositories should avoid surprises.

```python
RISKY_PATH_MARKERS = (
    ".env",
    "secret",
    "password",
    "token",
    "private",
    "customer",
    "__pycache__",
    ".pytest_cache",
    ".venv",
)


def review_public_path(path: str) -> str:
    normalized = path.replace("\\", "/").lower()
    if any(marker in normalized for marker in RISKY_PATH_MARKERS):
        return "block-public-history"
    if normalized.startswith("generated/"):
        return "review-generated-output"
    if normalized.endswith((".md", ".py", ".toml")):
        return "likely-ok-after-review"
    return "manual-review"


paths = [
    "README.md",
    "learning_log.py",
    ".env",
    "private-reflection.md",
    "generated/public-learning-log.md",
]

for path in paths:
    print(f"{path}: {review_public_path(path)}")
```

Use scripts like this to slow yourself down before sharing, not to skip manual review.

## ⚠️ Common Mistakes

- Adding `.gitignore` after a secret was already committed and assuming the secret is gone.
- Ignoring too much, then forgetting to commit important tests or docs.
- Committing real personal data as "sample" data.
- Publishing generated files without explaining how to reproduce them.
- Copying a huge ignore template without understanding it.

## 💡 Reminder

Private data should not enter public history. Ignoring future changes is easier than cleaning old commits.

## 🧼 Clean-Code Lens

- Keep sample data fictional and clearly labeled.
- Use small allowlists for public evidence when possible.
- Keep local settings outside the repository.
- Document generated outputs if they are intentionally committed.
- Review `.gitignore` whenever a project adds tools, tests, builds, or generated reports.

## 🧪 Practice Tasks

1. Create a starter `.gitignore` for a Python learning project.
2. Sort ten example filenames into commit, ignore, or manual-review groups.
3. Explain why `.env` should not be committed.
4. Write a short README note explaining whether `generated/` is public evidence or local output.

## ✅ Knowledge Check

1. What problem does `.gitignore` solve?
2. Why is `.gitignore` not enough after a secret was already committed?
3. Name three files or folders a beginner Python project should usually ignore.
4. Why might `generated/` need a project-specific decision?
5. What is the difference between fictional sample data and real private data?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: untracked files, accidental commits, local noise
END

QUESTION 2
BEGIN
  CONSIDER: existing history, exposure, rotation, cleanup
END

QUESTION 3
BEGIN
  CONSIDER: .env, caches, virtual environments, build output
END

QUESTION 4
BEGIN
  CONSIDER: reproducibility, evidence, local artifacts
END

QUESTION 5
BEGIN
  CONSIDER: invented values, consent, privacy, safety
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Git documentation: gitignore](https://git-scm.com/docs/gitignore)
- [GitHub Docs: Ignoring files](https://docs.github.com/en/get-started/git-basics/ignoring-files)
- [GitHub Docs: Removing sensitive data from a repository](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)

## 🧭 Takeaways

- `.gitignore` protects future snapshots from local noise and private files.
- It does not remove material already committed.
- Public portfolio repositories should use fictional data and deliberate generated-output rules.
- Privacy review is part of career readiness, not an advanced extra.
