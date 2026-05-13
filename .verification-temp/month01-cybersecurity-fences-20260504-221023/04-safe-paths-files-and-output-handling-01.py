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
