# Models, Commands, And View Helpers

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Model desktop app state with small dataclasses.
- Represent user actions as command functions.
- Format display rows with testable view helpers.
- Use `unittest` to check behavior before wiring widgets.

## 🧠 Layman Explanation

A desktop app is easier to reason about when it has a clean backstage area. The model remembers the facts, commands change those facts, and view helpers prepare those facts for the screen.

The window should not be the only place where the app "knows" what is happening.

> Key mental model: model first, command second, widget last.

## 🌍 Why This Matters

Professional desktop utilities often grow from a simple form into a workflow with filters, buttons, saved records, undo-like behavior, and status messages. A model-command-helper structure keeps the workflow understandable.

| Piece | Question It Answers | Example |
|---|---|---|
| Model | What is true right now? | Ticket list and selected ticket |
| Command | What should happen next? | Mark ticket as reviewed |
| View helper | How should this be shown? | Row text and badge label |
| Widget | Where should it appear? | `Treeview`, `Label`, or `Button` |

## 📚 Concept Walkthrough

A command is not the same as a GUI callback. A command expresses an application action in normal Python. A callback can call a command after reading widget state.

| Command Style | Better For | Avoid |
|---|---|---|
| Pure function returning new state | Small predictable workflows | Hidden global mutation |
| Method on a service object | Workflows with storage adapters | Huge controller classes |
| Thin callback around command | Tkinter integration | Long nested callback code |

## 💻 Code Example

```python
from dataclasses import dataclass, replace
import unittest


@dataclass(frozen=True)
class Ticket:
    ticket_id: int
    customer: str
    summary: str
    status: str = "new"


def mark_reviewed(ticket: Ticket) -> Ticket:
    if ticket.status == "closed":
        raise ValueError("Closed tickets cannot be reviewed again.")
    return replace(ticket, status="reviewed")


def format_ticket_row(ticket: Ticket) -> tuple[str, str, str]:
    badge = {
        "new": "Needs review",
        "reviewed": "Ready for work",
        "closed": "Closed",
    }.get(ticket.status, "Unknown")
    return (str(ticket.ticket_id), ticket.customer, badge)


class TicketCommandTests(unittest.TestCase):
    def test_mark_reviewed_returns_new_ticket(self) -> None:
        ticket = Ticket(101, "Nia Park", "Cannot sign in")
        reviewed = mark_reviewed(ticket)

        self.assertEqual(reviewed.status, "reviewed")
        self.assertEqual(ticket.status, "new")

    def test_closed_ticket_is_rejected(self) -> None:
        ticket = Ticket(102, "Omar Diaz", "Old request", "closed")
        with self.assertRaises(ValueError):
            mark_reviewed(ticket)

    def test_format_ticket_row_is_display_ready(self) -> None:
        row = format_ticket_row(Ticket(103, "Iris Wu", "Laptop setup", "reviewed"))
        self.assertEqual(row, ("103", "Iris Wu", "Ready for work"))


if __name__ == "__main__":
    unittest.main()
```

The tested pieces are exactly the pieces the GUI needs. A `Treeview` can insert `format_ticket_row(ticket)`, and a Review button can call `mark_reviewed(selected_ticket)`.

## ⚠️ Common Mistakes

- Letting a `Treeview` row become the only copy of important data.
- Formatting display text before the model is validated.
- Mutating selected records in place when tests need predictable behavior.
- Catching every exception in a command and hiding real programming mistakes.

## 💡 Reminder

Good view helpers make widgets simpler, but they should not reach into widgets themselves.

## 🧼 Clean-Code Lens

- Use dataclasses for small records.
- Keep command names action-oriented: `mark_reviewed`, `close_ticket`, `apply_filter`.
- Return data the GUI can display instead of forcing the GUI to infer it.
- Raise clear exceptions for invalid programmer-level command use.

## 🧪 Practice Tasks

1. Add a `close_ticket(ticket)` command that only accepts reviewed tickets.
2. Add a row helper that prefixes urgent tickets with `URGENT`.
3. Write tests for one valid transition and one invalid transition.

## ✅ Knowledge Check

1. What is the difference between a model and a widget row?
2. Why might a command return a new dataclass instead of mutating the old one?
3. What should a view helper return?
4. Why should command tests run without opening a Tkinter window?
5. When is raising `ValueError` useful in a command?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CHECK: status is reviewed
  RETURN: copy with status closed
  RAISE: clear error for new or already closed
END

TASK 2
BEGIN
  READ: priority field
  FORMAT: stable tuple for Treeview
  AVOID: widget access inside helper
END

TASK 3
BEGIN
  ASSERT: reviewed -> closed
  ASSERT: new -> raises ValueError
  WATCH: original record remains predictable
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: tkinter.ttk widgets](https://docs.python.org/3.14/library/tkinter.ttk.html)
- [TkDocs: Treeview](https://tkdocs.com/tutorial/tree.html)

## 🧭 Takeaways

- Models hold facts, commands change facts, and helpers prepare facts for display.
- A widget callback is easier to trust when it calls already-tested commands.
- Display formatting deserves tests because users make decisions from what they see.

