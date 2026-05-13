from pathlib import Path
import tempfile
import unittest


ALLOWED_SUFFIXES = {".txt", ".json", ".md"}


def make_temp_workspace() -> tempfile.TemporaryDirectory[str]:
    temp_root = Path.cwd() / ".verification-temp" / "safe-path-lesson"
    temp_root.mkdir(parents=True, exist_ok=True)
    return tempfile.TemporaryDirectory(dir=temp_root)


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
        with make_temp_workspace() as temp:
            path = write_report(Path(temp), "reports/check.md", "OK")
            self.assertEqual(path.read_text(encoding="utf-8"), "OK")

    def test_rejects_parent_escape(self) -> None:
        with make_temp_workspace() as temp:
            with self.assertRaises(ValueError):
                safe_output_path(Path(temp), "../secret.txt")

    def test_rejects_unexpected_suffix(self) -> None:
        with make_temp_workspace() as temp:
            with self.assertRaises(ValueError):
                safe_output_path(Path(temp), "report.exe")


if __name__ == "__main__":
    unittest.main()
