# Month 02: Forms, Validation, and Layout

## 🎯 Month Goal

By the end of this month, learners should be able to design a small desktop form, validate user-entered data, organize fields with clear layout choices, give useful feedback, and keep the business rules testable without opening a GUI window. The month ends with a local data entry utility that can run a demo, run tests, or open the Tkinter interface only when explicitly requested.

## 🗓️ Study Load

| Week | Focus | Outcome |
|---|---|---|
| 1 | Forms, records, labels, and user intent | Explain what a form collects and why every field needs a purpose. |
| 2 | Required fields, types, ranges, and helpful errors | Build validation functions that return clear feedback. |
| 3 | Layout groups, resizing, and keyboard-friendly structure | Organize fields into readable, maintainable screens. |
| 4 | Submit, reset, tests, and capstone polish | Ship a small data entry utility with testable rules and explicit GUI launch. |

## 📚 Lessons

1. `01-forms-records-and-user-intent.md`
2. `02-required-fields-types-and-helpful-errors.md`
3. `03-layout-groups-labels-and-tab-order.md`
4. `04-submit-reset-and-feedback-workflows.md`
5. `05-testing-form-validation-without-a-window.md`
6. `06-data-entry-utility-capstone.md`

## 🧪 Capstone

Build a **data entry utility** that can:

- Collect a contact name, email, ticket priority, and short note.
- Validate required fields before accepting a record.
- Normalize safe text values.
- Return specific errors instead of vague "invalid" messages.
- Reset the form deliberately.
- Run deterministic tests without opening a window.
- Launch the GUI only with an explicit flag such as `--show`.

## 🧼 Quality Gates

- The learner can separate form structure from validation rules.
- The learner can explain why every field needs a label, purpose, and error message.
- The learner can write validation tests for normal input and edge cases.
- The learner can use `grid()` and frames to build readable layouts.
- The learner can keep callbacks short and avoid blocking the event loop.
- The learner can keep local examples privacy-aware and avoid collecting unnecessary personal data.

## 🔗 Core References

- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [Python 3.14 `tkinter.ttk` documentation](https://docs.python.org/3.14/library/tkinter.ttk.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [TkDocs: Grid geometry manager](https://tkdocs.com/tutorial/grid.html)
