# Month 08: Accessibility and Keyboard Workflows

## 🎯 Month Goal

By the end of this month, learners should be able to design desktop forms that remain useful when a person relies on keyboard navigation, clear labels, readable status messages, and predictable validation. They will learn accessibility as a practical engineering habit: make the main workflow understandable, reachable, reversible, and testable before adding visual polish.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Accessibility mental models | Explain why keyboard-first workflows help many users and improve app quality. |
| 2 | Focus, labels, and form structure | Build forms with predictable tab order, clear labels, and grouped fields. |
| 3 | Commands and validation feedback | Route keyboard shortcuts to named commands and show actionable messages. |
| 4 | Tests and capstone | Build and verify an accessible form app without opening a GUI during tests. |

## 📚 Lessons

1. `01-accessibility-and-keyboard-first-thinking.md`
2. `02-focus-order-labels-and-form-structure.md`
3. `03-keyboard-shortcuts-and-command-routing.md`
4. `04-validation-feedback-and-assistive-text.md`
5. `05-testing-accessible-form-logic.md`
6. `06-accessible-form-app-capstone.md`

## 🧪 Capstone

Build an **accessible form app** that can:

- Capture fictional support intake details.
- Validate required fields without losing typed data.
- Move focus to the first field that needs attention.
- Offer keyboard shortcuts for save, clear, and quit.
- Keep status messages concise and user-safe.
- Test form state and validation without opening a window.
- Run a deterministic demo by default.
- Launch the Tkinter interface only with an explicit `--show` flag.

## 🧼 Quality Gates

- The learner can explain accessibility in practical desktop terms.
- The learner can design a predictable focus order.
- The learner can connect labels, fields, commands, and status text clearly.
- The learner can avoid mouse-only workflows for common actions.
- The learner can validate local form input without exposing private details.
- The learner can test form behavior outside the GUI layer.

## 🔗 Core References

- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [Python 3.14 `tkinter.ttk` documentation](https://docs.python.org/3.14/library/tkinter.ttk.html)
- [Python 3.14 Tkinter dialogs documentation](https://docs.python.org/3.14/library/dialog.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [TkDocs: Event loop](https://tkdocs.com/tutorial/eventloop.html)
