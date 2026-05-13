# Month 07: Error Handling and User Feedback

## 🎯 Month Goal

By the end of this month, learners should be able to design desktop apps that fail clearly, recover safely, and explain problems to users without exposing private technical details. They will classify errors, validate local file choices, handle corrupted data, show useful feedback, test recovery logic, and build a resilient file tool that can run a demo, run tests, or open the GUI only when explicitly requested.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Error mental models | Separate user mistakes, environment problems, and programmer bugs. |
| 2 | File boundaries | Validate local paths, suffixes, sizes, and permission failures before processing. |
| 3 | Recovery and feedback | Preserve user data, explain failures, and keep the interface trustworthy. |
| 4 | Tests and capstone | Build and verify a resilient local file tool. |

## 📚 Lessons

1. `01-desktop-error-mental-models.md`
2. `02-safe-file-choices-and-path-errors.md`
3. `03-recoverable-loading-saving-and-backups.md`
4. `04-status-messages-dialogs-and-user-trust.md`
5. `05-testing-error-and-recovery-logic.md`
6. `06-resilient-file-tool-capstone.md`

## 🧪 Capstone

Build a **resilient file tool** that can:

- Read fictional local text files.
- Reject unsafe or unsupported file choices.
- Create backup copies before writing cleaned output.
- Recover clearly from missing files, permission errors, and invalid text.
- Report user-safe status messages.
- Keep file logic testable without a real window.
- Run deterministic tests without opening a GUI.
- Launch the desktop app only with an explicit `--show` flag.

## 🧼 Quality Gates

- The learner can distinguish recoverable user-facing errors from programmer bugs.
- The learner can validate file paths before reading or writing.
- The learner can protect existing local data with backups or non-destructive outputs.
- The learner can show feedback that is specific, calm, and actionable.
- The learner can test error paths without depending on a GUI.
- The learner can keep private paths, raw tracebacks, and sensitive contents out of user-facing messages.

## 🔗 Core References

- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [Python 3.14 Tkinter dialogs documentation](https://docs.python.org/3.14/library/dialog.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 built-in exceptions documentation](https://docs.python.org/3.14/library/exceptions.html)
- [Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [TkDocs: Event loop](https://tkdocs.com/tutorial/eventloop.html)
