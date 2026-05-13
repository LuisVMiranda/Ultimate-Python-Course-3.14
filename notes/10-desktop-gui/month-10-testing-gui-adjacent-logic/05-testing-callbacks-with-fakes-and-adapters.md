# Testing Callbacks With Fakes And Adapters

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain when to use a fake instead of a real dialog, file, or database.
- Test callback-adjacent behavior without creating a Tkinter window.
- Use small adapter interfaces to isolate side effects.
- Keep tests honest without over-mocking the application.

## 🧠 Layman Explanation

A fake is a training version of something expensive, slow, or awkward. A fake file picker can return a pretend path. A fake message service can remember what message would have been shown. The app still practices the workflow, but the test stays controlled.

> Key mental model: fake the boundary, not the rule you are trying to test.

## 🌍 Why This Matters

GUI callbacks often need dialogs, repositories, clocks, file pickers, and status labels. If tests use all of those real pieces at once, they become fragile. If tests fake the wrong thing, they stop proving anything useful.

| Boundary | Real Object | Test Double |
|---|---|---|
| File picker | Tkinter dialog | Fake path chooser |
| Message dialog | `messagebox` | Fake notifier |
| Storage | CSV/SQLite repository | In-memory repository |
| Clock | Current time | Fixed clock function |

## 📚 Concept Walkthrough

An adapter is a small object that wraps a side effect. In production, it talks to Tkinter or the filesystem. In tests, a fake adapter records the call or returns known data.

| Test Double | Meaning | Use Carefully |
|---|---|---|
| Fake | Working simplified implementation | Good for repositories |
| Stub | Returns a prepared value | Good for path pickers |
| Spy | Records calls for assertions | Good for notifiers |
| Mock | Flexible object from `unittest.mock` | Best when interface is small |

## 💻 Code Example

```python
from dataclasses import dataclass
import unittest


@dataclass(frozen=True)
class Ticket:
    customer: str
    summary: str


class FakeRepository:
    def __init__(self) -> None:
        self.saved: list[Ticket] = []

    def save(self, ticket: Ticket) -> None:
        self.saved.append(ticket)


class FakeNotifier:
    def __init__(self) -> None:
        self.messages: list[str] = []

    def show_info(self, message: str) -> None:
        self.messages.append(message)


def submit_ticket(
    raw_customer: str,
    raw_summary: str,
    repository: FakeRepository,
    notifier: FakeNotifier,
) -> str:
    customer = raw_customer.strip()
    summary = raw_summary.strip()
    if not customer or len(summary) < 8:
        notifier.show_info("Fix the highlighted fields before saving.")
        return "invalid"

    repository.save(Ticket(customer, summary))
    notifier.show_info("Ticket saved.")
    return "saved"


class SubmitTicketTests(unittest.TestCase):
    def test_valid_submission_saves_and_notifies(self) -> None:
        repo = FakeRepository()
        notifier = FakeNotifier()

        result = submit_ticket(" Ana ", "Keyboard replacement", repo, notifier)

        self.assertEqual(result, "saved")
        self.assertEqual(repo.saved, [Ticket("Ana", "Keyboard replacement")])
        self.assertEqual(notifier.messages, ["Ticket saved."])

    def test_invalid_submission_does_not_save(self) -> None:
        repo = FakeRepository()
        notifier = FakeNotifier()

        result = submit_ticket("", "short", repo, notifier)

        self.assertEqual(result, "invalid")
        self.assertEqual(repo.saved, [])
        self.assertEqual(notifier.messages, ["Fix the highlighted fields before saving."])


if __name__ == "__main__":
    unittest.main()
```

This example uses simple fake classes rather than a real `messagebox` or database. The callback can call `submit_ticket(...)`; the test checks the behavior without showing a modal dialog.

## ⚠️ Common Mistakes

- Mocking the function being tested instead of its boundary.
- Building huge fake classes that become harder to trust than the real code.
- Testing only that a mock was called, without checking important state.
- Letting a fake accept impossible behavior that production would reject.

## 💡 Reminder

Fakes should make the test clearer. If a fake hides the real rule, it is the wrong fake.

## 🧼 Clean-Code Lens

- Keep adapter methods narrow and named after user intent.
- Prefer small hand-written fakes before complex mocks for beginner code.
- Use `unittest.mock` when you need call assertions around a small external boundary.
- Keep side effects at the edge of the application.

## 🧪 Practice Tasks

1. Add a fake `Clock` function so saved tickets receive a fixed timestamp.
2. Add a fake path chooser that can return `None` when the user cancels.
3. Write a test showing cancellation does not save or show a success message.

## ✅ Knowledge Check

1. What is the difference between a fake and a mock?
2. Why should a test fake the notifier instead of opening a real message box?
3. What does "fake the boundary, not the rule" mean?
4. Why are small adapter interfaces easier to test?
5. What should you assert besides "method was called"?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  PASS: clock callable into command
  RETURN: fixed string or datetime in test
  ASSERT: saved ticket contains expected timestamp
END

TASK 2
BEGIN
  CREATE: chooser fake with selected_path
  IF: selected_path is None
    RETURN: cancelled state
END

TASK 3
BEGIN
  ARRANGE: chooser returns None
  ACT: command
  ASSERT: repository unchanged
  ASSERT: no success message
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest.mock](https://docs.python.org/3.14/library/unittest.mock.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: tkinter.messagebox](https://docs.python.org/3.14/library/tkinter.messagebox.html)
- [Official Python 3.14 documentation: tkinter.filedialog](https://docs.python.org/3.14/library/dialog.html#module-tkinter.filedialog)

## 🧭 Takeaways

- Fakes and adapters keep callback tests deterministic.
- Side effects belong at the edge, where they can be swapped for tests.
- A good callback test proves user-visible behavior, not just internal calls.

