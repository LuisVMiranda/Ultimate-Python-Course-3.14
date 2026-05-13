# 05 - Testing Error and Recovery Logic

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Test desktop error logic without opening a GUI.
- Create workspace-local fixtures for missing, invalid, and valid files.
- Verify user-safe messages.
- Check that backups preserve previous content.
- Keep tests focused on recovery behavior instead of widget mechanics.

## 🧠 Layman Explanation

Testing recovery is like practicing a fire drill. You do not wait for a real emergency to learn whether the exits work. You create a safe simulation and verify the steps.

In desktop apps, the safe simulation is usually a temporary local folder, a few fictional files, and pure functions that do the work a GUI button would trigger.

> Mental model: test the recovery route before the user needs it.

## 🌍 Why This Matters

The most important desktop bugs often live in error paths: missing files, invalid settings, permission failures, empty records, and partial saves. If those paths are not tested, the app may only look reliable in perfect demos.

Professional projects test the model and service logic behind the GUI. The window should be a thin layer over behavior that can be verified automatically.

## 📚 Concept Walkthrough

| Test Target | Example | Why It Matters |
|---|---|---|
| Missing input | File no longer exists | App should show recovery guidance |
| Invalid content | Bad JSON or unsupported text | App should reject safely |
| Backup behavior | Existing output already exists | App should preserve old content |
| Message policy | Permission-like failure | App should avoid raw tracebacks |
| GUI-adjacent state | Button result object | Tests stay fast and deterministic |

## 💻 Code Example: Testing A Small Recovery Service

This test suite uses a workspace-local generated folder instead of relying on a system temp directory.

```python
import unittest
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class OperationResult:
    ok: bool
    status: str
    output_path: Path | None = None
    backup_path: Path | None = None


def clean_text(text: str) -> str:
    lines = [line.rstrip() for line in text.splitlines()]
    cleaned = "\n".join(line for line in lines if line.strip())
    if not cleaned:
        raise ValueError("The file does not contain usable text.")
    return cleaned + "\n"


def save_clean_copy(source: Path, output: Path) -> OperationResult:
    if not source.exists():
        return OperationResult(False, "Source file not found.")
    if not source.is_file():
        return OperationResult(False, "Source must be a regular file.")

    try:
        cleaned = clean_text(source.read_text(encoding="utf-8"))
    except UnicodeDecodeError:
        return OperationResult(False, "Source must be valid UTF-8 text.")
    except ValueError as exc:
        return OperationResult(False, str(exc))
    except OSError:
        return OperationResult(False, "Source could not be read.")

    output.parent.mkdir(parents=True, exist_ok=True)
    backup: Path | None = None
    if output.exists():
        backup = output.with_suffix(output.suffix + ".bak")
        backup.write_text(output.read_text(encoding="utf-8"), encoding="utf-8")
    output.write_text(cleaned, encoding="utf-8")
    return OperationResult(True, "Cleaned copy saved.", output, backup)


class RecoveryLogicTests(unittest.TestCase):
    def setUp(self) -> None:
        self.folder = Path(".generated-desktop-gui-month07-tests")
        self.folder.mkdir(exist_ok=True)

    def test_missing_source_reports_safe_message(self) -> None:
        result = save_clean_copy(self.folder / "missing.txt", self.folder / "out.txt")
        self.assertFalse(result.ok)
        self.assertEqual(result.status, "Source file not found.")

    def test_empty_source_is_rejected(self) -> None:
        source = self.folder / "empty.txt"
        source.write_text(" \n\n", encoding="utf-8")
        result = save_clean_copy(source, self.folder / "out.txt")
        self.assertFalse(result.ok)
        self.assertIn("usable text", result.status)

    def test_valid_source_saves_clean_copy(self) -> None:
        source = self.folder / "input.txt"
        output = self.folder / "output.txt"
        source.write_text("Line one   \n\nLine two\n", encoding="utf-8")
        result = save_clean_copy(source, output)
        self.assertTrue(result.ok)
        self.assertEqual(output.read_text(encoding="utf-8"), "Line one\nLine two\n")

    def test_existing_output_gets_backup(self) -> None:
        source = self.folder / "input-backup.txt"
        output = self.folder / "output-backup.txt"
        source.write_text("New text\n", encoding="utf-8")
        output.write_text("Old text\n", encoding="utf-8")
        result = save_clean_copy(source, output)
        self.assertTrue(result.ok)
        self.assertIsNotNone(result.backup_path)
        assert result.backup_path is not None
        self.assertEqual(result.backup_path.read_text(encoding="utf-8"), "Old text\n")

    def test_clean_text_requires_content(self) -> None:
        with self.assertRaises(ValueError):
            clean_text("\n   \n")


if __name__ == "__main__":
    unittest.main(verbosity=2)
```

## ⚠️ Common Mistakes

| Mistake | Test Problem | Better Habit |
|---|---|---|
| Only testing success paths | Error behavior stays imaginary | Test missing, invalid, and replacement cases |
| Opening real windows in every test | Tests become slow and fragile | Test GUI-adjacent logic separately |
| Using real user folders | Privacy and cleanup risk | Use generated workspace-local folders |
| Asserting vague text only | Messages can become unhelpful | Check status purpose and key phrase |
| Ignoring backup contents | Backup might exist but be wrong | Verify preserved text |

## 💡 Reminder

An untested recovery path is a promise, not a feature.

## 🧼 Clean-Code Lens

- Return result objects from operations.
- Keep widget updates out of recovery services.
- Use deterministic local fixtures.
- Test both the status message and the file effect.
- Avoid destructive cleanup when the environment may block recursive deletion.

## 🧪 Practice Tasks

1. Add a test for a source path that is a folder.
2. Add a maximum-size check and test the rejected case.
3. Add a result severity field and test it.
4. Add a test that verifies no backup is created for a first save.
5. Write a short note explaining why GUI tests are not the first test layer.

## ✅ Knowledge Check

1. Why should recovery tests include missing files?
2. What does a result object make easier to assert?
3. Why use workspace-local generated folders in these examples?
4. Why is backup content more important than backup existence alone?
5. What GUI behavior should stay outside this first test layer?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: mkdir, is_file branch, safe status
END

TASK 2
BEGIN
  CONSIDER: stat().st_size, limit constant, early result
END

TASK 3
BEGIN
  CONSIDER: dataclass field, info/warning/error, assertions
END

TASK 4
BEGIN
  CONSIDER: output missing, backup_path is None
END

TASK 5
BEGIN
  CONSIDER: speed, determinism, model/service boundary
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: expected failure, structured assertion, sandbox safety, data preservation, widget mechanics
END
```

## 🔗 Resources

- [Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 built-in exceptions documentation](https://docs.python.org/3.14/library/exceptions.html)
- [Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Recovery paths need automated tests, not just hopeful demos.
- GUI-adjacent logic should run without a window.
- Workspace-local fixtures keep tests controlled and privacy-safe.
- Backup tests should verify preserved content.
- Result objects make desktop workflows easier to test and display.
