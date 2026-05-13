# 04 - Submit, Reset, and Feedback Workflows

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what should happen when a user submits a form.
- Separate submit, reset, and feedback responsibilities.
- Show validation errors without losing user input.
- Create a successful record only after validation passes.
- Keep GUI callbacks short and responsive.

## 🧠 Layman Explanation

Submitting a form is like handing paperwork to a clerk. The clerk should check it, explain anything missing, and only file it when it is ready. Resetting the form is different. Reset means the user intentionally clears the clipboard and starts again.

A good GUI does not punish mistakes. If validation fails, it keeps the user's text visible and shows what needs attention.

> Mental model: submit checks and files; reset clears and starts over. Do not mix those jobs.

## 🌍 Why This Matters

Many desktop tools fail in small workflow moments. A button clears a form by accident. An error message disappears too quickly. A successful submission looks the same as a failed one. These problems cause duplicate work and lost trust.

Professional apps make state visible: pending input, validation errors, and successful submissions should feel different.

## 📚 Concept Walkthrough

| Workflow Piece | Responsibility | Good Behavior |
|---|---|---|
| Submit button | Validate and create a record | Keeps input when there are errors |
| Reset button | Clear input intentionally | Restores defaults |
| Feedback label | Tell the user what happened | Specific, calm message |
| Record store | Hold accepted records | Changes only after valid submit |
| Callback | Coordinate one user action | Short and readable |

## 💻 Code Example: Submit and Reset Without a GUI

This controller is plain Python. The GUI can call it later.

```python
from dataclasses import dataclass, field


ALLOWED_PRIORITIES = {"low", "normal", "high"}


@dataclass(frozen=True)
class ContactTicket:
    name: str
    email: str
    priority: str
    note: str


@dataclass
class TicketFormController:
    records: list[ContactTicket] = field(default_factory=list)
    feedback: str = "Enter a ticket, then submit."

    def submit(self, name: str, email: str, priority: str, note: str) -> bool:
        cleaned_name = " ".join(name.strip().split())
        cleaned_email = email.strip().lower()
        cleaned_priority = priority.strip().lower()
        cleaned_note = " ".join(note.strip().split())
        errors: list[str] = []

        if not cleaned_name:
            errors.append("Name is required.")
        if "@" not in cleaned_email:
            errors.append("Email should include @.")
        if cleaned_priority not in ALLOWED_PRIORITIES:
            errors.append("Priority must be low, normal, or high.")
        if not cleaned_note:
            errors.append("Note is required.")

        if errors:
            self.feedback = "Fix: " + " ".join(errors)
            return False

        self.records.append(ContactTicket(cleaned_name, cleaned_email, cleaned_priority, cleaned_note))
        self.feedback = f"Saved ticket for {cleaned_name}."
        return True

    def reset_feedback(self) -> None:
        self.feedback = "Form reset. Enter a new ticket."


def main() -> None:
    controller = TicketFormController()
    print(controller.submit("Ari", "ari@example.com", "normal", "Needs callback."))
    print(controller.feedback)
    print(len(controller.records))


if __name__ == "__main__":
    main()
```

## 🪟 Code Example: Connect the Workflow to Tkinter

