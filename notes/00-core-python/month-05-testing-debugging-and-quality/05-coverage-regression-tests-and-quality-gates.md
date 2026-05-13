# 05 - Coverage, Regression Tests, and Quality Gates

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what coverage measures and what it does not prove.
- Run tests under coverage for a small project.
- Add regression tests for fixed bugs.
- Define practical quality gates before sharing code.
- Avoid chasing coverage numbers at the expense of meaningful behavior.

## 🧠 Layman Explanation

Coverage is like highlighting which pages of a manual you actually read. It can show blank areas, but it cannot prove you understood the pages.

In code, coverage tells you which lines ran while tests executed. That is useful, but it is not the same as correctness.

> Mental model: coverage reveals unvisited code; tests still need to ask the right questions.

## 🌍 Why This Matters

Professional teams use quality signals before merging or releasing code. Tests, coverage, formatting, linting, review, and documentation all reduce risk.

For beginners, a quality gate can be simple:

- All tests pass.
- Important rules have tests.
- Error paths are covered.
- Code examples are readable.
- Logs do not expose secrets.
- The project README explains how to run and test the program.

The goal is not bureaucracy. The goal is repeatable confidence.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Line coverage | Which lines ran during tests | Find untested branches or files |
| Branch coverage | Which decision paths ran | Check both `if` and `else` routes |
| Regression test | Test for a bug that was fixed | Prevent a known failure from returning |
| Quality gate | Required check before shipping | Tests pass and coverage reviewed |
| False confidence | Good-looking metric hides weak tests | 95% coverage but no invalid-input tests |

## 💻 Code Example

This function has one obvious happy path and several quality risks.

```python
def summarize_levels(levels: list[str]) -> dict[str, int]:
    summary: dict[str, int] = {}
    for raw_level in levels:
        level = raw_level.strip().upper()
        if level not in {"INFO", "WARNING", "ERROR"}:
            raise ValueError(f"Unknown level: {raw_level}")
        summary[level] = summary.get(level, 0) + 1
    return summary
```

Focused tests should check normal input, normalization, repeated levels, and rejected levels.

```python
import unittest


class SummarizeLevelsTests(unittest.TestCase):
    def test_counts_repeated_levels(self) -> None:
        result = summarize_levels(["info", "ERROR", " error "])

        self.assertEqual(result, {"INFO": 1, "ERROR": 2})

    def test_unknown_level_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            summarize_levels(["INFO", "TRACE"])
```

Coverage can tell whether the error branch ran. It cannot tell whether the tests chose the right business cases.

## 🧰 Running Coverage

Coverage.py is a third-party tool, so install it intentionally in a project environment.

```bash
python -m pip install coverage
coverage run -m unittest discover
coverage report -m
coverage html
```

Useful beginner interpretation:

| Report Signal | What To Do |
|---|---|
| A whole file is missing | Check test discovery or add tests |
| A validation branch is missing | Add rejected-input tests |
| A rare error path is missing | Decide whether it is worth a focused test |
| Coverage is high but tests are weak | Improve assertions and scenarios |
| Coverage drops after a change | Inspect what behavior is now untested |

## 🧯 Regression Tests

A regression test captures a bug after you understand it.

```python
class SummarizeLevelsRegressionTests(unittest.TestCase):
    def test_level_with_outer_spaces_is_counted_after_normalization(self) -> None:
        result = summarize_levels([" ERROR "])

        self.assertEqual(result, {"ERROR": 1})
```

The test name documents the bug: spaced levels used to be mishandled.

## 🚦 Quality Gates

A beginner project can use a lightweight gate before it is called finished.

| Gate | Passing Standard |
|---|---|
| Tests | `python -m unittest discover` passes |
| Coverage | Important modules are measured and reviewed |
| Regressions | Fixed bugs have named tests |
| Errors | Invalid input has focused tests |
| Logs | Warnings/errors are useful and safe |
| Documentation | README explains run and test commands |
| Manual check | One realistic sample input was tried |

Do not set a coverage percentage before you know the project. A thoughtful 80% with strong behavior tests can be better than a shallow 98%.

## 🔐 Security And Reliability Lens

Coverage should include risky paths, not only easy lines:

| Risky Path | Test Idea |
|---|---|
| Missing file | Clear error or empty default by policy |
| Malformed log line | Skip, count, or reject by policy |
| Unknown severity | Clear failure without partial corruption |
| Private data in logs | No raw message copied to app logs |
| Report formatting | Summary includes counts but not secrets |
| Output overwrite | Input and output path policy is enforced |

Security-sensitive branches deserve explicit tests because they are easy to break accidentally.

## ⚠️ Common Mistakes

- Treating 100% coverage as proof of correctness.
- Ignoring branches that handle invalid data.
- Adding tests that run lines but assert almost nothing.
- Setting strict gates before the team understands the project.
- Failing to update tests after a bug fix.
- Measuring generated, temporary, or irrelevant files.
- Letting coverage reports replace code review.

## 💡 Reminder

Coverage is a flashlight. It helps you see dark corners, but it does not decide what belongs there.

## 🧼 Clean-Code Lens

- Keep tests meaningful before chasing percentages.
- Name regression tests after the bug behavior.
- Review missing lines before changing thresholds.
- Test failure paths that protect users and data.
- Keep quality gates lightweight and repeatable.
- Document commands so another developer can run them.

## 🧪 Practice Tasks

1. Add one happy-path test and one invalid-input test for `summarize_levels()`.
2. Run the tests under coverage.
3. Identify one missing branch from the coverage report.
4. Write a regression test for a bug involving lowercase input.
5. Draft a five-item quality gate checklist for the Month 05 capstone.

## ✅ Knowledge Check

1. What does line coverage measure?
2. Why can high coverage still hide weak tests?
3. What is a regression test?
4. Why should invalid-input paths appear in coverage review?
5. Why should quality gates stay lightweight for beginner projects?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: counts, normalization, ValueError
END

TASK 2
BEGIN
  CONSIDER: coverage run, unittest discover, coverage report
END

TASK 3
BEGIN
  CONSIDER: missing line, branch, validation path
END

TASK 4
BEGIN
  CONSIDER: lowercase input, expected normalized key
END

TASK 5
BEGIN
  CONSIDER: tests pass, coverage reviewed, safe logs, README, sample run
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: executed lines, shallow assertions, fixed bug, risky branches, repeatable confidence
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Coverage.py documentation](https://coverage.readthedocs.io/en/latest/)
- [Coverage.py branch coverage documentation](https://coverage.readthedocs.io/en/latest/branch.html)
- [Python 3.14 Tutorial: Errors and Exceptions](https://docs.python.org/3.14/tutorial/errors.html)

## 🧭 Takeaways

- Coverage shows executed code, not guaranteed correctness.
- Regression tests protect fixed bugs.
- Quality gates should be small, visible, and repeatable.
- Invalid-input and security-sensitive paths deserve attention.
- Metrics support judgment; they do not replace it.

