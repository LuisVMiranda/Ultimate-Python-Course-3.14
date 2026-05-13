# Month 01: Assertions And Beginner Test Thinking

## 🎯 Month Goal

By the end of this month, you will be able to explain what a test is, write small assertion-based checks, choose useful examples and edge cases, and build a tiny set of tested utility functions without needing a large framework first.

This month starts with the habit behind all testing: write down what the code should do, run that expectation, and use the result to improve the code. Later months will formalize this with `unittest`, fixtures, mocks, coverage, CI, and strategy.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Test thinking and assertions | Explain expected behavior and check it with `assert`. |
| 2 | Testable utility functions | Separate calculation from printing, input, and storage. |
| 3 | Edge cases and failure messages | Test boundaries, invalid inputs, and readable failures. |
| 4 | Capstone review | Build and review a small tested utility module. |

## Lessons

1. `01-what-tests-are-and-why-assertions-help.md`
2. `02-writing-testable-utility-functions.md`
3. `03-choosing-examples-edge-cases-and-boundaries.md`
4. `04-reading-failures-and-improving-messages.md`
5. `05-reviewing-tests-for-quality-and-safety.md`
6. `06-tested-utility-functions-capstone.md`

## Capstone

Build a small tested utility module for fictional support-team data. The capstone validates ticket codes, formats labels, calculates simple turnaround summaries, runs a demo by default, and runs deterministic assertion checks with `--test`.

## Quality Gates

- Learner can explain the difference between manual checking and automated tests.
- Learner can use `assert` for learning-time checks without treating it as user input validation.
- Learner can write small pure functions that are easy to test.
- Learner can choose normal cases, boundaries, and invalid cases.
- Learner can read a failure and improve either the test or the production code.
- Learner can keep answer keys as reasoning pointers rather than copied full solutions.
