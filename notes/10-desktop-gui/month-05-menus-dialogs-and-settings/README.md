# Month 05: Menus, Dialogs, and Settings

## 🎯 Month Goal

By the end of this month, learners should be able to turn a simple desktop window into a more complete tool with menus, keyboard-friendly commands, file dialogs, confirmation dialogs, and local JSON settings. The month ends with a configurable text utility that can run a demo, run deterministic tests, or open the Tkinter interface only when explicitly requested.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Menu commands and command routing | Organize application actions without burying logic inside widgets. |
| 2 | Dialogs and user decisions | Use prompts for important choices without hiding business rules in popups. |
| 3 | File dialogs and safe path choices | Let users choose local text files while validating paths and file size. |
| 4 | Settings, tests, and capstone | Persist preferences and verify the tool without opening a window. |

## 📚 Lessons

1. `01-menu-bars-commands-and-keyboard-shortcuts.md`
2. `02-message-dialogs-and-user-decisions.md`
3. `03-file-dialogs-and-safe-path-choices.md`
4. `04-json-settings-and-preferences.md`
5. `05-testing-menu-dialog-and-settings-logic.md`
6. `06-configurable-desktop-tool-capstone.md`

## 🧪 Capstone

Build a **configurable text desktop tool** that can:

- Route menu items to named command functions.
- Transform text with a selected action.
- Open and save local text files through dialogs only in GUI mode.
- Store preferences in a local JSON settings file.
- Confirm destructive actions such as clearing text.
- Run deterministic tests without opening a window.
- Launch the desktop app only with an explicit `--show` flag.

## 🧼 Quality Gates

- The learner can explain why menus should call named commands instead of containing all application logic.
- The learner can separate dialog results from policy decisions.
- The learner can validate user-selected file paths before reading or writing.
- The learner can store small preferences in JSON without using unsafe serialization.
- The learner can keep generated files in visible local folders for practice.
- The learner can keep tests window-free and deterministic.

## 🔗 Core References

- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [Python 3.14 Tkinter dialogs documentation](https://docs.python.org/3.14/library/dialog.html)
- [Python 3.14 `tkinter.messagebox` documentation](https://docs.python.org/3.14/library/tkinter.messagebox.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [TkDocs: Menus](https://tkdocs.com/tutorial/menus.html)
