# 02 - Buttons, Commands, and Testable State

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain how a button command connects a click to Python code.
- Separate application state from widget code.
- Build a small click-counter model.
- Test button-adjacent behavior without opening a GUI.
- Avoid common callback mistakes.

## 🧠 Layman Explanation

A button is not magic. It is a visible control with a function attached to it. When the user clicks the button, Tkinter calls that function. The function is called a callback because you hand it to Tkinter now, and Tkinter calls it back later.

The important beginner mistake is putting all the real behavior inside the button itself. A better design is to keep the counter rules in a normal Python class, then let the button call that class.

> Mental model: the button is the doorbell; the callback is the person who answers; the model is the memory of what happened.

## 🌍 Why This Matters

Professional desktop tools often start as "just one button." Then the button needs validation, logging, undo, permissions, reports, or tests. If the first version hides all behavior inside a GUI callback, the tool becomes painful to maintain.

A testable state object lets you prove behavior before wiring it to the screen. This is the same habit used in web apps, command-line tools, games, data apps, and automation scripts.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| State | Data the app remembers | The current click count |
| Command callback | Function run by a button | Increase count when clicked |
| Pure method | Method with predictable result | `increment()` returns the next count |
| UI refresh | Updating widgets after state changes | Change the label text |
| Reset action | A command that returns state to a baseline | Set click count back to zero |

## 💻 Testable Counter Model

This part does not know Tkinter exists. That is deliberate.

```python
from dataclasses import dataclass


@dataclass
class Counter:
    count: int = 0

    def increment(self) -> int:
        self.count += 1
        return self.count

    def reset(self) -> int:
        self.count = 0
        return self.count

    def label_text(self) -> str:
        click_word = "click" if self.count == 1 else "clicks"
        return f"{self.count} {click_word}"


def demo() -> None:
    counter = Counter()
    counter.increment()
    counter.increment()
    print(counter.label_text())
    counter.reset()
    print(counter.label_text())


if __name__ == "__main__":
    demo()
```

## 🧪 Testing The Behavior

```python
import unittest
from dataclasses import dataclass


@dataclass
class Counter:
    count: int = 0

    def increment(self) -> int:
        self.count += 1
        return self.count

    def reset(self) -> int:
        self.count = 0
        return self.count

    def label_text(self) -> str:
        click_word = "click" if self.count == 1 else "clicks"
        return f"{self.count} {click_word}"


class CounterTests(unittest.TestCase):
    def test_increment_tracks_clicks(self) -> None:
        counter = Counter()

        self.assertEqual(counter.increment(), 1)
        self.assertEqual(counter.increment(), 2)
        self.assertEqual(counter.label_text(), "2 clicks")

    def test_reset_returns_to_zero(self) -> None:
        counter = Counter(5)

        self.assertEqual(counter.reset(), 0)
        self.assertEqual(counter.label_text(), "0 clicks")


if __name__ == "__main__":
    unittest.main()
```

## 🪟 Wiring The Model To A Button

This file can be verified without a window by default. Use `--show` only when you want to open the GUI.

```python
import argparse
import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk


@dataclass
class Counter:
    count: int = 0

    def increment(self) -> int:
        self.count += 1
        return self.count

    def reset(self) -> int:
        self.count = 0
        return self.count

    def label_text(self) -> str:
        click_word = "click" if self.count == 1 else "clicks"
        return f"{self.count} {click_word}"


class CounterApp:
    def __init__(self, root: tk.Tk, counter: Counter) -> None:
        self.root = root
        self.counter = counter
        self.count_text = tk.StringVar(value=self.counter.label_text())

        root.title("Click Counter")
        frame = ttk.Frame(root, padding=16)
        frame.grid(row=0, column=0, sticky="nsew")

        ttk.Label(frame, textvariable=self.count_text).grid(row=0, column=0, columnspan=2)
        ttk.Button(frame, text="Click", command=self.handle_click).grid(row=1, column=0)
        ttk.Button(frame, text="Reset", command=self.handle_reset).grid(row=1, column=1)

    def refresh(self) -> None:
        self.count_text.set(self.counter.label_text())

    def handle_click(self) -> None:
        self.counter.increment()
        self.refresh()

    def handle_reset(self) -> None:
        self.counter.reset()
        self.refresh()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true")
    args = parser.parse_args()

    if not args.show:
        counter = Counter()
        counter.increment()
        print(counter.label_text())
        return

    root = tk.Tk()
    CounterApp(root, Counter())
    root.mainloop()


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

| Mistake | Result | Fix |
|---|---|---|
| `command=handle_click()` | Runs immediately while building the button | Pass the function object: `command=handle_click` |
| Storing all state in label text | Hard to test and parse | Store state in a model, display it in a label |
| Making callbacks huge | Hard to debug and freezes UI more easily | Keep callbacks short |
| Repeating refresh code everywhere | Inconsistent labels | Use one `refresh()` helper |
| Testing only by clicking manually | Bugs return quietly | Add tests for the state object |

## 💡 Reminder

Buttons should trigger behavior, not own all behavior.

## 🧼 Clean-Code Lens

- Keep a small model class for state.
- Name callbacks with verbs: `handle_click`, `handle_reset`, `refresh`.
- Avoid reading numeric state back out of label strings.
- Keep UI code responsible for display, not business rules.
- Write tests for the model before worrying about visual polish.

## 🧪 Practice Tasks

1. Add a `decrement()` method that never lets the count go below zero.
2. Add a test for the zero-boundary behavior.
3. Add a "Subtract" button that calls `decrement()` and refreshes the label.
4. Write a note explaining why `command=self.handle_click` is different from `command=self.handle_click()`.

## ✅ Knowledge Check

1. What is a callback?
2. Why should the counter state live outside the label widget?
3. What does `StringVar` help with?
4. Why is a small `refresh()` method useful?
5. What part of the example can be tested without opening a GUI?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: if count greater than zero, subtract one, return count
END

TASK 2
BEGIN
  CONSIDER: Counter(0), decrement, expected zero
END

TASK 3
BEGIN
  CONSIDER: ttk.Button, command callback, refresh label
END

TASK 4
BEGIN
  CONSIDER: function reference vs immediate call
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: later-called function, model state, Tk variable, single display update, Counter class
END
```

## 🔗 Resources

- [Python 3.14 `tkinter` documentation: important Tk concepts](https://docs.python.org/3.14/library/tkinter.html#important-tk-concepts)
- [Python 3.14 `tkinter.ttk` documentation](https://docs.python.org/3.14/library/tkinter.ttk.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- A button command points to a callback function.
- State should be testable without the GUI.
- `StringVar` can connect application state to display text.
- GUI callbacks should stay short.
- Manual clicking is not a replacement for tests.
