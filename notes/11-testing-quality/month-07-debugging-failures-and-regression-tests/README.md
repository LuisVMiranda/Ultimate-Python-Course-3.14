# Month 07: Debugging Failures And Regression Tests

## 🎯 Month Goal

By the end of this month, you will be able to turn a confusing failure into a small, repeatable regression test that protects the fix.

Month 06 taught you to use coverage as a signal. Month 07 teaches the next professional habit: when a bug appears, slow down, reproduce it, understand it, fix the cause, and keep the bug from returning.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Reproduction and failure reading | Capture a bug as a repeatable test case. |
| 2 | Tracebacks and isolation | Follow error output to the smallest useful cause. |
| 3 | Regression tests | Write a failing test before the fix, then keep it after the fix. |
| 4 | Capstone | Build a regression suite for a small support workflow. |

## Lessons

1. `01-reproducing-failures-before-fixing.md`
2. `02-reading-tracebacks-and-test-output.md`
3. `03-isolating-minimal-failing-cases.md`
4. `04-writing-regression-tests-before-fixes.md`
5. `05-debug-logging-and-breakpoints-safely.md`
6. `06-regression-suite-capstone.md`

## Capstone

Build a small support-ticket status summarizer and a regression suite around bugs that previously escaped: whitespace-only statuses, priority normalization, private notes in public reports, and unstable output ordering. The capstone stays local, deterministic, and fictional.

## Quality Gates

- Learner can reproduce a failure before changing production code.
- Learner can read a traceback without guessing wildly.
- Learner can shrink a failure to the smallest useful example.
- Learner can write a regression test that describes the bug.
- Learner can use logging and breakpoints without leaking secrets or private data.
- Learner can explain why a passing regression suite is part of the fix.
