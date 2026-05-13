# Month 03: Pytest-Style Concepts And Fixtures

## 🎯 Month Goal

By the end of this month, you will be able to read and write pytest-style tests, use plain test functions, group examples with parametrization, create small fixtures, use safe built-in fixtures for temporary files and captured output, and organize a cleaner test suite around realistic behavior.

Month 01 taught the testing habit. Month 02 taught the standard-library `unittest` framework. Month 03 adds pytest-style thinking because many Python teams use pytest for its clear assertions, function-based tests, fixtures, and compact reporting.

## Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | pytest-style test functions | Convert small behavior checks into readable pytest tests. |
| 2 | parametrization | Test multiple examples without repetitive copy-paste. |
| 3 | fixtures | Build reliable arrange steps without shared-state surprises. |
| 4 | cleaner organization | Combine fixtures, built-ins, and focused test names into a maintainable suite. |

## Lessons

1. `01-from-unittest-to-pytest-style-tests.md`
2. `02-parametrization-and-readable-test-cases.md`
3. `03-small-fixtures-and-arrange-steps.md`
4. `04-built-in-fixtures-for-files-and-output.md`
5. `05-monkeypatch-and-safe-boundaries.md`
6. `06-cleaner-test-organization-capstone.md`

## Capstone

Build a cleaner pytest-style test suite for a fictional support checklist module. The capstone tests validation, formatting, temporary report output, environment-controlled behavior, and printed summaries without touching real user data or external services.

## Quality Gates

- Learner can explain how pytest-style tests differ from `unittest.TestCase` tests.
- Learner can write clear test function names and plain `assert` statements.
- Learner can use `pytest.mark.parametrize` without hiding scenario meaning.
- Learner can create fixtures that return fresh state for each test.
- Learner can use `tmp_path`, `capsys`, and `monkeypatch` safely.
- Learner can keep pytest tests deterministic, privacy-safe, and organized by behavior.
