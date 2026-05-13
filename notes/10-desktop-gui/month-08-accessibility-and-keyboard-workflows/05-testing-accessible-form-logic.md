# 05 - Testing Accessible Form Logic

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test form validation without opening a GUI.
- Check command routing through state changes.
- Verify focus targets as data.
- Use `unittest` for deterministic desktop-core checks.
- Separate accessibility-adjacent logic from widget mechanics.

## 🧠 Layman Explanation

You cannot fully prove accessibility with unit tests alone. A real person still needs to use the interface. But you can test many important promises: required fields, status messages, command behavior, and which field should receive focus after an error.

This is like checking the building plan before walking through the building. The plan check does not replace the walk-through, but it catches many mistakes early.

> Mental model: test the promises your interface makes before you test the pixels.

## 🌍 Why This Matters

GUI testing can become fragile when every check depends on opening windows. Professional desktop apps keep their core rules in plain Python functions and classes so they can be checked in continuous integration, on a developer laptop, or in a headless environment.

## 📚 Concept Walkthrough

| Test Target | What It Proves | Does It Need a Window? |
|---|---|---|
| Required fields | Missing data is caught | No |
| Focus target key | App knows where correction starts | No |
| Command router | Save and clear use shared behavior | No |
| Widget focus display | Tkinter moves focus correctly | Yes, usually manual or integration |
| Screen-reader behavior | Assistive technology can interpret app | Manual and platform-specific |

## 💻 Code Example: Unit Tests for Form Logic

```python
import unittest
from dataclasses import dataclass


@dataclass(frozen=True)
class ValidationResult:
    ok: bool
    message: str
    focus_key: str | None = None


def validate(values: dict[str, str]) -> ValidationResult:
    if not values.get("name", "").strip():
        return ValidationResult(False, "Name is required.", "name")
    if "@" not in values.get("email", ""):
        return ValidationResult(False, "Enter a valid email address.", "email")
    if values.get("category") not in {"General", "Billing", "Technical"}:
        return ValidationResult(False, "Choose a supported category.", "category")
    return ValidationResult(True, "Form is ready to save.")


class AccessibleFormLogicTests(unittest.TestCase):
    def test_missing_name_targets_name_field(self) -> None:
        result = validate({"name": "", "email": "a@example.com", "category": "General"})
        self.assertFalse(result.ok)
        self.assertEqual(result.focus_key, "name")

    def test_invalid_email_targets_email_field(self) -> None:
        result = validate({"name": "Ari", "email": "not-email", "category": "General"})
        self.assertFalse(result.ok)
        self.assertEqual(result.message, "Enter a valid email address.")
        self.assertEqual(result.focus_key, "email")

    def test_valid_form_is_ready(self) -> None:
        result = validate({"name": "Ari", "email": "ari@example.com", "category": "Billing"})
        self.assertTrue(result.ok)
        self.assertIsNone(result.focus_key)


if __name__ == "__main__":
    unittest.main(verbosity=2)
```

## 💻 Code Example: Testing Command State

```python
from dataclasses import dataclass


@dataclass
class CommandState:
    status: str = "Ready."
    clear_count: int = 0


def clear_form(state: CommandState) -> None:
    state.clear_count += 1
    state.status = "Form cleared."


if __name__ == "__main__":
    state = CommandState()
    clear_form(state)
    print(state.status)
```

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Testing only happy paths | Accessibility failures often happen on errors | Test missing and invalid fields |
| Opening windows in unit tests | Tests fail on machines without displays | Test pure logic separately |
| Asserting vague messages | Poor feedback slips through | Check exact user-safe status |
| Testing focus widgets too early | Fragile and platform-specific | Test focus keys first |
| Ignoring manual review | Automated checks miss real usability | Add a keyboard walk-through checklist |

## 💡 Reminder

Unit tests can prove that your app knows what should happen; manual review proves that users can experience it.

## 🧼 Clean-Code Lens

- Keep validation in plain functions.
- Represent focus targets with stable field keys.
- Use exact status-message assertions for important feedback.
- Test commands through state changes.
- Reserve GUI-window tests for a smaller integration layer.

## 🧪 Practice Tasks

1. Add a test for an unsupported category.
2. Add a test that a valid form returns the ready message.
3. Write a manual keyboard walk-through for the capstone.
4. Add a command-state test for `save_record`.
5. Explain what unit tests cannot prove about accessibility.

## ✅ Knowledge Check

1. Why should form validation be testable without a window?
2. What does a focus-key test prove?
3. Why should error messages be asserted exactly in tests?
4. What accessibility checks still need manual review?
5. Why is it useful to separate command state from widgets?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: category Other, ok false, focus category
END

TASK 2
BEGIN
  CONSIDER: ok true, exact ready message
END

TASK 3
BEGIN
  CONSIDER: Tab order, shortcuts, validation, focus return
END

TASK 4
BEGIN
  CONSIDER: state.saved, status, validation result
END

TASK 5
BEGIN
  CONSIDER: screen reader, visual contrast, real keyboard feel
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: headless checks, target field, feedback quality, human assistive testing, shared behavior
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)

## 🧭 Takeaways

- Unit tests catch many accessibility-adjacent workflow problems.
- Focus targets can be tested as plain data.
- Exact status messages protect feedback quality.
- GUI tests should not replace pure logic tests.
- Manual keyboard review remains necessary.