```python
import argparse
import tkinter as tk
from dataclasses import dataclass, field
from tkinter import ttk


ALLOWED_PRIORITIES = {"low", "normal", "high"}


@dataclass(frozen=True)
class ContactTicket:
    name: str
    email: str
    priority: str
    note: str


@dataclass
class TicketFormController:
    records: list[ContactTicket] = field(default_factory=list)
    feedback: str = "Enter a ticket, then submit."

    def submit(self, name: str, email: str, priority: str, note: str) -> bool:
        cleaned_name = " ".join(name.strip().split())
        cleaned_email = email.strip().lower()
        cleaned_priority = priority.strip().lower()
        cleaned_note = " ".join(note.strip().split())
        errors: list[str] = []

        if not cleaned_name:
            errors.append("Name is required.")
        if "@" not in cleaned_email:
            errors.append("Email should include @.")
        if cleaned_priority not in ALLOWED_PRIORITIES:
            errors.append("Priority must be low, normal, or high.")
        if not cleaned_note:
            errors.append("Note is required.")

        if errors:
            self.feedback = "Fix: " + " ".join(errors)
            return False

        self.records.append(ContactTicket(cleaned_name, cleaned_email, cleaned_priority, cleaned_note))
        self.feedback = f"Saved ticket for {cleaned_name}."
        return True

    def reset_feedback(self) -> None:
        self.feedback = "Form reset. Enter a new ticket."


class TicketWorkflowApp:
    def __init__(self, root: tk.Tk, controller: TicketFormController) -> None:
        self.controller = controller
        self.name_text = tk.StringVar()
        self.email_text = tk.StringVar()
        self.priority_text = tk.StringVar(value="normal")
        self.note_text = tk.StringVar()
        self.feedback_text = tk.StringVar(value=controller.feedback)

        root.title("Ticket Workflow")
        frame = ttk.Frame(root, padding=16)
        frame.grid(row=0, column=0, sticky="nsew")
        frame.columnconfigure(1, weight=1)

        fields = (
            ("Name", self.name_text),
            ("Email", self.email_text),
            ("Note", self.note_text),
        )
        for row, (label, variable) in enumerate(fields):
            ttk.Label(frame, text=label).grid(row=row, column=0, sticky="w", padx=(0, 8), pady=4)
            ttk.Entry(frame, textvariable=variable).grid(row=row, column=1, sticky="ew", pady=4)

        ttk.Label(frame, text="Priority").grid(row=3, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Combobox(
            frame,
            textvariable=self.priority_text,
            values=("low", "normal", "high"),
            state="readonly",
            width=12,
        ).grid(row=3, column=1, sticky="w", pady=4)

        ttk.Button(frame, text="Submit", command=self.handle_submit).grid(row=4, column=0, pady=(12, 0))
        ttk.Button(frame, text="Reset", command=self.handle_reset).grid(row=4, column=1, sticky="w", pady=(12, 0))
        ttk.Label(frame, textvariable=self.feedback_text).grid(row=5, column=0, columnspan=2, sticky="w", pady=(12, 0))

    def handle_submit(self) -> None:
        saved = self.controller.submit(
            self.name_text.get(),
            self.email_text.get(),
            self.priority_text.get(),
            self.note_text.get(),
        )
        self.feedback_text.set(self.controller.feedback)
        if saved:
            self.name_text.set("")
            self.email_text.set("")
            self.note_text.set("")
            self.priority_text.set("normal")

    def handle_reset(self) -> None:
        self.name_text.set("")
        self.email_text.set("")
        self.note_text.set("")
        self.priority_text.set("normal")
        self.controller.reset_feedback()
        self.feedback_text.set(self.controller.feedback)


def demo() -> None:
    controller = TicketFormController()
    controller.submit("Ari", "ari@example.com", "normal", "Needs callback.")
    print(controller.feedback)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true", help="open the workflow form")
    args = parser.parse_args()

    if not args.show:
        demo()
        return

    root = tk.Tk()
    TicketWorkflowApp(root, TicketFormController())
    root.mainloop()


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Clearing fields after failed validation | User loses work | Keep input visible on errors |
| Resetting without a clear user action | Accidental data loss | Use a separate Reset button |
| Showing only "invalid" | User cannot fix the form | Show field-specific feedback |
| Saving before validation finishes | Bad records enter the app | Append records only after checks pass |
| Doing slow work inside submit | UI freezes | Keep callback short and defer long work |

## 💡 Reminder

Failed validation should preserve user effort. Successful submission can clear fields because the record was accepted.

## 🧼 Clean-Code Lens

- Put workflow rules in a controller object.
- Keep callbacks as small coordinators.
- Store accepted records only after validation.
- Keep feedback text in one predictable place.
- Treat reset as intentional user action.

## 🧪 Practice Tasks

1. Change the controller so it reports how many records have been saved.
2. Add a `clear_after_save` setting and decide whether it should default to true.
3. Add a test for failed submission preserving the record count.
4. Add a "Saved records" label to the GUI.
5. Write one feedback message for a successful high-priority ticket.

## ✅ Knowledge Check

1. Why should failed validation keep the user's typed input?
2. What is the difference between submit and reset?
3. Why should records be appended only after validation passes?
4. Why should GUI callbacks stay short?
5. What makes feedback useful after a successful submit?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: len(records), feedback string, after append
END

TASK 2
BEGIN
  CONSIDER: user expectation, accidental loss, setting ownership
END

TASK 3
BEGIN
  CONSIDER: bad input, submit false, records remains zero
END

TASK 4
BEGIN
  CONSIDER: StringVar, refresh after submit, columnspan
END

TASK 5
BEGIN
  CONSIDER: saved name, high priority, clear result
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: preserve effort, separate actions, data integrity, event loop responsiveness, confirmation
END
```

## 🔗 Resources

- [Python 3.14 `tkinter` documentation: important Tk concepts](https://docs.python.org/3.14/library/tkinter.html#important-tk-concepts)
- [Python 3.14 `tkinter.ttk` documentation](https://docs.python.org/3.14/library/tkinter.ttk.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [TkDocs: Event loop](https://tkdocs.com/tutorial/eventloop.html)

## 🧭 Takeaways

- Submit, reset, and feedback are separate workflow responsibilities.
- Failed validation should not erase user input.
- Accepted records should change only after validation passes.
- A controller keeps workflow rules testable.
- Short callbacks help preserve responsive desktop behavior.
