# Month 01: GUI Mental Models and Event Loops

## 🎯 Month Goal

By the end of this month, learners should understand how desktop applications differ from command-line programs, how Tkinter windows are structured, how event loops respond to user actions, and how to keep beginner GUI code testable. The month ends with a small click counter and unit converter that can run as a desktop window when explicitly launched, while keeping the core logic easy to test without opening a window.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | GUI mental models, Tkinter setup, widgets, and event loops | Explain windows, widgets, callbacks, and `mainloop()`. |
| 2 | Buttons, commands, variables, and application state | Build a testable click-counter model behind a GUI. |
| 3 | Inputs, validation, conversion logic, and user feedback | Build a small converter with safe error messages. |
| 4 | Layout, responsiveness, testing, and capstone polish | Ship a beginner desktop tool with tests and a launch flag. |

## 📚 Lessons

1. `01-desktop-apps-windows-widgets-and-event-loops.md`
2. `02-buttons-commands-and-testable-state.md`
3. `03-inputs-validation-and-conversion-logic.md`
4. `04-layout-frames-grid-and-resizing.md`
5. `05-user-feedback-errors-and-responsive-habits.md`
6. `06-click-counter-and-converter-capstone.md`

## 🧪 Capstone

Build a **click counter and temperature converter** that can:

- Count button clicks.
- Reset the count.
- Convert Celsius to Fahrenheit.
- Show validation feedback for invalid input.
- Keep calculation logic separate from UI code.
- Run tests without opening a desktop window.
- Launch the GUI only when the learner passes an explicit flag such as `--show`.

## 🧼 Quality Gates

- The learner can explain what a window, widget, callback, event loop, and layout manager do.
- The learner can separate pure calculation/state logic from Tkinter code.
- The learner can avoid freezing the interface with long blocking work.
- The learner can write deterministic tests for GUI-adjacent logic.
- The learner can use official Python and Tkinter documentation as the first reference.

## 🔗 Core References

- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [Python 3.14 `tkinter.ttk` documentation](https://docs.python.org/3.14/library/tkinter.ttk.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [TkDocs: Tkinter tutorial](https://tkdocs.com/tutorial/)
