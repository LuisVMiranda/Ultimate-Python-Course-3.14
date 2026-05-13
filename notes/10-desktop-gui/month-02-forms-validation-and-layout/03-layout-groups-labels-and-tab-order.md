# 03 - Layout Groups, Labels, and Tab Order

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why form layout affects correctness and usability.
- Use frames and label frames to group related fields.
- Use `grid()` with rows, columns, padding, and sticky alignment.
- Keep labels close to the inputs they explain.
- Think about keyboard flow before adding extra decoration.

## 🧠 Layman Explanation

Layout is the way a form arranges its questions. A messy form makes the user work harder. A clean form guides the eyes from label to input, then from one field to the next.

In Tkinter, `grid()` is a practical layout manager for forms because it behaves like a table: labels can live in one column, inputs in another, and buttons can sit below the fields.

> Mental model: layout is the desk arrangement. If the tools are in the right place, the work feels easier and mistakes are less likely.

## 🌍 Why This Matters

Internal desktop apps are often used repeatedly. A confusing layout wastes time every day. Worse, users can enter data in the wrong field or miss an important message. Professional GUI work is not only about appearance. It is about reducing cognitive load.

This matters for accessibility too. Keyboard users need a predictable field order. Clear labels help everyone, including people using screen magnification or high-contrast settings.

## 📚 Concept Walkthrough

| Layout Tool | Meaning | Practical Use |
|---|---|---|
| `ttk.Frame` | Container for related widgets | Main content area |
| `ttk.LabelFrame` | Group with a visible title | "Contact Details" group |
| `grid(row=, column=)` | Position widgets in a table-like layout | Labels left, entries right |
| `sticky="ew"` | Stretch east and west | Entry grows with the window |
| Padding | Space around widgets | Prevent crowded forms |

## 💻 Code Example: Build a Grouped Form

The default run prints a layout plan. Use `--show` only when you want to open the GUI.

```python
import argparse
import tkinter as tk
from tkinter import ttk


FIELD_PLAN = (
    ("Contact Details", ("Name", "Email")),
    ("Ticket Details", ("Priority", "Note")),
)


class GroupedTicketForm:
    def __init__(self, root: tk.Tk) -> None:
        self.name_text = tk.StringVar()
        self.email_text = tk.StringVar()
        self.priority_text = tk.StringVar(value="normal")
        self.note_text = tk.StringVar()

        root.title("Grouped Ticket Form")
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)

        main = ttk.Frame(root, padding=16)
        main.grid(row=0, column=0, sticky="nsew")
        main.columnconfigure(0, weight=1)

        contact = ttk.LabelFrame(main, text="Contact Details", padding=12)
        contact.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        contact.columnconfigure(1, weight=1)

        ttk.Label(contact, text="Name").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(contact, textvariable=self.name_text).grid(row=0, column=1, sticky="ew", pady=4)

        ttk.Label(contact, text="Email").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(contact, textvariable=self.email_text).grid(row=1, column=1, sticky="ew", pady=4)

        ticket = ttk.LabelFrame(main, text="Ticket Details", padding=12)
        ticket.grid(row=1, column=0, sticky="ew")
        ticket.columnconfigure(1, weight=1)

        ttk.Label(ticket, text="Priority").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Combobox(
            ticket,
            textvariable=self.priority_text,
            values=("low", "normal", "high"),
            state="readonly",
            width=12,
        ).grid(row=0, column=1, sticky="w", pady=4)

        ttk.Label(ticket, text="Note").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=4)
        ttk.Entry(ticket, textvariable=self.note_text).grid(row=1, column=1, sticky="ew", pady=4)


def print_layout_plan() -> None:
    for group, fields in FIELD_PLAN:
        print(group + ":")
        for field in fields:
            print(f"  - {field}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true", help="open the grouped form")
    args = parser.parse_args()

    if not args.show:
        print_layout_plan()
        return

    root = tk.Tk()
    GroupedTicketForm(root)
    root.mainloop()


if __name__ == "__main__":
    main()
```

## 🧪 Code Example: Check the Field Plan Without a Window

```python
import unittest


FIELD_PLAN = (
    ("Contact Details", ("Name", "Email")),
    ("Ticket Details", ("Priority", "Note")),
)


def flattened_fields() -> tuple[str, ...]:
    fields: list[str] = []
    for _group_name, group_fields in FIELD_PLAN:
        fields.extend(group_fields)
    return tuple(fields)


class LayoutPlanTests(unittest.TestCase):
    def test_expected_field_order(self) -> None:
        self.assertEqual(flattened_fields(), ("Name", "Email", "Priority", "Note"))

    def test_every_group_has_fields(self) -> None:
        for group_name, fields in FIELD_PLAN:
            self.assertTrue(group_name)
            self.assertGreaterEqual(len(fields), 1)


if __name__ == "__main__":
    unittest.main()
```

## ⚠️ Common Mistakes

| Mistake | Result | Better Habit |
|---|---|---|
| Mixing `pack()` and `grid()` inside the same parent | Layout becomes confusing | Use one geometry manager per container |
| Placing labels far from inputs | Users mismatch fields | Keep labels beside their entries |
| Ignoring resizing | Inputs stay cramped | Configure columns and use `sticky="ew"` |
| Adding too many groups | Form feels fragmented | Group only when it clarifies |
| Thinking visual polish replaces structure | Pretty forms can still be hard to use | Start with field order and labels |

## 💡 Reminder

Layout should make the next correct action obvious.

## 🧼 Clean-Code Lens

- Use frames to create clear ownership boundaries.
- Give each group a short, meaningful title.
- Configure stretching on the parent and the relevant input column.
- Keep row numbers consistent and readable.
- Treat field order as part of the app design.

## 🧪 Practice Tasks

1. Add a third group called `Assignment` with `Owner` and `Due Date` fields.
2. Update the field-plan test to include the new fields.
3. Add padding to reduce crowding between groups.
4. Decide whether `Priority` should stretch like an email field and explain why.
5. Write one rule for when to use a `LabelFrame` instead of a plain `Frame`.

## ✅ Knowledge Check

1. Why is `grid()` useful for forms?
2. What does `sticky="ew"` do for an entry widget?
3. Why should labels stay close to inputs?
4. Why should keyboard field order match visual order?
5. What is risky about mixing layout managers in the same parent?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: tuple group, LabelFrame, two rows
END

TASK 2
BEGIN
  CONSIDER: flattened order, expected tuple
END

TASK 3
BEGIN
  CONSIDER: pady, padx, frame padding
END

TASK 4
BEGIN
  CONSIDER: short fixed choice versus variable text input
END

TASK 5
BEGIN
  CONSIDER: visible section title, related fields, reduced confusion
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: rows and columns, horizontal stretch, field association, predictable navigation, one manager per container
END
```

## 🔗 Resources

- [Python 3.14 `tkinter` documentation: the packer and geometry concepts](https://docs.python.org/3.14/library/tkinter.html#the-packer)
- [Python 3.14 `tkinter.ttk` documentation](https://docs.python.org/3.14/library/tkinter.ttk.html)
- [TkDocs: Grid geometry manager](https://tkdocs.com/tutorial/grid.html)
- [TkDocs: Widget roundup](https://tkdocs.com/tutorial/widgets.html)

## 🧭 Takeaways

- Layout is part of correctness and usability.
- `grid()` is a strong fit for label-and-entry forms.
- Frames keep complex forms understandable.
- Resizing rules should be intentional.
- Field order matters for both speed and accessibility.
