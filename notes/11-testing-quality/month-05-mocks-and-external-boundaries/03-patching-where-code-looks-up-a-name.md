# Patching Where Code Looks Up A Name

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain patching in plain language.
- Patch the name used by the code under test.
- Prefer dependency injection when it is clearer than patching.
- Review patch-heavy tests for brittleness.

## 🧠 Layman Explanation

Patching is like temporarily swapping the label on a tool drawer. When the code reaches for a named tool, the test puts a fake tool in that exact drawer for a short time.

The important part is the drawer. If you patch a different drawer, the code still grabs the real tool.

> Key mental model: patch the name your code looks up, not the name you wish it looked up.

## 🌍 Why This Matters

Teams use patching for hard-to-pass dependencies: current time, a module-level helper, a legacy client, or a third-party function. Patching can be useful, but it is easier to misuse than a simple injected fake.

This lesson shows patching as a targeted technique, not a default design style.

## 📚 Concept Walkthrough

| Technique | Best Fit | Risk |
|---|---|---|
| Pass a fake object | New code with clear boundaries | Requires slightly more design up front |
| `patch()` a looked-up name | Legacy or module-level dependency | Easy to patch the wrong name |
| `patch.object()` | Object or class attribute replacement | Can hide design problems |
| `monkeypatch` | pytest fixture for temporary environment/module changes | Can break internals if used too broadly |

If passing a dependency keeps the code easy to read, prefer that. If the code already looks up a module-level name, patch exactly that looked-up name.

## 💻 Code Example

Save this as `test_where_to_patch.py`. Run it with `python test_where_to_patch.py` or `pytest test_where_to_patch.py`.

```python
from __future__ import annotations

import sys
from unittest.mock import patch

import pytest


def fetch_remote_total(queue_name: str) -> int:
    raise RuntimeError("real network call disabled in tests")


def build_queue_report(queue_name: str) -> str:
    if not queue_name.strip():
        raise ValueError("queue_name is required")
    total = fetch_remote_total(queue_name)
    return f"{queue_name}: {total} open ticket(s)"


def test_patches_the_name_used_by_build_queue_report() -> None:
    current_module = sys.modules[__name__]

    with patch.object(current_module, "fetch_remote_total", return_value=12) as fake_fetch:
        report = build_queue_report("priority")

    assert report == "priority: 12 open ticket(s)"
    fake_fetch.assert_called_once_with("priority")


def test_validation_happens_before_patched_boundary() -> None:
    current_module = sys.modules[__name__]

    with patch.object(current_module, "fetch_remote_total", return_value=12) as fake_fetch:
        with pytest.raises(ValueError, match="required"):
            build_queue_report("   ")

    fake_fetch.assert_not_called()


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
```

The production function calls `fetch_remote_total` by name. The test patches that name on the current module object for the duration of the `with` block.

## ⚠️ Common Mistakes

- Patching the library's original name instead of the name imported into the module under test.
- Leaving a patch active beyond one test.
- Patching built-ins or pytest internals without a strong reason.
- Using patching to avoid improving a messy boundary.
- Forgetting to test the validation path that should avoid the patched call.

## 💡 Reminder

Patching is a sharp tool. Use the smallest patch that proves the behavior.

## 🧼 Clean-Code Lens

- Keep patch targets explicit and close to the test.
- Prefer context managers so patches are automatically undone.
- Assert the patch was not called when validation fails.
- Consider refactoring toward injected dependencies when patch targets become confusing.
- Keep patch-heavy tests focused on behavior, not internal choreography.

## 🧪 Practice Tasks

1. Add a test for `queue_name="billing"`.
2. Make the patched function raise `ConnectionError` and test the current behavior.
3. Refactor `build_queue_report()` to accept a `fetch_total` callable and compare the test shape.
4. Explain why the patch uses `sys.modules[__name__]` in this standalone lesson.
5. Identify one patch that would be too broad for beginner tests.

## ✅ Knowledge Check

1. What does "patch where looked up" mean?
2. Why is a context manager useful for patching?
3. What does `assert_not_called()` prove in the validation test?
4. When might dependency injection be better than patching?
5. Why can patching built-ins be risky?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  KEYWORDS: module under test, runtime name lookup, exact drawer
END

CHECK 2
BEGIN
  KEYWORDS: temporary replacement, cleanup, test isolation
END

CHECK 3
BEGIN
  KEYWORDS: validation first, no external request, safe failure
END

CHECK 4
BEGIN
  KEYWORDS: clearer boundary, fewer string patch targets, easier fakes
END

CHECK 5
BEGIN
  KEYWORDS: pytest internals, global behavior, confusing failures
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest.mock patchers](https://docs.python.org/3.14/library/unittest.mock.html#the-patchers)
- [Official Python 3.14 documentation: where to patch](https://docs.python.org/3.14/library/unittest.mock.html#where-to-patch)
- [Official pytest documentation: monkeypatch](https://docs.pytest.org/en/stable/how-to/monkeypatch.html)

## 🧭 Takeaways

- Patch the name the code under test actually uses.
- Keep patches scoped to one test.
- Prefer injected fakes when they make the design clearer.
- Validation tests should prove dangerous calls do not happen.
