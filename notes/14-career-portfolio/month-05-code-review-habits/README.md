# Month 05: Code Review Habits

## 🎯 Month Goal

By the end of this month, learners can review their own portfolio code before asking for feedback: reading diffs, judging risk, writing useful comments, checking privacy boundaries, and producing a local self-review report.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Review mindset and diffs | Explain what changed and why it matters. |
| 2 | Risk and checklist thinking | Catch common quality, privacy, and maintainability issues. |
| 3 | Review communication | Write specific, respectful, evidence-based notes. |
| 4 | Self-review capstone | Generate and validate a local self-review checklist pack. |

## 📚 Lessons

1. `01-code-review-purpose-and-mindset.md`
2. `02-reading-diffs-and-change-risk.md`
3. `03-self-review-checklist-categories.md`
4. `04-writing-review-comments-and-fix-notes.md`
5. `05-self-review-checker-with-python.md`
6. `06-self-review-checklist-capstone.md`

## 🧪 Capstone

Build a **self-review checklist generator** that can:

- Store fictional changed files as structured Python data.
- Check for missing tests, missing docs notes, risky file paths, vague change summaries, and blocked private markers.
- Generate a local Markdown self-review checklist and JSON review report.
- Run deterministic `unittest` checks for clean, incomplete, unsafe, and high-risk review examples.
- Communicate that a self-review prepares human feedback; it does not approve the work.

## 🧼 Quality Gates

- The learner can explain the purpose of code review without treating it as personal criticism.
- The learner can read a small diff and identify risk areas.
- The learner can separate correctness, maintainability, tests, security, privacy, and documentation concerns.
- The learner can write specific comments that point to evidence and next action.
- The learner can use Python 3.14 standard-library tools to generate a local self-review report.

## 🔗 Core References

- [Official Python 3.14 documentation: difflib](https://docs.python.org/3.14/library/difflib.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: ast](https://docs.python.org/3.14/library/ast.html)
- [GitHub Docs: Reviewing proposed changes in a pull request](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/reviewing-changes-in-pull-requests/reviewing-proposed-changes-in-a-pull-request)

