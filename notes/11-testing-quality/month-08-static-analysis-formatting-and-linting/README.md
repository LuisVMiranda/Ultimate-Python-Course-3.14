# Month 08: Static Analysis, Formatting, And Linting

## 🎯 Month Goal

By the end of this month, you will be able to set up a local quality gate that checks Python code before it reaches review.

Month 07 taught you to turn failures into regression tests. Month 08 adds the next professional layer: let tools catch syntax errors, risky patterns, inconsistent formatting, and avoidable review noise early.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Static analysis mental models | Explain what tools can catch without running a full app. |
| 2 | Formatting and linting | Keep diffs readable and catch common code-quality risks. |
| 3 | Local quality gates | Combine checks into repeatable commands and reports. |
| 4 | Capstone | Build a small quality-gate script for a fictional support project. |

## Lessons

1. `01-static-analysis-as-early-feedback.md`
2. `02-compile-and-import-safety-checks.md`
3. `03-formatting-for-readable-diffs.md`
4. `04-linting-for-common-risk-patterns.md`
5. `05-local-quality-gates-and-pre-commit-thinking.md`
6. `06-quality-gate-setup-capstone.md`

## Capstone

Build a local quality gate that scans a small fictional support project, checks Python files for syntax validity, reports style drift, flags a few risky beginner patterns, and returns a clear pass/fail summary. The capstone stays local, deterministic, and safe to run in test mode.

## Quality Gates

- Learner can explain the difference between tests, formatting, linting, and static analysis.
- Learner can run a syntax check without importing untrusted project code.
- Learner can explain why consistent formatting improves code review.
- Learner can recognize risky patterns that tests might miss.
- Learner can combine checks into a repeatable local gate.
- Learner can keep quality reports privacy-aware and actionable.
