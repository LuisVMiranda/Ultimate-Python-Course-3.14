# 03 - Keyboard Shortcuts and Command Routing

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain keyboard shortcuts as routes to named commands.
- Bind common Tkinter shortcuts without putting all logic in the binding.
- Reuse the same command from a button, menu item, or key binding.
- Avoid shortcut conflicts in beginner desktop tools.
- Keep command routing testable.

## 🧠 Layman Explanation

A keyboard shortcut is a fast path to an action. The important part is not the key combination itself. The important part is that the key combination calls the same command the button calls.

If a "Save" button and `Ctrl+S` use different code paths, one path will eventually behave differently or break. A professional GUI routes both to the same named method.

> Mental model: shortcuts are alternate doors to the same room, not separate rooms.

## 🌍 Why This Matters

Desktop users expect common actions to be reachable quickly. Data-entry workers may save dozens of records per hour. Reviewers may clear, search, or move through forms repeatedly. Keyboard shortcuts reduce fatigue, but only when they are predictable and consistent.

## 📚 Concept Walkthrough

| Shortcut | Common Meaning | Beginner App Use |
|---|---|---|
| `Ctrl+S` | Save | Validate and store current form |
| `Ctrl+L` | Clear or focus location in some apps | Clear a local form when documented |
| `Escape` | Cancel or close temporary state | Clear status or leave a dialog |
| `Tab` | Move focus | Visit fields in order |
| `Shift+Tab` | Move focus backward | Correct prior field |

## 💻 Code Example: Testable Command Router

```python
from dataclasses import dataclass


@dataclass
class FormState:
    saved: bool = False
    cleared: bool = False
    closed: bool = False
    status: str = "Ready."


class CommandRouter:
    def __init__(self, state: FormState) -> None:
        self.state = state

    def save_record(self) -> None:
        self.state.saved = True
        self.state.status = "Record saved."

    def clear_form(self) -> None:
        self.state.cleared = True
        self.state.status = "Form cleared."

    def quit_app(self) -> None:
        self.state.closed = True
        self.state.status = "Closing."

    def run(self, command_name: str) -> None:
        commands = {
            "save_record": self.save_record,
            "clear_form": self.clear_form,
            "quit_app": self.quit_app,
        }
        command = commands.get(command_name)
        if command is None:
            raise ValueError(f"Unknown command: {command_name}")
        command()


if __name__ == "__main__":
    state = FormState()
    router = CommandRouter(state)
    router.run("save_record")
    print(state.status)
```

## 💻 Code Example: Binding Keys to Existing Methods

This snippet belongs inside a Tkinter app class after methods such as `save_record` exist.

```python
def bind_shortcuts(root, app) -> None:
    root.bind_all("<Control-s>", lambda event: app.save_record())
    root.bind_all("<Control-l>", lambda event: app.clear_form())
    root.bind_all("<Escape>", lambda event: app.clear_status())
```

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Duplicating save logic in a key binding | Button and shortcut drift apart | Call the same command method |
| Choosing surprising shortcuts | Users trigger actions accidentally | Prefer common meanings |
| Binding destructive actions silently | Data can disappear | Confirm or make clear reversible behavior |
| Ignoring focus | Shortcut may steal normal typing behavior | Keep shortcuts global only when appropriate |
| Hiding shortcuts from tests | Behavior becomes manual-only | Test command methods directly |

## 💡 Reminder

Design the command first, then attach buttons, menu items, and shortcuts to it.

## 🧼 Clean-Code Lens

- Keep command methods short.
- Let key bindings call existing methods.
- Avoid anonymous logic inside `lambda` bodies.
- Use safe names like `save_record`, not vague names like `do_it`.
- Test command effects through state changes.

## 🧪 Practice Tasks

1. Add a `preview_record` command to the router.
2. Add a safe status message for an unknown command.
3. Explain when `Escape` should clear status instead of closing the app.
4. Write a keyboard shortcut plan for a small notes app.
5. Identify one shortcut that would be risky for a destructive action.

## ✅ Knowledge Check

1. Why should a button and shortcut call the same command?
2. What does command routing make easier to test?
3. Why are surprising shortcuts a problem?
4. What is a risk of putting logic directly inside a binding lambda?
5. Why should destructive shortcut actions be treated carefully?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: method, command map, state.status
END

TASK 2
BEGIN
  CONSIDER: ValueError boundary, user-safe wording
END

TASK 3
BEGIN
  CONSIDER: temporary message, no unsaved data loss
END

TASK 4
BEGIN
  CONSIDER: save, new, search, close, common shortcuts
END

TASK 5
BEGIN
  CONSIDER: delete, clear all, submit irreversible
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: consistency, direct method calls, user expectations, duplicated behavior, data loss
END
```

## 🔗 Resources

- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [Python 3.14 `tkinter.ttk` documentation](https://docs.python.org/3.14/library/tkinter.ttk.html)
- [TkDocs: Event loop](https://tkdocs.com/tutorial/eventloop.html)

## 🧭 Takeaways

- Shortcuts should route to named commands.
- Buttons, menus, and key bindings should share behavior.
- Shortcut choices should match user expectations.
- Destructive actions need extra care.
- Command routing keeps GUI code easier to test.
