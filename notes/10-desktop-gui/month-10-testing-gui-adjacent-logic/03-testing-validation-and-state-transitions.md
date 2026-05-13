# Testing Validation And State Transitions

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test form validation rules with clear expected messages.
- Model desktop workflow state transitions.
- Check edge cases without relying on manual clicks.
- Keep user-facing errors helpful and privacy-aware.

## 🧠 Layman Explanation

Validation is the guardrail before the app does work. State transitions are the traffic lights that decide what actions are allowed next. If either one is wrong, the interface can look fine while the workflow quietly breaks.

Tests let you check those guardrails and traffic lights directly.

> Key mental model: test the rule before trusting the screen that triggers it.

## 🌍 Why This Matters

Desktop apps often collect local user input: names, emails, file paths, notes, statuses, and choices. A polished app prevents bad records, explains what needs fixing, and only enables actions at the right time.

| Workflow Moment | Risk | Testable Rule |
|---|---|---|
| User types text | Missing or invalid fields | Validation returns exact messages |
| User clicks Submit | Duplicate or incomplete record | Command rejects invalid state |
| User edits record | Losing changes | State records dirty/clean status |
| User closes window | Unsaved work | Decision helper asks before closing |

## 📚 Concept Walkthrough

State transition means moving from one allowed state to another. For example, a draft can become saved, a saved record can become dirty after editing, and a dirty record can become saved again.

| State | Meaning | Allowed Action |
|---|---|---|
| `draft` | Not saved yet | Validate and save |
| `saved` | Matches storage | Edit or close |
| `dirty` | Changed since last save | Save, discard, or ask before close |
| `error` | Save failed | Show status and allow retry |

## 💻 Code Example

```python
from dataclasses import dataclass, replace
import unittest


@dataclass(frozen=True)
class FormState:
    title: str
    owner_email: str
    status: str = "draft"


def validate_form(state: FormState) -> list[str]:
    errors: list[str] = []
    if not state.title.strip():
        errors.append("Title is required.")
    if "@" not in state.owner_email or state.owner_email.endswith("@"):
        errors.append("Owner email must look valid.")
    return errors


def edit_title(state: FormState, new_title: str) -> FormState:
    next_status = "dirty" if state.status == "saved" else state.status
    return replace(state, title=new_title, status=next_status)


def save_state(state: FormState) -> FormState:
    errors = validate_form(state)
    if errors:
        raise ValueError("; ".join(errors))
    return replace(state, status="saved")


def close_decision(state: FormState) -> str:
    if state.status == "dirty":
        return "ask"
    if state.status == "error":
        return "warn"
    return "close"


class FormStateTests(unittest.TestCase):
    def test_invalid_email_is_reported(self) -> None:
        errors = validate_form(FormState("Onboarding", "person@"))
        self.assertIn("Owner email must look valid.", errors)

    def test_editing_saved_state_becomes_dirty(self) -> None:
        state = FormState("Onboarding", "admin@example.test", "saved")
        self.assertEqual(edit_title(state, "New onboarding").status, "dirty")

    def test_dirty_state_should_ask_before_close(self) -> None:
        state = FormState("Onboarding", "admin@example.test", "dirty")
        self.assertEqual(close_decision(state), "ask")

    def test_valid_draft_can_be_saved(self) -> None:
        state = FormState("Onboarding", "admin@example.test")
        self.assertEqual(save_state(state).status, "saved")


if __name__ == "__main__":
    unittest.main()
```

The tests do not prove the window looks beautiful. They prove the rules behind the window are stable.

## ⚠️ Common Mistakes

- Checking only happy-path input.
- Returning one vague message like `Invalid form` for every error.
- Treating email validation as perfect security instead of lightweight user feedback.
- Forgetting unsaved-change behavior until users lose work.

## 💡 Reminder

Validation tests should protect both correctness and user trust.

## 🧼 Clean-Code Lens

- Keep validation messages specific but avoid exposing private paths or tracebacks.
- Represent workflow state with explicit strings or enums instead of scattered booleans.
- Test every transition that enables, disables, saves, closes, or discards data.
- Keep validation separate from storage so failed saves do not partially write data.

## 🧪 Practice Tasks

1. Add a `description` field that must be at least 15 characters.
2. Add a `discard_changes(state)` helper that returns a saved state only from dirty state.
3. Write tests for invalid description, discard from dirty, and discard from draft.

## ✅ Knowledge Check

1. What is a state transition in a desktop workflow?
2. Why should validation return clear messages?
3. Why is a dirty state important?
4. What should happen before closing a window with unsaved changes?
5. Why should validation and storage be separate?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  ADD: description field
  CHECK: stripped length >= 15
  MESSAGE: specific and user-facing
END

TASK 2
BEGIN
  IF: status is dirty
    RETURN: state with saved status or previous saved snapshot
  ELSE:
    RAISE or return unchanged by design
END

TASK 3
BEGIN
  TEST: invalid description message
  TEST: dirty discard allowed
  TEST: draft discard rejected or unchanged
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: built-in exceptions](https://docs.python.org/3.14/library/exceptions.html)
- [TkDocs: Windows and dialogs](https://tkdocs.com/tutorial/windows.html)

## 🧭 Takeaways

- Validation protects both data quality and the user experience.
- State transitions make desktop workflows predictable.
- Automated tests catch workflow bugs long before a full GUI test would.

