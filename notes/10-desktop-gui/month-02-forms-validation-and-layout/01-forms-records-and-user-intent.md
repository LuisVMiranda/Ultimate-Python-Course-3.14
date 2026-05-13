# 01 - Forms, Records, and User Intent

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a desktop form does in plain language.
- Describe the difference between a field, a label, and a record.
- Choose only the fields a small app truly needs.
- Store form input in a testable Python data structure.
- Keep early form examples local, privacy-aware, and easy to inspect.

## 🧠 Layman Explanation

A form is a conversation with structure. Instead of letting the user type anything anywhere, the program asks for specific pieces of information: name, email, priority, and a note. Each answer goes into a field. Together, those answers become one record.

Good forms are not just boxes on a screen. They help the user understand what the program needs, avoid unnecessary information, and recover when something is missing.

> Mental model: a form is a tidy clipboard. Each line has a label, a reason, and a place where the answer belongs.

## 🌍 Why This Matters

Desktop data entry tools appear in support desks, school offices, clinics, labs, factories, finance teams, and internal operations groups. A small form might create tickets, collect equipment readings, prepare labels, record notes, or build local reports.

Professional form design starts before Tkinter. You first decide what the app should collect and why. That prevents clutter, privacy mistakes, and confusing validation later.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Field | One input slot | `email` stores the contact email text |
| Label | Text that explains a field | "Email" appears next to the entry box |
| Record | One complete submission | A support request created from all fields |
| Intent | Why the user is entering data | "Create a callback ticket" |
| Minimal data | Only what the job needs | Do not collect home address for a simple support note |

## 💻 Code Example: Model One Form Record

This first example has no GUI. It models the data the form will eventually collect.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class ContactTicket:
    name: str
    email: str
    priority: str
    note: str

    def summary(self) -> str:
        return f"{self.priority.upper()}: {self.name} <{self.email}> - {self.note}"


def make_demo_ticket() -> ContactTicket:
    return ContactTicket(
        name="Ari Silva",
        email="ari@example.com",
        priority="normal",
        note="Needs a callback about account setup.",
    )


def main() -> None:
    ticket = make_demo_ticket()
    print(ticket.summary())


if __name__ == "__main__":
    main()
```

## 🪟 Code Example: A First Form Skeleton

The GUI launch is explicit. Running the file normally prints the data model demo; `--show` opens the window.

```python
import argparse
import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk


@dataclass(frozen=True)
class ContactTicket:
    name: str
    email: str
    priority: str
    note: str


class TicketFormApp:
    def __init__(self, root: tk.Tk) -> None:
        self.name_text = tk.StringVar()
        self.email_text = tk.StringVar()
        self.priority_text = tk.StringVar(value="normal")
        self.note_text = tk.StringVar()

        root.title("Contact Ticket")
        frame = ttk.Frame(root, padding=16)
        frame.grid(row=0, column=0, sticky="nsew")

        ttk.Label(frame, text="Name").grid(row=0, column=0, sticky="w")
        ttk.Entry(frame, textvariable=self.name_text, width=28).grid(row=0, column=1, sticky="ew")

        ttk.Label(frame, text="Email").grid(row=1, column=0, sticky="w")
        ttk.Entry(frame, textvariable=self.email_text, width=28).grid(row=1, column=1, sticky="ew")

        ttk.Label(frame, text="Priority").grid(row=2, column=0, sticky="w")
        ttk.Combobox(
            frame,
            textvariable=self.priority_text,
            values=("low", "normal", "high"),
            state="readonly",
            width=12,
        ).grid(row=2, column=1, sticky="w")

        ttk.Label(frame, text="Note").grid(row=3, column=0, sticky="w")
        ttk.Entry(frame, textvariable=self.note_text, width=28).grid(row=3, column=1, sticky="ew")


def demo() -> None:
    ticket = ContactTicket("Ari Silva", "ari@example.com", "normal", "Callback requested.")
    print(ticket)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true", help="open the desktop form")
    args = parser.parse_args()

    if not args.show:
        demo()
        return

    root = tk.Tk()
    TicketFormApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

| Mistake | Result | Better Habit |
|---|---|---|
| Adding fields because they are easy to add | The form feels noisy and collects too much data | Start from the workflow goal |
| Using unlabeled entries | Users guess what each box means | Pair every input with a clear label |
| Treating raw text as a finished record | Bad data spreads through the app | Validate and normalize before creating the record |
| Asking for sensitive details too early | Privacy risk increases | Collect the minimum data needed |
| Building the whole app inside one callback | Logic becomes hard to test | Model records with plain Python first |

## 💡 Reminder

Before placing widgets, decide what record the form should create and why each field belongs there.

## 🧼 Clean-Code Lens

- Use a `dataclass` for the record shape.
- Keep field names specific and business-oriented.
- Keep GUI variables separate from the final record object.
- Avoid collecting unnecessary personal details.
- Keep the first GUI skeleton small enough to inspect.

## 🧪 Practice Tasks

1. Add a `department` field to the `ContactTicket` dataclass.
2. Decide whether `phone_number` belongs in this form and write one sentence explaining why or why not.
3. Add a `summary()` method that prints the priority and note.
4. Add a "Department" label and entry to the GUI skeleton.
5. List two pieces of information this form should not collect.

## ✅ Knowledge Check

1. What is the difference between a field and a record?
2. Why should form design start before widget placement?
3. Why is collecting unnecessary data a privacy concern?
4. What does `@dataclass(frozen=True)` communicate in the first example?
5. Why should raw GUI text not be treated as trusted final data?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: dataclass field, constructor value, summary impact
END

TASK 2
BEGIN
  CONSIDER: workflow need, privacy, optional contact channel
END

TASK 3
BEGIN
  CONSIDER: readable f-string, priority, note
END

TASK 4
BEGIN
  CONSIDER: Label, Entry, StringVar, grid row
END

TASK 5
BEGIN
  CONSIDER: sensitive identifiers, payment data, unrelated personal details
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: one input, complete submission, purpose first, data minimization, immutable record, validation boundary
END
```

## 🔗 Resources

- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [Python 3.14 `tkinter.ttk` documentation](https://docs.python.org/3.14/library/tkinter.ttk.html)
- [TkDocs: Basic widgets](https://tkdocs.com/tutorial/widgets.html)

## 🧭 Takeaways

- A form collects a structured record, not random text.
- Every field needs a purpose.
- Privacy starts with not asking for unnecessary data.
- Plain Python models make GUI apps easier to test.
- Tkinter widgets should display and collect data, not hide all rules.
