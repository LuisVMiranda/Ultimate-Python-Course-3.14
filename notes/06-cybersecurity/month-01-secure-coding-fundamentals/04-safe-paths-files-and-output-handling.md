# 04 - Safe Paths, Files, and Output Handling

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain path traversal in beginner-friendly language.
- Resolve user-provided filenames inside an allowed workspace.
- Reject absolute paths and parent-directory escapes.
- Write output reports without overwriting surprising locations.
- Describe why file handling is a security boundary.

## 🧠 Layman Explanation

If a visitor asks, "Can I see room 204?" you might guide them there. If they ask, "Can I go behind the locked staff door and search the archive?" you stop them. File paths work the same way.

Your program may allow a user to choose a report name, but that does not mean the user gets to choose any file on the computer.

> Mental model: a filename is a request, not permission.

## 🌍 Why This Matters

Path traversal happens when input like `../private.txt` tricks a program into reading or writing outside the intended folder. This risk appears in web uploads, report generators, automation scripts, CLI tools, data exports, and security evidence bundles.

## 📚 Concept Walkthrough

| File Risk | Example | Defensive Control |
|---|---|---|
| Parent escape | `../../secret.txt` | Resolve and check workspace boundary |
| Absolute path | `C:\Users\Admin\file.txt` | Reject user-provided absolute paths |
| Bad extension | `report.exe` | Allow known output suffixes |
| Overwrite surprise | Existing report | Use explicit overwrite rules |
| Private output | Raw secret in report | Redact before writing |

`pathlib.Path` helps express file paths clearly. The important security habit is not just joining paths; it is checking where the final resolved path lands.

## 💻 Code Example

```python
from pathlib import Path
import unittest
from uuid import uuid4


ALLOWED_SUFFIXES = {".txt", ".json", ".md"}


def make_temp_workspace() -> Path:
    temp_root = Path.cwd() / ".verification-temp" / "safe-path-lesson"
    workspace = temp_root / f"run-{uuid4().hex}"
    workspace.mkdir(parents=True, exist_ok=False)
    return workspace


def safe_output_path(workspace: Path, requested_name: str) -> Path:
    if not requested_name.strip():
        raise ValueError("A report filename is required.")

    requested = Path(requested_name)
    if requested.is_absolute():
        raise ValueError("Use a filename inside the workspace, not an absolute path.")

    if requested.suffix.lower() not in ALLOWED_SUFFIXES:
        raise ValueError("Report file must use .txt, .json, or .md.")

    root = workspace.resolve()
    candidate = (root / requested).resolve()

    if root != candidate and root not in candidate.parents:
        raise ValueError("Report path must stay inside the workspace.")

    return candidate


def write_report(workspace: Path, requested_name: str, content: str) -> Path:
    destination = safe_output_path(workspace, requested_name)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(content, encoding="utf-8")
    return destination


class SafePathTests(unittest.TestCase):
    def test_accepts_nested_report_inside_workspace(self) -> None:
        temp = make_temp_workspace()
        path = write_report(temp, "reports/check.md", "OK")
        self.assertEqual(path.read_text(encoding="utf-8"), "OK")

    def test_rejects_parent_escape(self) -> None:
        temp = make_temp_workspace()
        with self.assertRaises(ValueError):
            safe_output_path(temp, "../secret.txt")

    def test_rejects_unexpected_suffix(self) -> None:
        temp = make_temp_workspace()
        with self.assertRaises(ValueError):
            safe_output_path(temp, "report.exe")


if __name__ == "__main__":
    unittest.main()
```

This pattern is useful in defensive tools because learners can review a single function and understand the boundary.

## ⚠️ Common Mistakes

| Mistake | Problem | Better Approach |
|---|---|---|
| String-concatenating paths | Platform differences and escapes | Use `Path` |
| Checking only for `".."` | Encoded or nested forms may surprise you | Resolve then check boundary |
| Allowing any suffix | Output may become executable or misleading | Allow known report suffixes |
| Writing beside source files | Training runs clutter the repo | Use a dedicated output folder |
| Printing full private paths | Leaks local details | Summarize paths when reporting |

## 💡 Reminder

Join paths for convenience; resolve and check paths for safety.

## 🧼 Clean-Code Lens

- Keep one function responsible for path validation.
- Name the allowed workspace explicitly.
- Allow only output types the program really needs.
- Create parent folders intentionally.
- Keep test output in a dedicated workspace-local temporary folder.
- Test both accepted and rejected paths.

## 🧪 Practice Tasks

1. Add `.csv` to the allowed suffix list and write a test for it.
2. Add a rule that rejects filenames longer than 80 characters.
3. Write a friendly error message for an empty filename.
4. Explain why resolving the final path matters.

## ✅ Knowledge Check

1. What is path traversal?
2. Why should absolute paths from users usually be rejected in beginner tools?
3. What does `Path.resolve()` help you check?
4. Why is a suffix allowlist useful?
5. Why should path validation be tested?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: allowed suffixes, length limit, ValueError, resolve, parent check
  WATCH: absolute paths, parent escapes, surprising extensions
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: folder escape, user request, final location, known report type, regression coverage
END
```

## 🔗 Resources

- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `uuid`](https://docs.python.org/3.14/library/uuid.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [OWASP File Upload Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)

## 🧭 Takeaways

- File paths are security-sensitive input.
- A safe path must stay inside the intended workspace.
- Suffix allowlists reduce accidental dangerous output.
- Boundary checks should use resolved paths.
- Tests should prove unsafe paths are rejected.
