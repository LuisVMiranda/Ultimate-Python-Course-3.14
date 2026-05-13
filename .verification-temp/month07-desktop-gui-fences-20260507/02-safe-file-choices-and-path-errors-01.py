from dataclasses import dataclass
from pathlib import Path


MAX_TEXT_BYTES = 20_000
SUPPORTED_SUFFIXES = {".txt", ".md", ".log"}


@dataclass(frozen=True)
class FileSelection:
    path: Path
    display_name: str
    size_bytes: int


class FileChoiceError(ValueError):
    pass


def validate_text_file(path: Path) -> FileSelection:
    resolved = path.resolve()
    if not resolved.exists():
        raise FileChoiceError("Choose a file that still exists.")
    if not resolved.is_file():
        raise FileChoiceError("Choose a regular file, not a folder.")
    if resolved.suffix.casefold() not in SUPPORTED_SUFFIXES:
        raise FileChoiceError("Choose a .txt, .md, or .log file.")

    size = resolved.stat().st_size
    if size > MAX_TEXT_BYTES:
        raise FileChoiceError("Choose a smaller text file for this tool.")

    return FileSelection(path=resolved, display_name=resolved.name, size_bytes=size)


def read_preview(selection: FileSelection, limit: int = 120) -> str:
    if limit < 1:
        raise ValueError("limit must be at least 1.")
    text = selection.path.read_text(encoding="utf-8")
    return text[:limit]


def demo() -> None:
    folder = Path(".generated-desktop-gui-month07")
    folder.mkdir(exist_ok=True)
    sample = folder / "fictional-service-note.txt"
    sample.write_text("Fictional service note\nStatus: ready\n", encoding="utf-8")

    selection = validate_text_file(sample)
    print(f"Selected {selection.display_name} ({selection.size_bytes} bytes)")
    print(read_preview(selection))


if __name__ == "__main__":
    demo()