# 04 - Layout, Frames, Grid, and Resizing

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why layout is a design decision, not decoration.
- Use frames to group related controls.
- Use `grid()` with rows, columns, padding, and sticky directions.
- Configure resizing behavior for a beginner desktop app.
- Avoid layout choices that make interfaces fragile.

## 🧠 Layman Explanation

Layout is how you arrange controls so a user understands what to do. A messy layout is like a form where labels, boxes, and buttons are scattered randomly. The code may technically work, but the user has to fight the interface.

Tkinter's `grid()` layout manager places widgets in rows and columns. Frames let you create smaller layout areas inside a larger window.

> Mental model: a frame is a tray, `grid()` is the tray organizer, and padding is the breathing room between tools.

## 🌍 Why This Matters

Many desktop tools are used repeatedly by the same people. A clear layout saves time, reduces entry mistakes, and makes the tool easier to train on. In professional settings, a small layout issue can create real workflow friction: a hidden error message, a button too far from the input it affects, or a window that breaks when resized.

Good layout is also maintainability. When related widgets live in frames, you can change one area without rewriting the whole window.

## 📚 Concept Walkthrough

| Layout Idea | Meaning | Practical Use |
|---|---|---|
| Frame | Container for related widgets | Put converter controls together |
| Row and column | Grid position | Place label above input |
| Padding | Space around widgets | Avoid cramped controls |
| Sticky | How a widget fills its grid cell | Let an input stretch horizontally |
| Weight | How extra space is distributed | Make the main column resize |

## 💻 A Layout Plan As Data

Before writing GUI code, describe the screen in plain data. This helps you think before you drag controls around mentally.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class FieldSpec:
    label: str
    example: str
    row: int


def converter_fields() -> list[FieldSpec]:
    return [
        FieldSpec("Celsius", "21.5", 0),
        FieldSpec("Result", "70.7 F", 1),
    ]


def demo() -> None:
    for field in converter_fields():
        print(f"row={field.row}: {field.label} example={field.example}")


if __name__ == "__main__":
    demo()
```

## 🪟 Building A Resizable Form

```python
import argparse
import tkinter as tk
from tkinter import ttk


class ConverterLayoutApp:
    def __init__(self, root: tk.Tk) -> None:
        self.input_text = tk.StringVar()
        self.result_text = tk.StringVar(value="Result appears here.")

        root.title("Layout Practice")
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)

        main = ttk.Frame(root, padding=16)
        main.grid(row=0, column=0, sticky="nsew")
        main.columnconfigure(1, weight=1)

        ttk.Label(main, text="Temperature Converter").grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w",
            pady=(0, 12),
        )

        ttk.Label(main, text="Celsius").grid(row=1, column=0, sticky="w", padx=(0, 8))
        ttk.Entry(main, textvariable=self.input_text).grid(row=1, column=1, sticky="ew")

        ttk.Button(main, text="Convert", command=self.handle_convert).grid(
            row=2,
            column=1,
            sticky="e",
            pady=8,
        )

        ttk.Label(main, textvariable=self.result_text).grid(
            row=3,
            column=0,
            columnspan=2,
            sticky="w",
        )

    def handle_convert(self) -> None:
        self.result_text.set("Layout works; conversion comes from lesson 03.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true")
    args = parser.parse_args()

    if not args.show:
        print("Layout example is ready. Run with --show to inspect it.")
        return

    root = tk.Tk()
    ConverterLayoutApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
```

## 🧩 Reading The Layout

| Code Pattern | What It Means | Beginner Tip |
|---|---|---|
| `root.columnconfigure(0, weight=1)` | Column 0 receives extra width | Configure the parent that owns the grid |
| `main.grid(..., sticky="nsew")` | Frame fills its available cell | Use all four directions for main containers |
| `main.columnconfigure(1, weight=1)` | Input column stretches | Usually the entry field should stretch, not the label |
| `padx=(0, 8)` | Space only to the right | Use tuple padding for precise spacing |
| `columnspan=2` | Widget crosses two columns | Useful for titles and feedback text |

## ⚠️ Common Mistakes

| Mistake | Result | Fix |
|---|---|---|
| Mixing `pack()` and `grid()` in the same parent | Runtime layout errors or confusing behavior | Use one manager per container |
| Forgetting `sticky` | Widgets may float awkwardly | Decide how each widget should fill its cell |
| Giving every column weight | Labels stretch strangely | Usually only content columns need weight |
| No padding | UI feels cramped | Add padding to frames and important gaps |
| One giant frame for everything | Hard to change later | Group related sections in frames |

## 💡 Reminder

Layout code is part of the product. Users judge desktop tools by whether controls are clear, aligned, and predictable.

## 🧼 Clean-Code Lens

- Use frames to separate sections.
- Keep layout rows in a readable order.
- Prefer `grid()` for forms because labels and inputs naturally align in rows.
- Configure resizing intentionally.
- Do not hide important feedback in a tiny corner of the window.

## 🧪 Practice Tasks

1. Add a second input row for Fahrenheit.
2. Make the input column stretch when the window grows.
3. Add a separate frame for action buttons.
4. Write a layout checklist for a user reviewing the screen.

## ✅ Knowledge Check

1. What does a frame do?
2. Why is `grid()` useful for forms?
3. What does `sticky="ew"` usually mean?
4. Why should only selected rows or columns receive weight?
5. Why should you avoid mixing `pack()` and `grid()` in the same parent?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: label, entry, row number, StringVar
END

TASK 2
BEGIN
  CONSIDER: parent columnconfigure, weight, sticky ew
END

TASK 3
BEGIN
  CONSIDER: buttons frame, grid inside frame, one layout manager per parent
END

TASK 4
BEGIN
  CONSIDER: alignment, spacing, labels, feedback, resize behavior
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: container, row-column alignment, horizontal fill, controlled resizing, layout manager boundary
END
```

## 🔗 Resources

- [Python 3.14 `tkinter` documentation: the packer and geometry concepts](https://docs.python.org/3.14/library/tkinter.html#the-packer)
- [Python 3.14 `tkinter.ttk` documentation](https://docs.python.org/3.14/library/tkinter.ttk.html)
- [TkDocs: Grid geometry manager](https://tkdocs.com/tutorial/grid.html)

## 🧭 Takeaways

- Layout affects usability, not just appearance.
- Frames keep related controls grouped.
- `grid()` works well for form-like desktop tools.
- Resizing behavior must be configured on the right parent.
- Clear layout makes future features easier to add.
