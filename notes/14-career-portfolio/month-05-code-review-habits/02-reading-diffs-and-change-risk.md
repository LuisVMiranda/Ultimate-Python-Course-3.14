# 02 - Reading Diffs and Change Risk

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a diff shows.
- Identify changed lines, added lines, and removed lines.
- Connect changed files to review risk.
- Use `difflib` to produce a small unified diff.
- Explain why diff review needs human judgment.

## 🧠 Layman Explanation

A diff is a before-and-after receipt. It does not show every thought behind the work, but it shows what text changed.

Reading a diff is like checking a repair bill. A small change to a label may be low risk. A small change to validation, file paths, money calculations, authentication, or deletion behavior may be high risk.

> Mental model: a diff shows what moved; review asks what could break because it moved.

## 🌍 Why This Matters

Most professional code review starts with changed files. Reviewers scan the diff, then decide where to spend attention. Portfolio learners should practice this before opening public pull requests or asking mentors for feedback.

| Change Type | Example | Review Risk |
|---|---|---|
| Text-only docs | README typo fix | Usually low |
| Validation rule | Empty input now allowed | Medium to high |
| File writing | New output path | High if path is untrusted |
| Test update | Expected result changed | Needs careful explanation |
| Generated file | Large output artifact | Check whether it belongs |

## 📚 Concept Walkthrough

| Diff Symbol | Meaning | Reviewer Question |
|---|---|---|
| `-` | Removed line | Was behavior or evidence lost? |
| `+` | Added line | Is this correct and safe? |
| `@@` | Location marker | What function or section changed? |
| Context line | Unchanged nearby line | What is the surrounding logic? |

Diffs are not enough by themselves. A diff can show that a validation line changed, but the reviewer still needs to understand the rule and test it.

## 💻 Code Example

This script compares two small fictional README snippets.

```python
from difflib import unified_diff


before = [
    "# Learning Log\n",
    "Stores practice entries locally.\n",
    "Uses sample data.\n",
]

after = [
    "# Learning Log\n",
    "Stores practice entries locally.\n",
    "Uses fictional sample data only.\n",
    "Not production ready.\n",
]

diff_lines = unified_diff(
    before,
    after,
    fromfile="README-before.md",
    tofile="README-after.md",
)

print("".join(diff_lines))
```

The diff shows that the privacy wording became clearer and a limitation note was added.

## ⚠️ Common Mistakes

- Reviewing only the number of changed lines.
- Assuming a small diff is always low risk.
- Ignoring removed tests or removed warnings.
- Missing generated files that should not be committed.
- Treating a diff as proof that behavior works.

## 💡 Reminder

Risk comes from what the changed line controls, not only from how many lines changed.

## 🧼 Clean-Code Lens

- Keep changes small enough to review.
- Explain why risky lines changed.
- Add tests near behavior changes.
- Keep generated output out of public changes unless it is intentional.
- Write limitation notes when a change looks broader than it is.

## 🧪 Practice Tasks

1. Add another line to `after` and inspect the diff.
2. Remove the privacy line and explain why that is risky.
3. Write a three-item checklist for reviewing README changes.
4. Describe why changing a validation rule is riskier than changing a heading.
5. Create a diff for two small lists of task titles.

## ✅ Knowledge Check

1. What does a diff show?
2. Why can a one-line change be high risk?
3. What does a removed test suggest to a reviewer?
4. Why are generated files worth checking?
5. What does a diff not prove?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: before, after, added lines, removed lines, context
END

QUESTION 2
BEGIN
  CONSIDER: validation, file writes, privacy, security, money-like values
END

QUESTION 3
BEGIN
  CONSIDER: lost evidence, changed behavior, missing regression coverage
END

QUESTION 4
BEGIN
  CONSIDER: noise, private data, build artifacts, intentional inclusion
END

QUESTION 5
BEGIN
  CONSIDER: runtime behavior, correctness, tests, human judgment
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: difflib](https://docs.python.org/3.14/library/difflib.html)
- [Official Python 3.14 documentation: text processing services](https://docs.python.org/3.14/library/text.html)
- [GitHub Docs: Reviewing proposed changes in a pull request](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/reviewing-proposed-changes-in-a-pull-request)

## 🧭 Takeaways

- Diffs show text changes, not full truth.
- Risk depends on what the changed code controls.
- Good reviewers use diffs to focus attention, then verify behavior.

