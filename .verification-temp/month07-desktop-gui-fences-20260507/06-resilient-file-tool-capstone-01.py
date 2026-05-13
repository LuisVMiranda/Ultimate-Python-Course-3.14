import argparse
import tkinter as tk
import unittest
from dataclasses import dataclass
from pathlib import Path
from tkinter import filedialog, messagebox, ttk


SUPPORTED_SUFFIXES = {".txt", ".md", ".log"}
MAX_SOURCE_BYTES = 50_000


@dataclass(frozen=True)
class ToolResult:
    ok: bool
    title: str
    message: str
    output_path: Path | None = None
    backup_path: Path | None = None


class FileToolError(ValueError):
    pass


def validate_source(path: Path) -> Path:
    resolved = path.resolve()
    if not resolved.exists():
        raise FileToolError("Choose a source file that still exists.")
    if not resolved.is_file():
        raise FileToolError("Choose a regular source file, not a folder.")
    if resolved.suffix.casefold() not in SUPPORTED_SUFFIXES:
        raise FileToolError("Choose a .txt, .md, or .log source file.")
    if resolved.stat().st_size > MAX_SOURCE_BYTES:
        raise FileToolError("Choose a smaller source file for this beginner tool.")
    return resolved


def validate_output(path: Path) -> Path:
    resolved = path.resolve()
    if resolved.suffix.casefold() not in SUPPORTED_SUFFIXES:
        raise FileToolError("Save the cleaned copy as .txt, .md, or .log.")
    if resolved.exists() and not resolved.is_file():
        raise FileToolError("Output path must be a regular file.")
    return resolved


def clean_text(text: str) -> str:
    cleaned_lines = [line.rstrip() for line in text.splitlines() if line.strip()]
    if not cleaned_lines:
        raise FileToolError("The source file does not contain usable text.")
    return "\n".join(cleaned_lines) + "\n"


def clean_file(source: Path, output: Path) -> ToolResult:
    try:
        source_path = validate_source(source)
        output_path = validate_output(output)
        text = source_path.read_text(encoding="utf-8")
        cleaned = clean_text(text)
    except UnicodeDecodeError:
        return ToolResult(False, "Unsupported text", "Source must be valid UTF-8 text.")
    except FileToolError as exc:
        return ToolResult(False, "Check file choice", str(exc))
    except OSError:
        return ToolResult(False, "File access problem", "The selected file could not be read safely.")

    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        backup_path: Path | None = None
        if output_path.exists():
            backup_path = output_path.with_suffix(output_path.suffix + ".bak")
            backup_path.write_text(output_path.read_text(encoding="utf-8"), encoding="utf-8")
        output_path.write_text(cleaned, encoding="utf-8")
    except OSError:
        return ToolResult(False, "Save failed", "The cleaned copy could not be saved safely.")

    message = f"Cleaned copy saved as {output_path.name}."
    if backup_path is not None:
        message += f" Previous output backed up as {backup_path.name}."
    return ToolResult(True, "Done", message, output_path, backup_path)


def sample_folder() -> Path:
    folder = Path(".generated-desktop-gui-month07-capstone")
    folder.mkdir(exist_ok=True)
    return folder


def create_demo_source() -> Path:
    folder = sample_folder()
    source = folder / "fictional-raw-note.txt"
    source.write_text("First line   \n\nSecond line\t\n  \nThird line\n", encoding="utf-8")
    return source


class ResilientFileToolApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.source_path: Path | None = None
        self.status = tk.StringVar(value="Choose a local text file.")
        self.source_label = tk.StringVar(value="No source selected.")

        root.title("Resilient File Tool")
        frame = ttk.Frame(root, padding=12)
        frame.grid(sticky="nsew")
        frame.columnconfigure(0, weight=1)

        ttk.Label(frame, textvariable=self.source_label).grid(row=0, column=0, sticky="w", pady=(0, 6))
        ttk.Label(frame, textvariable=self.status, wraplength=460).grid(row=1, column=0, sticky="w", pady=(0, 8))

        buttons = ttk.Frame(frame)
        buttons.grid(row=2, column=0, sticky="w")
        ttk.Button(buttons, text="Choose Source", command=self.choose_source).grid(row=0, column=0, padx=(0, 6))
        ttk.Button(buttons, text="Save Cleaned Copy", command=self.save_cleaned_copy).grid(row=0, column=1, padx=(0, 6))
        ttk.Button(buttons, text="Quit", command=root.destroy).grid(row=0, column=2)

    def choose_source(self) -> None:
        selected = filedialog.askopenfilename(
            title="Choose a local text file",
            filetypes=[("Text files", "*.txt *.md *.log"), ("All files", "*.*")],
        )
        if not selected:
            self.status.set("Selection cancelled.")
            return
        self.source_path = Path(selected)
        self.source_label.set(self.source_path.name)
        self.status.set("Source selected. Save a cleaned copy when ready.")

    def save_cleaned_copy(self) -> None:
        if self.source_path is None:
            self.status.set("Choose a source file first.")
            return
        selected = filedialog.asksaveasfilename(
            title="Save cleaned copy",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt *.md *.log")],
        )
        if not selected:
            self.status.set("Save cancelled.")
            return
        result = clean_file(self.source_path, Path(selected))
        self.status.set(f"{result.title}: {result.message}")
        if not result.ok:
            messagebox.showwarning(result.title, result.message)


class ResilientFileToolTests(unittest.TestCase):
    def setUp(self) -> None:
        self.folder = sample_folder()

    def test_clean_text_removes_blank_lines_and_trailing_spaces(self) -> None:
        self.assertEqual(clean_text("A   \n\nB\t\n"), "A\nB\n")

    def test_clean_text_rejects_empty_content(self) -> None:
        with self.assertRaises(FileToolError):
            clean_text(" \n\n")

    def test_missing_source_returns_safe_error(self) -> None:
        result = clean_file(self.folder / "missing.txt", self.folder / "out.txt")
        self.assertFalse(result.ok)
        self.assertEqual(result.title, "Check file choice")

    def test_wrong_suffix_is_rejected(self) -> None:
        source = self.folder / "raw.exe"
        source.write_text("demo\n", encoding="utf-8")
        result = clean_file(source, self.folder / "out.txt")
        self.assertFalse(result.ok)
        self.assertIn(".txt", result.message)

    def test_clean_file_saves_output(self) -> None:
        source = self.folder / "raw-note.txt"
        output = self.folder / "clean-note.txt"
        source.write_text("Alpha   \n\nBeta\n", encoding="utf-8")
        result = clean_file(source, output)
        self.assertTrue(result.ok)
        self.assertEqual(output.read_text(encoding="utf-8"), "Alpha\nBeta\n")

    def test_existing_output_gets_backup(self) -> None:
        source = self.folder / "raw-backup.txt"
        output = self.folder / "clean-backup.txt"
        source.write_text("New\n", encoding="utf-8")
        output.write_text("Old\n", encoding="utf-8")
        result = clean_file(source, output)
        self.assertTrue(result.ok)
        self.assertIsNotNone(result.backup_path)
        assert result.backup_path is not None
        self.assertEqual(result.backup_path.read_text(encoding="utf-8"), "Old\n")


def run_demo() -> None:
    source = create_demo_source()
    output = source.with_name("fictional-clean-note.txt")
    result = clean_file(source, output)
    print(f"{result.title}: {result.message}")
    if result.output_path is not None:
        print(result.output_path.read_text(encoding="utf-8"))


def run_tests() -> None:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(ResilientFileToolTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)


def main() -> None:
    parser = argparse.ArgumentParser(description="Resilient local text-file cleaner")
    parser.add_argument("--show", action="store_true", help="open the Tkinter UI")
    parser.add_argument("--test", action="store_true", help="run deterministic tests")
    args = parser.parse_args()

    if args.test:
        run_tests()
    elif args.show:
        root = tk.Tk()
        ResilientFileToolApp(root)
        root.mainloop()
    else:
        run_demo()


if __name__ == "__main__":
    main()