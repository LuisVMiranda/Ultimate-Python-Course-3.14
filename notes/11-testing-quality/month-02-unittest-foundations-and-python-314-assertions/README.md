# Month 02: Unittest Foundations And Python 3.14 Assertions

## 🎯 Month Goal

By the end of this month, you will be able to turn beginner assertion checks into a small professional `unittest` suite. You will write `TestCase` classes, choose clear assertion methods, run tests from the command line, organize test files for discovery, test expected exceptions, and build a unit test suite for a realistic support workflow.

Month 01 taught the habit: write the expected behavior down and run it. Month 02 teaches the standard-library framework that reports those expectations clearly enough for a team.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | `unittest` mental model | Convert plain checks into `TestCase` methods. |
| 2 | Assertion methods | Pick precise assertions, including Python 3.14 string and attribute checks. |
| 3 | Organization and discovery | Separate production code from tests and run suites from the command line. |
| 4 | Capstone suite | Build a tested service-ticket module with deterministic unit tests. |

## Lessons

1. `01-from-plain-asserts-to-unittest-testcase.md`
2. `02-choosing-clear-assertion-methods.md`
3. `03-organizing-tests-and-running-discovery.md`
4. `04-testing-exceptions-and-failure-messages.md`
5. `05-small-fixtures-and-independent-tests.md`
6. `06-unit-test-suite-capstone.md`

## Capstone

Build a small unit-tested support-ticket module. The capstone validates ticket identifiers, normalizes priorities, summarizes service-level status, exposes a safe demo mode, and runs a deterministic `unittest` suite with `--test`.

## Quality Gates

- Learner can explain why `unittest.TestCase` is more useful than scattered plain `assert` statements for a growing project.
- Learner can use `assertEqual`, `assertTrue`, `assertFalse`, `assertRaises`, and Python 3.14-specific assertion helpers appropriately.
- Learner can organize tests in importable `test_*.py` files.
- Learner can run a file directly and use `python -m unittest discover`.
- Learner can keep tests independent, deterministic, and privacy-safe.
- Learner can keep answer keys as reasoning pointers rather than copied full solutions.
