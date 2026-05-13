# 01 - Accessibility and Keyboard-First Thinking

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain accessibility in everyday desktop-app language.
- Describe why keyboard navigation is not an optional extra.
- Identify mouse-only workflow problems.
- Design a small command list for a form app.
- Keep accessibility work practical, testable, and respectful.

## 🧠 Layman Explanation

Accessibility means the app is still usable when a person cannot, should not, or does not want to use it in the exact way the developer prefers. Keyboard-first design means the main work can be done with keys like `Tab`, `Enter`, `Escape`, and command shortcuts.

Think of it like building a store with both stairs and a ramp. The ramp helps wheelchair users, but it also helps delivery workers, parents with strollers, and anyone carrying heavy items. Keyboard workflows are similar: they help screen-reader users, power users, people with temporary injuries, and anyone filling forms all day.

> Mental model: an accessible desktop workflow keeps the main path reachable, visible, understandable, and reversible.

## 🌍 Why This Matters

Desktop tools often support repetitive workplace tasks: intake forms, lab records, inventory updates, service tickets, internal review tools, and local admin utilities. If the app requires precise mouse movement for every action, it becomes slow and excluding.

Accessibility also improves engineering quality. A form with named commands, clear validation, and predictable focus is easier to test than a form where every rule hides inside button callbacks.

## 📚 Concept Walkthrough

| Idea | Plain Meaning | Practical Use |
|---|---|---|
| Keyboard-first | Common tasks work without a mouse | Save with `Ctrl+S`, move fields with `Tab` |
| Focus | The widget receiving keyboard input | Put focus on the first invalid field |
| Command | A named action the user can trigger | `save_record`, `clear_form`, `quit_app` |
| Status message | Short feedback about what happened | "Name is required." |
| Reversible action | A step that does not trap the user | Clear asks or preserves easy recovery |

## 💻 Code Example: Command Names Before Widgets

This example does not open a window. It shows the planning layer that a GUI can use later.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class CommandSpec:
    name: str
    shortcut: str
    purpose: str


COMMANDS = [
    CommandSpec("save_record", "Ctrl+S", "Validate and save the current form."),
    CommandSpec("clear_form", "Ctrl+L", "Clear fields after confirmation."),
    CommandSpec("quit_app", "Ctrl+Q", "Close the application."),
]


def describe_commands(commands: list[CommandSpec]) -> list[str]:
    return [f"{command.shortcut}: {command.purpose}" for command in commands]


if __name__ == "__main__":
    for line in describe_commands(COMMANDS):
        print(line)
```

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Designing only for clicks | Slows repetitive work and blocks some users | Give every core action a keyboard path |
| Using vague button text | Users must guess what will happen | Use clear action names |
| Hiding validation in popups only | Feedback can be missed or disruptive | Use status text and focus movement |
| Clearing forms instantly | Users lose typed work | Confirm or make the rule explicit |
| Treating accessibility as decoration | Problems remain in the workflow | Design it into commands and state |

## 💡 Reminder

Accessibility starts with the workflow, not with a late checklist.

## 🧼 Clean-Code Lens

- Name commands before binding them to buttons or shortcuts.
- Keep validation separate from widget updates.
- Make status messages short and actionable.
- Avoid storing user input in global variables.
- Treat form content as private by default.

## 🧪 Practice Tasks

1. List three actions a support-intake form should expose by keyboard.
2. Write a one-sentence status message for a missing required field.
3. Identify one workflow in a desktop app that becomes painful without keyboard shortcuts.
4. Add a `preview_record` command to the code example.
5. Explain why command names are easier to test than anonymous callbacks.

## ✅ Knowledge Check

1. What does keyboard-first design mean?
2. Why does accessibility improve testability?
3. What is focus in a desktop interface?
4. Why should validation feedback be specific?
5. What is risky about mouse-only workflows?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: save, clear, quit, preview, submit
END

TASK 2
BEGIN
  CONSIDER: field name, required, next action
END

TASK 3
BEGIN
  CONSIDER: repeated forms, data entry, review queues
END

TASK 4
BEGIN
  CONSIDER: CommandSpec, shortcut, purpose
END

TASK 5
BEGIN
  CONSIDER: named function, direct call, predictable state
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: reachable actions, separated logic, active widget, actionable message, exclusion and slowness
END
```

## 🔗 Resources

- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [Python 3.14 `tkinter.ttk` documentation](https://docs.python.org/3.14/library/tkinter.ttk.html)
- [TkDocs: Event loop](https://tkdocs.com/tutorial/eventloop.html)

## 🧭 Takeaways

- Accessible workflows are practical engineering work.
- Keyboard access helps both accessibility and speed.
- Named commands make interfaces easier to reason about.
- Status messages should guide the next action.
- The main path should never require a mouse-only step.
