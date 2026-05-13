# 02 - Git Working Tree, Staging, and Commits

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain working tree, staging area, and commit in plain language.
- Use `git status` as a review habit before committing.
- Group related changes into small commits.
- Avoid committing private or generated files by accident.
- Describe how Git supports portfolio review.

## 🧠 Layman Explanation

Imagine cleaning a desk before taking a photo. The desk is your working tree: it has everything currently in front of you. The staging area is the neat pile you choose to include in the photo. The commit is the photo itself, saved with a caption.

Git does not automatically know which changes belong together. You decide what to stage, and your commit message explains why that snapshot matters.

> Mental model: working tree is what changed, staging is what you selected, commit is what you saved.

## 🌍 Why This Matters

Professional developers are judged partly by how reviewable their changes are. A single giant commit that mixes feature work, formatting, personal notes, generated files, and debugging experiments is difficult to review. Small coherent commits show judgment.

For a beginner portfolio, this is powerful. Even a tiny project can show professional habits if each commit has a clear purpose.

## 📚 Concept Walkthrough

| Git Area | Everyday Meaning | Portfolio Habit |
|---|---|---|
| Working tree | Current files on disk | Review what changed before deciding |
| Untracked file | New file Git is not tracking yet | Ask whether it belongs in public history |
| Modified file | Tracked file changed since last commit | Review the diff before staging |
| Staging area | Selected changes for next snapshot | Stage one coherent change |
| Commit | Saved snapshot with message | Record the purpose of the change |

## 💻 Git Review Flow

Use this flow in a practice repository:

```powershell
git status
git diff
git add README.md
git status
git commit -m "Add learning log project overview"
git log --oneline --max-count=5
```

Read each command as a review step, not as a ritual. `git status` asks what Git sees. `git diff` asks what changed. `git add` selects the next snapshot. `git commit` saves it.

## 💻 Code Example

This Python example classifies filenames before a learner stages them. It is not a replacement for Git. It is a safety checklist that teaches what to notice.

```python
PRIVATE_PATTERNS = (".env", "password", "secret", "private")
GENERATED_PATTERNS = ("__pycache__", ".pytest_cache", "dist/", "build/")


def classify_path(path: str) -> str:
    normalized = path.replace("\\", "/").lower()
    if any(pattern in normalized for pattern in PRIVATE_PATTERNS):
        return "private-review-required"
    if any(pattern in normalized for pattern in GENERATED_PATTERNS):
        return "generated-ignore"
    if normalized.endswith(".md") or normalized.endswith(".py"):
        return "likely-public-evidence"
    return "review-before-staging"


changed_paths = [
    "README.md",
    "learning_log.py",
    ".env",
    "__pycache__/learning_log.cpython-314.pyc",
]

for path in changed_paths:
    print(f"{path}: {classify_path(path)}")
```

This mirrors a real review habit: before staging, ask whether each path belongs in the next public snapshot.

## ⚠️ Common Mistakes

- Running `git add .` without reading `git status`.
- Combining unrelated changes in one commit.
- Committing `.env`, API keys, real customer data, or personal documents.
- Treating generated folders as portfolio work.
- Writing commit messages that only say "update" or "fix stuff."

## 💡 Reminder

Stage what you mean to save, not everything that happens to exist.

## 🧼 Clean-Code Lens

- Keep each commit focused on one learning step or project change.
- Review path names for privacy and generated-output risk.
- Prefer clear project folders so status output is easy to read.
- Commit source files and documentation; ignore caches and local machine files.
- Use scripts only as helpers; human review still decides what belongs in history.

## 🧪 Practice Tasks

1. In a practice repository, create a README and run `git status` before staging it.
2. Change two files, then decide whether they belong in one commit or two.
3. List three file patterns that should not be committed in your learning projects.
4. Write a short explanation of the difference between `git status` and `git diff`.

## ✅ Knowledge Check

1. What is the working tree?
2. What does staging do?
3. Why is `git add .` risky for beginners?
4. Why should generated files usually stay out of Git?
5. What makes a commit reviewable?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: current files, changed files, disk state
END

QUESTION 2
BEGIN
  CONSIDER: select changes, next snapshot, commit preparation
END

QUESTION 3
BEGIN
  CONSIDER: private files, generated files, accidental scope
END

QUESTION 4
BEGIN
  CONSIDER: reproducible, cache, build output, source of truth
END

QUESTION 5
BEGIN
  CONSIDER: focused change, readable diff, clear message
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: string methods](https://docs.python.org/3.14/library/stdtypes.html#string-methods)
- [Git documentation: git-status](https://git-scm.com/docs/git-status)
- [Git Book: Recording Changes to the Repository](https://git-scm.com/book/en/v2/Git-Basics-Recording-Changes-to-the-Repository)
- [Git documentation: git-diff](https://git-scm.com/docs/git-diff)

## 🧭 Takeaways

- Git has separate review moments: changed, staged, committed.
- Small commits make a beginner portfolio easier to understand.
- Status and diff are safety checks.
- Public history should not contain secrets, personal data, or generated noise.
