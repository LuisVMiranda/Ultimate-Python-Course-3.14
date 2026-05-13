# Parametrization And Readable Test Cases

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain parametrization in everyday language.
- Use `pytest.mark.parametrize` for repeated behavior checks.
- Give scenarios readable IDs.
- Avoid shared mutable parameter mistakes.
- Decide when a repeated test should stay separate instead.

## 🧠 Layman Explanation

Parametrization means "run the same test shape with several examples." Instead of copying five nearly identical tests, you give pytest a small table of inputs and expected outputs.

It is like a checklist row: same rule, different case.

> Key mental model: parametrization turns repeated examples into a visible table of behavior.

## 🌍 Why This Matters

Real test suites often check boundaries: low, normal, high, blank, too long, too short, expired, active. If every case becomes a copied test, the suite becomes noisy. If every case is hidden in a loop, failures become harder to read. Parametrization gives a middle path.

| Situation | Better Choice |
|---|---|
| Same rule, many input/output examples | parametrized test |
| Different behavior and different reason | separate tests |
| Complex setup per scenario | fixture plus parametrization |
| Mutating shared input | fresh objects or separate setup |

## 📚 Concept Walkthrough

`pytest.mark.parametrize` attaches a scenario table to a test function. Pytest runs the function once per row.

| Part | Meaning | Professional Habit |
|---|---|---|
| Argument names | test function parameters | keep names clear |
| Rows | scenarios | use realistic boundaries |
| IDs | labels in output | make failures searchable |
| Expected values | promises | avoid vague checks |

Avoid putting one big mutable list or dictionary into multiple parameter rows if the test mutates it. Pytest passes values as-is, so mutation can leak between cases.

## 💻 Code Example: Parametrized Priority Rules

Save this as `test_parametrized_priorities.py`. Run it with `python test_parametrized_priorities.py` or with `pytest test_parametrized_priorities.py`.

```python
from __future__ import annotations

import pytest


def normalize_category(raw_category: str) -> str:
    cleaned = raw_category.strip().lower().replace("_", "-")
    if not cleaned:
        raise ValueError("category is required")
    if cleaned not in {"billing", "technical", "account-access"}:
        raise ValueError("unknown category")
    return cleaned


def route_queue(category: str, priority: str) -> str:
    cleaned_category = normalize_category(category)
    cleaned_priority = priority.strip().title()
    if cleaned_priority not in {"Low", "Normal", "High"}:
        raise ValueError("unknown priority")
    if cleaned_priority == "High":
        return f"{cleaned_category}:rapid"
    return f"{cleaned_category}:standard"


@pytest.mark.parametrize(
    "raw_category, expected",
    [
        (" billing ", "billing"),
        ("TECHNICAL", "technical"),
        ("account_access", "account-access"),
    ],
    ids=["trims billing", "lowercases technical", "converts account separator"],
)
def test_normalizes_supported_categories(raw_category: str, expected: str) -> None:
    assert normalize_category(raw_category) == expected


@pytest.mark.parametrize(
    "category, priority, expected_queue",
    [
        ("billing", "High", "billing:rapid"),
        ("technical", "normal", "technical:standard"),
        ("account-access", " low ", "account-access:standard"),
    ],
    ids=["high billing", "normal technical", "low account"],
)
def test_routes_queue_by_category_and_priority(
    category: str,
    priority: str,
    expected_queue: str,
) -> None:
    assert route_queue(category, priority) == expected_queue


@pytest.mark.parametrize(
    "bad_category",
    ["", "shipping", "billing/support"],
    ids=["blank", "unsupported", "unsafe separator"],
)
def test_rejects_unsupported_categories(bad_category: str) -> None:
    with pytest.raises(ValueError):
        normalize_category(bad_category)


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
```

The rows are small and readable. The IDs describe the case in test output, which helps a teammate understand a failure without opening the whole file first.

## ⚠️ Common Mistakes

- Parametrizing unrelated behaviors just to reduce line count.
- Using cryptic IDs like `"case1"` and `"case2"`.
- Hiding expected values inside complicated helper logic.
- Mutating a list or dictionary passed directly as a parameter.
- Using unsafe strings such as real customer identifiers in test rows.

## 💡 Reminder

Use parametrization when the reader can understand the scenario table faster than copied test functions.

## 🧼 Clean-Code Lens

- Keep each parameter row small.
- Use IDs that explain the reason for the case.
- Prefer immutable parameter values such as strings, numbers, and tuples.
- Keep invalid examples safe and fictional.
- Split a parametrized test when it starts checking multiple rules.

## 🧪 Practice Tasks

1. Add a valid `"technical"` high-priority routing row.
2. Add an invalid priority parametrized test.
3. Rewrite one ID so it explains the behavior more clearly.
4. Identify one case that would deserve a separate test if the rule became more complex.
5. Write a note explaining why unsafe separators are rejected.

## ✅ Knowledge Check

1. What does `pytest.mark.parametrize` do?
2. Why are readable IDs useful in test output?
3. When should you avoid parametrization?
4. What can go wrong with mutable parameter values?
5. Why is parametrization safer than hiding cases in a manual loop?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  ADD: valid row, invalid priority row
  REVIEW: readable id, separate behavior, unsafe separator reason
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: repeated scenarios, failure labels, unrelated behavior, shared mutation, visible case table
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: functions](https://docs.python.org/3.14/tutorial/controlflow.html#defining-functions)
- [Official Python 3.14 documentation: assert statement](https://docs.python.org/3.14/reference/simple_stmts.html#the-assert-statement)
- [Official pytest documentation: parametrize fixtures and test functions](https://docs.pytest.org/en/stable/how-to/parametrize.html)

## 🧭 Takeaways

- Parametrization keeps repeated behavior checks compact and visible.
- Scenario IDs make failures easier to scan.
- Not every repeated-looking test should be parametrized.
- Avoid shared mutable test data unless each case gets a fresh object.
