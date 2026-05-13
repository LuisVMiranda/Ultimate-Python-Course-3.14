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