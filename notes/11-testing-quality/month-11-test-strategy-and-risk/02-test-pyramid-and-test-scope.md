# Test Pyramid And Test Scope

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain the test pyramid without treating it as a rigid law.
- Match test types to the confidence they provide.
- Decide when to use unit, integration, contract, and end-to-end checks.
- Keep expensive tests focused on the workflows that need them.

## 🧠 Layman Explanation

Think of tests like checking a bicycle. You can inspect a single brake pad, spin a wheel, ride around the block, or take it down a hill. Each check teaches you something different. The small checks are fast and precise. The full ride is realistic but slower and harder to diagnose.

Test scope is the size of the behavior you are checking.

> Key mental model: small tests explain problems quickly; larger tests prove pieces work together.

## 🌍 Why This Matters

A test suite made only of tiny tests can miss broken workflows. A test suite made only of large tests can become slow, brittle, and hard to debug. Professional quality work balances both.

For a Python app, you might use unit tests for formatting a ticket title, integration tests for writing a ticket to a local database, contract tests for API payload shape, and end-to-end checks for the full "customer submits ticket" flow.

## 📚 Concept Walkthrough

| Test Scope | What It Checks | Strength | Risk If Overused |
|---|---|---|---|
| Unit | One function or class | Fast, precise feedback | Can miss wiring problems |
| Integration | Multiple local pieces together | Catches boundary bugs | Needs setup discipline |
| Contract | Agreed input/output shape | Protects service boundaries | Can drift from real behavior |
| End-to-end | Full user workflow | High realism | Slow and hard to diagnose |
| Exploratory | Human investigation | Finds unknown risks | Needs notes to become repeatable |

The shape of the test should match the question. Do not use a full workflow test when a small calculation test answers the question clearly.

## 💻 Code Example

This example classifies planned tests by scope and estimates the suite balance.

```python
from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class TestScope(StrEnum):
    UNIT = "unit"
    INTEGRATION = "integration"
    CONTRACT = "contract"
    END_TO_END = "end-to-end"


@dataclass(frozen=True)
class PlannedTest:
    name: str
    scope: TestScope
    protects_critical_flow: bool


def count_by_scope(planned_tests: list[PlannedTest]) -> dict[TestScope, int]:
    totals = {scope: 0 for scope in TestScope}
    for planned_test in planned_tests:
        totals[planned_test.scope] += 1
    return totals


def find_missing_critical_workflow(planned_tests: list[PlannedTest]) -> bool:
    return not any(
        test.scope == TestScope.END_TO_END and test.protects_critical_flow
        for test in planned_tests
    )


def summarize_strategy(planned_tests: list[PlannedTest]) -> list[str]:
    totals = count_by_scope(planned_tests)
    lines = [f"{scope.value}: {count}" for scope, count in totals.items()]

    if find_missing_critical_workflow(planned_tests):
        lines.append("warning: no end-to-end test protects a critical flow")
    if totals[TestScope.UNIT] == 0:
        lines.append("warning: no unit tests for fast diagnosis")
    return lines


def demo() -> None:
    planned_tests = [
        PlannedTest("normalize ticket title", TestScope.UNIT, False),
        PlannedTest("save ticket in repository", TestScope.INTEGRATION, True),
        PlannedTest("ticket API response shape", TestScope.CONTRACT, True),
        PlannedTest("customer submits urgent ticket", TestScope.END_TO_END, True),
    ]

    for line in summarize_strategy(planned_tests):
        print(line)


if __name__ == "__main__":
    demo()
```

## ⚠️ Common Mistakes

- Calling every test an integration test because it touches more than one function.
- Using end-to-end tests to check tiny formatting rules.
- Having many mocked unit tests but no check that real pieces connect.
- Keeping slow tests in the default loop when they are not needed for every edit.
- Treating the pyramid as a quota instead of a thinking tool.

## 💡 Reminder

Ask what kind of confidence you need before choosing the test shape.

## 🧼 Clean-Code Lens

- Name tests after behavior, not internal implementation.
- Keep unit tests close to pure logic when possible.
- Keep integration setup small, local, and repeatable.
- Use contract tests for boundaries shared with another team or component.
- Reserve end-to-end tests for workflows where wiring matters.

## 🧪 Practice Tasks

1. Add a planned test for `"admin closes duplicate ticket"` and choose its scope.
2. Make `summarize_strategy()` warn when there are more end-to-end tests than unit tests.
3. Add a `runtime_seconds` estimate and sort slow tests separately.
4. Write one example of a contract test name for a JSON API.
5. Explain which test scope should catch a broken database migration.

## ✅ Knowledge Check

1. What does a unit test usually check?
2. Why are end-to-end tests valuable but expensive?
3. What problem can contract tests reduce?
4. Why should a critical workflow usually have at least one larger-scope test?
5. What is the danger of relying only on mocked tests?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: small behavior, function, class, fast feedback
END

CHECK 2
BEGIN
  KEYWORDS: realism, setup, runtime, diagnosis cost
END

CHECK 3
BEGIN
  KEYWORDS: boundary, payload shape, shared expectation
END

CHECK 4
BEGIN
  KEYWORDS: wiring, user path, integration confidence
END

CHECK 5
BEGIN
  KEYWORDS: fake boundary, missed real connection
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: enum](https://docs.python.org/3.14/library/enum.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: unittest test discovery](https://docs.python.org/3.14/library/unittest.html#test-discovery)
- [Official pytest documentation: how to invoke pytest](https://docs.pytest.org/en/stable/how-to/usage.html)

## 🧭 Takeaways

- Different test scopes answer different confidence questions.
- Small tests are best for fast diagnosis.
- Larger tests are best for realistic workflow confidence.
- A strategy should explain why each expensive test exists.
