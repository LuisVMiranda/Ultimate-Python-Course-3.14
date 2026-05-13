# 01 - Desktop Apps, Windows, Widgets, and Event Loops

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what makes a desktop GUI program different from a command-line program.
- Identify the roles of a window, widget, callback, and event loop.
- Run a tiny Tkinter health check.
- Describe why GUI examples should keep business logic separate from screen code.
- Recognize why this course launches desktop windows only when explicitly requested.

## 🧠 Layman Explanation

A command-line program is like a conversation where the computer waits for you to type a command, answers, and often exits. A desktop app is more like a control panel that stays open. You click buttons, type in boxes, resize windows, and expect the app to respond immediately.

Tkinter is Python's built-in bridge to Tk, a desktop UI toolkit. It gives Python objects for common screen pieces: windows, labels, buttons, text inputs, and layout containers.

> Mental model: a GUI app is a living room with controls in it, and the event loop is the person watching for what the user does next.

## 🌍 Why This Matters

Many professional Python tools are not public web apps. Teams build local utilities for laboratories, finance operations, QA workflows, warehouse stations, customer-support desks, data review, internal automation, and hardware-adjacent tools. A small desktop app can be the difference between a risky manual spreadsheet process and a repeatable workflow.

Desktop work also teaches a discipline that matters everywhere: keep the screen layer thin. The code that calculates, validates, saves, or decides should be testable even when no window is open.

## 📚 Core Vocabulary

| Term | Layman Meaning | Professional Meaning |
|---|---|---|
| Window | The app box on screen | A top-level container controlled by the operating system |
| Widget | A visible control | A UI object such as a button, label, entry, frame, or checkbox |
| Event | Something happened | A user or system action such as a click, key press, resize, or timer |
| Callback | Code called later | A function connected to an event or command |
| Event loop | The app's watcher | The loop that receives events and dispatches callbacks |
| Layout manager | The arranger | Code that positions widgets inside a window or frame |

## 💻 First Tkinter Health Check

Tkinter is part of the standard Python distribution on many systems, but it can be missing from some custom or minimal installations. The official documentation recommends a command-line check that opens a small test window:

```powershell
python -m tkinter
```

If a small demonstration window opens, Tkinter is installed. If it fails, the issue is usually your Python distribution or operating-system package, not your course code.

For automated checks, you can verify the module import without opening a window:

```python
import tkinter

print("Tkinter module imported.")
print("Tk version:", tkinter.TkVersion)
```

## 🧪 A Default-Safe First Example

The code below keeps GUI launch behind `--show`. Running the file normally prints a safe explanation. Running with `--show` opens the desktop window.

```python
import argparse
import tkinter as tk
from tkinter import ttk


def build_window() -> tk.Tk:
    root = tk.Tk()
    root.title("First Desktop Window")

    frame = ttk.Frame(root, padding=16)
    frame.grid(row=0, column=0, sticky="nsew")

    message = ttk.Label(
        frame,
        text="Hello from a Python 3.14 desktop app!",
    )
    message.grid(row=0, column=0, padx=8, pady=8)

    close_button = ttk.Button(frame, text="Close", command=root.destroy)
    close_button.grid(row=1, column=0, padx=8, pady=8)

    return root


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true", help="open the GUI window")
    args = parser.parse_args()

    if not args.show:
        print("GUI launch skipped. Run with --show to open the window.")
        return

    root = build_window()
    root.mainloop()


if __name__ == "__main__":
    main()
```

## 🧩 How The Example Works

| Line or Idea | What It Does | Why It Matters |
|---|---|---|
| `tk.Tk()` | Creates the main application window | Every Tkinter desktop app needs a root window |
| `ttk.Frame(...)` | Creates a themed container | Frames keep layout organized |
| `ttk.Label(...)` | Displays text | Labels explain what the user sees |
| `ttk.Button(..., command=...)` | Runs a callback when clicked | Buttons connect the screen to behavior |
| `grid(...)` | Places widgets in rows and columns | Layout is explicit, not accidental |
| `mainloop()` | Starts the event loop | The app stays alive and responds to events |

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Putting all code directly at file top level | Importing the file may open windows unexpectedly | Put startup code in `main()` |
| Calling `mainloop()` in tests | Tests may hang waiting for a user | Test pure logic separately |
| Mixing calculation and widget setup | Bugs become hard to isolate | Keep business functions outside the UI class |
| Creating many root windows | Tkinter apps become confusing | Create one `Tk()` root, then child widgets |
| Blocking the event loop | The interface freezes | Keep callbacks short and schedule long work carefully |

## 💡 Reminder

Opening a window is a side effect. Keep it intentional, just like writing a file or calling a network service.

## 🧼 Clean-Code Lens

- Put GUI launch behind `if __name__ == "__main__":`.
- Use one root window for the application.
- Name callbacks after user actions, such as `handle_close` or `convert_temperature`.
- Keep calculation functions outside the widget-building code.
- Prefer `ttk` widgets for a modern native look when possible.

## 🧪 Practice Tasks

1. Create `first_window.py` with a title, one label, and one close button.
2. Add a `--show` flag so the program does not open a window by default.
3. Change the label text to describe a useful internal desktop tool you might build later.
4. Write a short note explaining what `mainloop()` does in your own words.

## ✅ Knowledge Check

1. What is the difference between a command-line program and a desktop GUI program?
2. What does a widget represent?
3. Why does a Tkinter program need an event loop?
4. Why should tests avoid calling `mainloop()`?
5. Why is `ttk` usually preferred for beginner desktop apps in this course?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: Tk root, ttk.Frame, ttk.Label, ttk.Button, root.destroy
END

TASK 2
BEGIN
  CONSIDER: argparse, --show, default-safe startup
END

TASK 3
BEGIN
  CONSIDER: real workplace utility, clear label, user purpose
END

TASK 4
BEGIN
  CONSIDER: event loop, waits for user actions, dispatches callbacks
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: stays open, visual controls, event watcher, avoid hanging tests, themed widgets
END
```

## 🔗 Resources

- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [Python 3.14 `tkinter.ttk` documentation](https://docs.python.org/3.14/library/tkinter.ttk.html)
- [TkDocs: Tk Concepts](https://tkdocs.com/tutorial/concepts.html)

## 🧭 Takeaways

- Desktop apps stay open and respond to events.
- Tkinter is Python's built-in interface to Tk.
- Widgets are objects that represent screen controls.
- `mainloop()` starts the event loop.
- Professional GUI code keeps screen side effects separate from testable logic.
