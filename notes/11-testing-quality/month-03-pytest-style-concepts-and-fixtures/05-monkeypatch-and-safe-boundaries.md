# Monkeypatch And Safe Boundaries

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain `monkeypatch` in everyday language.
- Temporarily change environment variables during a test.
- Replace a collaborator with a safe fake.
- Avoid tests that depend on real secrets or machine settings.
- Review monkeypatch use for clarity and cleanup.

## 🧠 Layman Explanation

Sometimes code reads something outside itself: an environment variable, a clock, a current folder, or a helper function. You do not want a test to depend on your real machine setting.

`monkeypatch` lets a test temporarily replace that outside thing. When the test finishes, pytest puts it back.

> Key mental model: monkeypatch changes the test room temporarily, then cleans the room before the next test enters.

## 🌍 Why This Matters

Professional tests often need to isolate boundaries. A boundary is where your code touches something outside its own small logic: environment variables, network clients, filesystem paths, subprocesses, clocks, or configuration.

| Boundary | Unsafe Test Habit | Safer Test Habit |
|---|---|---|
| Environment variables | use real secrets | set fake values with `monkeypatch` |
| External service | call the live service | use a fake collaborator |
| Current directory | assume developer location | use `tmp_path` and temporary changes |
| Feature flags | depend on machine state | set explicit test state |

## 📚 Concept Walkthrough

The `monkeypatch` fixture has helpers such as `setenv()`, `delenv()`, and `setattr()`. Use the smallest patch that proves the behavior.

| Method | Use |
|---|---|
| `setenv(name, value)` | temporarily set an environment variable |
| `delenv(name, raising=False)` | temporarily remove an environment variable |
| `setattr(object, name, value)` | temporarily replace an attribute or function |

Monkeypatch is powerful. That means it can also hide design problems. If every test needs five patches, the production code may need cleaner dependency injection.

## 💻 Code Example: Environment Flags And Fake Clock

Save this as `test_safe_monkeypatch.py`. Run it with `python test_safe_monkeypatch.py` or with `pytest test_safe_monkeypatch.py`.

```python
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Protocol

import pytest


class Clock(Protocol):
    def today_code(self) -> str:
        ...


@dataclass(frozen=True)
class FixedClock:
    code: str

    def today_code(self) -> str:
        return self.code


def review_mode_enabled() -> bool:
    return os.environ.get("SUPPORT_REVIEW_MODE", "off").strip().lower() == "on"


def build_review_label(ticket_code: str, clock: Clock) -> str:
    cleaned = ticket_code.strip().upper()
    if not cleaned:
        raise ValueError("ticket code is required")
    suffix = "review" if review_mode_enabled() else "normal"
    return f"{clock.today_code()}:{cleaned}:{suffix}"


def test_review_mode_defaults_to_off(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SUPPORT_REVIEW_MODE", raising=False)

    assert review_mode_enabled() is False


def test_review_mode_can_be_enabled(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SUPPORT_REVIEW_MODE", "on")

    assert review_mode_enabled() is True


def test_builds_label_with_fake_clock_and_enabled_mode(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SUPPORT_REVIEW_MODE", "on")
    clock = FixedClock("2026-05-08")

    assert build_review_label(" ticket-9 ", clock) == "2026-05-08:TICKET-9:review"


def test_rejects_blank_ticket_without_reading_secret_values(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("SUPPORT_REVIEW_MODE", "on")

    with pytest.raises(ValueError, match="ticket code is required"):
        build_review_label(" ", FixedClock("2026-05-08"))


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__]))
```

The environment variable is a fictional feature flag, not a password or token. Tests should never require real secrets. The clock is passed in as a small dependency, which is clearer than patching global time.

## ⚠️ Common Mistakes

- Using real API keys or private environment variables in tests.
- Patching too many internals instead of testing behavior.
- Forgetting that monkeypatch changes only the current test context.
- Patching global state when passing a dependency would be cleaner.
- Testing a fake that no longer resembles the real boundary.

## 💡 Reminder

Patch boundaries, not everything. A test should still explain the real behavior being protected.

## 🧼 Clean-Code Lens

- Prefer dependency arguments for clocks, clients, and repositories.
- Use `monkeypatch` for explicit test context.
- Keep environment values fake and harmless.
- Cleanly validate input before building labels or reports.
- Avoid live network, shell, or secret access in beginner tests.

## 🧪 Practice Tasks

1. Add a test for `"ON"` with uppercase letters.
2. Add a test for `" off "` with extra spaces.
3. Add a fake clock value for a different date.
4. Write a note explaining why the code accepts a `Clock` instead of calling the real date directly.
5. Identify one boundary you should not monkeypatch in beginner tests without instructor guidance.

## ✅ Knowledge Check

1. What does `monkeypatch.setenv()` change?
2. Why is `delenv(..., raising=False)` useful in a default-setting test?
3. Why does this lesson avoid real secrets?
4. What is the benefit of passing a fake clock as an argument?
5. When can monkeypatch use be a sign that production design needs improvement?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  ADD: uppercase on, spaced off, alternate fake date
  EXPLAIN: dependency injection, unsafe boundary
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: temporary env var, absent env tolerated, privacy, deterministic clock, excessive patching
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: os.environ](https://docs.python.org/3.14/library/os.html#os.environ)
- [Official Python 3.14 documentation: typing.Protocol](https://docs.python.org/3.14/library/typing.html#typing.Protocol)
- [Official pytest documentation: monkeypatch](https://docs.pytest.org/en/stable/how-to/monkeypatch.html)
- [Official pytest documentation: fixtures reference](https://docs.pytest.org/en/stable/reference/fixtures.html)

## 🧭 Takeaways

- `monkeypatch` safely changes test context for one test.
- Fake environment values should never be real secrets.
- Passing dependencies is often clearer than patching globals.
- Boundary tests should stay explicit, deterministic, and safe.
