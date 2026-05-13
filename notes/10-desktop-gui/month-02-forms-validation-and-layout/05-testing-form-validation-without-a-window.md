# 05 - Testing Form Validation Without a Window

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why GUI-adjacent logic should be tested without opening windows.
- Write tests for validation, normalization, and submit behavior.
- Use boundary cases for required fields and note length.
- Keep tests deterministic and local.
- Decide what belongs in unit tests versus manual GUI checks.

## 🧠 Layman Explanation

You do not need to open the whole shop to test whether the cash register can add. In the same way, you do not need to open a desktop window to test whether a form accepts valid data and rejects bad data.

The window is important, but most rules live in plain Python. Test those rules directly. Then manually open the GUI only when checking layout and interaction.

> Mental model: test the engine on a bench before driving the car around the block.

## 🌍 Why This Matters

Automated checks should be reliable on developer machines, CI servers, and headless environments. GUI windows can hang automation or fail on machines without display support. Keeping validation tests window-free makes the app easier to trust and easier to maintain.

This is especially important for desktop tools that handle local records, private notes, or operational decisions. A small regression in validation can become a real workflow problem.

## 📚 Concept Walkthrough

| Test Target | Window Needed? | Example Check |
|---|---:|---|
| Normalize text | No | `" Ari  Silva "` becomes `"Ari Silva"` |
| Validate required fields | No | Blank name returns an error |
| Validate note length | No | 121-character note is rejected |
| Submit workflow | No | Valid submit adds one record |
| Visual spacing and focus | Yes | Manual GUI check with `--show` |

## 💻 Code Example: Unit-Test the Form Core

```python
import unittest
from dataclasses import dataclass, field


ALLOWED_PRIORITIES = {"low", "normal", "high"}
MAX_NOTE_LENGTH = 120


@dataclass(frozen=True)
class ContactTicket:
    name: str
    email: str
    priority: str
    note: str


@dataclass(frozen=True)
class ValidationResult:
    ticket: ContactTicket | None
    errors: tuple[str, ...]

    def is_valid(self) -> bool:
        return self.ticket is not None and not self.errors


@dataclass
class TicketStore:
    records: list[ContactTicket] = field(default_factory=list)

    def add(self, ticket: ContactTicket) -> None:
        self.records.append(ticket)


def normalize_text(value: str) -> str:
    return " ".join(value.strip().split())


def validate_ticket(name: str, email: str, priority: str, note: str) -> ValidationResult:
    clean_name = normalize_text(name)
    clean_email = email.strip().lower()
    clean_priority = priority.strip().lower()
    clean_note = normalize_text(note)
    errors: list[str] = []

    if not clean_name:
        errors.append("Name is required.")
    if "@" not in clean_email:
        errors.append("Email should include @.")
    if clean_priority not in ALLOWED_PRIORITIES:
        errors.append("Priority must be low, normal, or high.")
    if not clean_note:
        errors.append("Note is required.")
    elif len(clean_note) > MAX_NOTE_LENGTH:
        errors.append("Note must be 120 characters or fewer.")

    if errors:
        return ValidationResult(None, tuple(errors))
    return ValidationResult(ContactTicket(clean_name, clean_email, clean_priority, clean_note), ())


def submit_ticket(store: TicketStore, name: str, email: str, priority: str, note: str) -> ValidationResult:
    result = validate_ticket(name, email, priority, note)
    if result.ticket is not None:
        store.add(result.ticket)
    return result


class FormCoreTests(unittest.TestCase):
    def test_normalizes_name_and_note(self) -> None:
        result = validate_ticket(" Ari  Silva ", "ari@example.com", "normal", " Needs   callback. ")
        self.assertTrue(result.is_valid())
        self.assertEqual(result.ticket, ContactTicket("Ari Silva", "ari@example.com", "normal", "Needs callback."))

    def test_rejects_blank_required_fields(self) -> None:
        result = validate_ticket(" ", " ", "normal", " ")
        self.assertIn("Name is required.", result.errors)
        self.assertIn("Email should include @.", result.errors)
        self.assertIn("Note is required.", result.errors)

    def test_rejects_note_over_limit(self) -> None:
        result = validate_ticket("Ari", "ari@example.com", "normal", "x" * 121)
        self.assertEqual(result.errors, ("Note must be 120 characters or fewer.",))

    def test_submit_adds_only_valid_records(self) -> None:
        store = TicketStore()
        submit_ticket(store, " ", "bad", "normal", " ")
        self.assertEqual(store.records, [])

        submit_ticket(store, "Ari", "ari@example.com", "high", "Needs callback.")
        self.assertEqual(len(store.records), 1)


if __name__ == "__main__":
    unittest.main()
```

## 🧪 Manual GUI Checks Still Matter

| Manual Check | Why Unit Tests Do Not Fully Cover It |
|---|---|
| Window opens on the learner's machine | Depends on OS, display, and Tk installation |
| Labels align with fields | Visual behavior |
| Keyboard navigation feels natural | Interaction behavior |
| Error messages fit the space | Visual and text layout |
| Reset button is easy to distinguish | User experience judgment |

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Testing only the GUI by clicking manually | Regressions are easy to miss | Test the pure core automatically |
| Opening windows in every automated test | CI or headless runs may hang | Keep `--show` separate |
| Testing only happy paths | Bad input breaks later | Include blank, malformed, and boundary cases |
| Using real private data in tests | Privacy risk | Use fictional local examples |
| Treating manual checks as optional forever | Visual bugs survive | Do both automated core tests and focused manual checks |

## 💡 Reminder

Automated tests should prove the rules. Manual GUI checks should prove the human-facing screen.

## 🧼 Clean-Code Lens

- Keep test data fictional.
- Give tests names that describe behavior.
- Test boundaries like maximum note length.
- Keep storage in memory for beginner tests.
- Avoid sleeping, polling, or opening windows in unit tests.

## 🧪 Practice Tasks

1. Add a test that accepts exactly 120 characters in the note.
2. Add a test that rejects an unsupported priority.
3. Add a `TicketStore.count()` method and test it.
4. Write a manual checklist for `--show` mode.
5. Add one test proving email is lowercased.

## ✅ Knowledge Check

1. Why should validation tests avoid opening Tkinter windows?
2. Which parts of a form app are best for unit tests?
3. Why are boundary tests useful?
4. What should still be checked manually?
5. Why should examples use fictional local data?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: note length 120, no error, valid result
END

TASK 2
BEGIN
  CONSIDER: priority urgent, expected error
END

TASK 3
BEGIN
  CONSIDER: len(records), initial zero, after add
END

TASK 4
BEGIN
  CONSIDER: labels, tab order, feedback fit, reset behavior
END

TASK 5
BEGIN
  CONSIDER: uppercase input, lowercase stored email
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: headless reliability, pure functions and stores, edge cases, layout and interaction, privacy
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [TkDocs: Event loop](https://tkdocs.com/tutorial/eventloop.html)

## 🧭 Takeaways

- GUI-adjacent logic can and should be tested without windows.
- Unit tests protect validation, normalization, and submit rules.
- Manual checks still matter for layout and interaction.
- Fictional local test data protects privacy.
- Explicit GUI launch keeps automated verification safe.
