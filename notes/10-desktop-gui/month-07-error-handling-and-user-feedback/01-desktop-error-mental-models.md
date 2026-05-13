# 01 - Desktop Error Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain desktop-app errors in everyday language.
- Separate user mistakes, environment problems, data problems, and programmer bugs.
- Create a small user-facing error type.
- Convert technical exceptions into safe messages.
- Decide which errors should be shown, logged, retried, or fixed in code.

## 🧠 Layman Explanation

A desktop app is like a helpful clerk at a service desk. Sometimes the user brings the wrong form. Sometimes the printer is offline. Sometimes the filing cabinet is locked. Sometimes the clerk made a mistake in the process.

Those are all "errors," but they should not be handled the same way. A professional app explains what the user can do, protects the user's work, and keeps programmer-only details out of normal messages.

> Mental model: an error message should help the next safe action, not dump the engine room onto the user.

## 🌍 Why This Matters

Internal tools often work with local files, settings, exports, and reports. Users will select missing files, move folders, cancel dialogs, lose permissions, or try data that the app does not support. If the app crashes or shows a raw traceback, users lose confidence.

Professional desktop software treats error handling as part of the workflow. The code should know which failures are expected and which failures mean the program itself needs repair.

## 📚 Concept Walkthrough

| Error Type | Plain Meaning | Desktop Response |
|---|---|---|
| User mistake | The user chose something unsupported | Explain the rule and allow another choice |
| Environment problem | The OS, permission, or file state blocked work | Say what failed and preserve data |
| Data problem | The file exists but content is invalid | Report the record or format issue safely |
| Programmer bug | The code made a wrong assumption | Fail loudly during tests and fix the code |
| Cancelled action | The user intentionally stopped | Treat it as normal, not as a scary error |

## 💻 Code Example: Mapping Exceptions To Safe Messages

This example does not open a window. It builds a small boundary between technical exceptions and messages a desktop app could show in a status label or dialog.

```python
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class UserFacingError(Exception):
    title: str
    message: str
    recovery_hint: str


def describe_file_error(error: OSError, path: Path) -> UserFacingError:
    display_name = path.name or "selected file"
    if isinstance(error, FileNotFoundError):
        return UserFacingError(
            "File not found",
            f"{display_name} could not be found.",
            "Choose the file again or restore it from its original folder.",
        )
    if isinstance(error, PermissionError):
        return UserFacingError(
            "Permission blocked",
            f"{display_name} cannot be opened with the current permissions.",
            "Close other apps, check folder permissions, or choose another file.",
        )
    return UserFacingError(
        "File problem",
        f"{display_name} could not be opened safely.",
        "Try another local file or ask support to review the application log.",
    )


def preview_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")[:80]
    except OSError as exc:
        safe_error = describe_file_error(exc, path)
        return f"{safe_error.title}: {safe_error.recovery_hint}"


def demo() -> None:
    missing = Path("fictional-missing-report.txt")
    print(preview_text(missing))


if __name__ == "__main__":
    demo()
```

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Habit |
|---|---|---|
| Showing raw tracebacks to normal users | Leaks implementation details and scares users | Convert expected failures into safe messages |
| Catching every exception silently | Bugs become hidden data loss | Catch expected exceptions at boundaries |
| Treating cancel as failure | Users feel punished for normal choices | Report "cancelled" as a neutral status |
| Mentioning full private paths | Reveals usernames or folder structure | Use display names unless full paths are necessary |
| Retrying every error | Permanent failures waste time | Retry only transient failures |

## 💡 Reminder

Expected failures deserve designed messages. Unexpected failures deserve tests and fixes.

## 🧼 Clean-Code Lens

- Create small exception types for user-facing failures.
- Keep technical exception handling near I/O boundaries.
- Avoid leaking raw paths, secrets, or file contents in messages.
- Let programmer bugs fail during tests instead of swallowing them.
- Return structured error information that the GUI can display consistently.

## 🧪 Practice Tasks

1. Add a `severity` field with values like `info`, `warning`, and `error`.
2. Add a branch for `IsADirectoryError`.
3. Create a `cancelled_action()` function that returns a neutral status.
4. Write a short rule for when a raw exception should be logged but not shown.
5. Explain why `except Exception` is risky in beginner GUI code.

## ✅ Knowledge Check

1. Why should user mistakes and programmer bugs be handled differently?
2. What information should usually be hidden from user-facing messages?
3. Why is a cancelled file dialog not the same as an error?
4. What is one example of an environment problem?
5. Why should expected errors be represented with structured data?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: dataclass field, limited strings, display policy
END

TASK 2
BEGIN
  CONSIDER: isinstance, directory selected instead of file, helpful hint
END

TASK 3
BEGIN
  CONSIDER: title "Cancelled", info severity, no traceback
END

TASK 4
BEGIN
  CONSIDER: support diagnostics, privacy, user-safe summary
END

TASK 5
BEGIN
  CONSIDER: hidden bugs, broad catch, hard debugging
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: recovery, privacy, normal workflow, permissions, consistency
END
```

## 🔗 Resources

- [Python 3.14 built-in exceptions documentation](https://docs.python.org/3.14/library/exceptions.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `tkinter` documentation](https://docs.python.org/3.14/library/tkinter.html)
- [TkDocs: Windows and dialogs](https://tkdocs.com/tutorial/windows.html)

## 🧭 Takeaways

- Good desktop apps classify errors before reacting.
- User-facing messages should guide recovery.
- Expected file and permission failures belong at I/O boundaries.
- Raw tracebacks are for developers, not normal workflows.
- Structured error data keeps GUI feedback consistent and testable.
