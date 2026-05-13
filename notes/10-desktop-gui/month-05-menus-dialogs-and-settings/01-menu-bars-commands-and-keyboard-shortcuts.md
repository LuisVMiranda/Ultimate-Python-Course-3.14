# 01 - Menu Bars, Commands, and Keyboard Shortcuts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a menu bar does in a desktop application.
- Represent menu actions as named commands.
- Keep command logic testable before connecting it to Tkinter widgets.
- Describe how keyboard shortcuts support faster workflows.
- Avoid putting business logic directly inside menu construction code.

## 🧠 Layman Explanation

A menu bar is the shelf at the top of a desktop app where users expect to find actions like File, Edit, View, Tools, Settings, and Help. It is not the app's brain. It is a visible list of doors into the app's behavior.

The professional habit is to name the behavior first, then connect the menu item to that behavior. This keeps the same action available from a menu, button, keyboard shortcut, or test.

> Mental model: a menu item should point to a command; it should not become the command's whole home.

## 🌍 Why This Matters

Internal tools often begin as a few buttons, then grow into larger desktop utilities. Once the app has open, save, export, preferences, and help actions, buttons alone become noisy. Menus give users a familiar structure.

Menus also support job-market expectations: predictable File commands, clear Settings access, keyboard shortcuts for repeated work, and code that is maintainable when the tool grows.

## 📚 Concept Walkthrough

| Idea | Meaning | Practical Use |
|---|---|---|
| Menu bar | Top-level command area | File, Edit, Tools, Help |
| Command | Named app action | `open_file`, `save_file`, `show_settings` |
| Accelerator | Shortcut label shown in the menu | `Ctrl+S` beside Save |
| Binding | Keyboard event connected to a callback | `<Control-s>` calls save |
| Command router | Small object that maps names to functions | Tests can call commands without GUI widgets |

## 💻 Code Example

Save this as `menu_command_router.py`.

```python
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class AppCommand:
    name: str
    label: str
    shortcut: str
    description: str


class CommandRouter:
    def __init__(self) -> None:
        self._commands: dict[str, Callable[[], str]] = {}

    def register(self, command: AppCommand, handler: Callable[[], str]) -> None:
        if command.name in self._commands:
            raise ValueError(f"Command already registered: {command.name}")
        self._commands[command.name] = handler

    def run(self, command_name: str) -> str:
        try:
            handler = self._commands[command_name]
        except KeyError as exc:
            raise ValueError(f"Unknown command: {command_name}") from exc
        return handler()


COMMANDS = [
    AppCommand("new", "New", "Ctrl+N", "Start a new document."),
    AppCommand("open", "Open...", "Ctrl+O", "Choose a local file."),
    AppCommand("save", "Save", "Ctrl+S", "Save current work."),
    AppCommand("settings", "Settings...", "Ctrl+,", "Open preferences."),
    AppCommand("quit", "Quit", "Ctrl+Q", "Close the app."),
]


def build_router() -> CommandRouter:
    router = CommandRouter()
    for command in COMMANDS:
        router.register(command, lambda label=command.label: f"Ran {label}")
    return router


def main() -> None:
    router = build_router()
    for command in COMMANDS:
        print(f"{command.label:12} {command.shortcut:8} -> {router.run(command.name)}")


if __name__ == "__main__":
    main()
```

This example does not open a window. It proves the command layer first. Later, Tkinter menus can call `router.run("save")`, and tests can do the same without needing a display.

## ⚠️ Common Mistakes

| Mistake | Risk | Better Habit |
|---|---|---|
| Writing all behavior inside `menu.add_command(...)` lambdas | Hard to test and reuse | Point each menu item to a named function |
| Showing shortcuts but not binding keys | Users see a promise that does nothing | Bind matching keyboard events |
| Hiding destructive actions in unclear labels | Users lose work | Use direct labels like Clear or Delete |
| Duplicating Save logic in a button and menu | Bugs drift between controls | Route both controls to one command |
| Treating menus as decoration | App becomes harder to operate | Use menus for real workflow structure |

## 💡 Reminder

Build the command vocabulary before building the menu. The menu should reveal the app's actions, not invent them.

## 🧼 Clean-Code Lens

- Keep each command small and named.
- Keep command registration separate from widget layout.
- Keep shortcuts consistent with menu labels.
- Keep tests focused on command behavior.
- Keep destructive commands easy to identify.

## 🧪 Practice Tasks

1. Add an `export` command with a `Ctrl+E` shortcut label.
2. Make `CommandRouter.register()` reject empty command names.
3. Add a test-style function that proves `run("missing")` raises `ValueError`.
4. Group the command metadata into File and Tools lists.
5. Explain which commands should appear in a File menu for a notes app.

## ✅ Knowledge Check

1. Why should a menu item call a named command?
2. What is the difference between an accelerator label and a keyboard binding?
3. Why is command routing useful before any GUI code exists?
4. What makes menu labels safer for destructive actions?
5. How can one command serve a menu item, button, and shortcut?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: AppCommand, COMMANDS list, unique name
END

TASK 2
BEGIN
  CONSIDER: strip name, ValueError before storing handler
END

TASK 3
BEGIN
  CONSIDER: try run, except ValueError, unknown command
END

TASK 4
BEGIN
  CONSIDER: FILE_COMMANDS, TOOL_COMMANDS, same AppCommand shape
END

TASK 5
BEGIN
  CONSIDER: New, Open, Save, Save As, Close, Quit
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: reuse, accelerator display, event binding, testable layer, clear destructive labels
END
```

## 🔗 Resources

- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [TkDocs: Menus](https://tkdocs.com/tutorial/menus.html)

## 🧭 Takeaways

- Menus organize application actions for users.
- Commands should be named and testable before they become menu callbacks.
- Keyboard shortcut labels need matching event bindings.
- A command router keeps menus, buttons, shortcuts, and tests aligned.
- The next lesson turns command results into user-facing dialog decisions.
