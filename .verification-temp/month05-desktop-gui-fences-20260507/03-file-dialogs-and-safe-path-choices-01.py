from pathlib import Path


MAX_TEXT_BYTES = 50_000


def validate_text_file_for_open(path: Path, max_bytes: int = MAX_TEXT_BYTES) -> Path:
    candidate = path.expanduser()
    if not candidate.exists():
        raise ValueError("The selected file does not exist.")
    if not candidate.is_file():
        raise ValueError("The selected path is not a file.")
    if candidate.suffix.casefold() != ".txt":
        raise ValueError("Only .txt files are supported in this beginner tool.")
    if candidate.stat().st_size > max_bytes:
        raise ValueError("The selected text file is too large for this simple viewer.")
    return candidate


def read_small_text(path: Path) -> str:
    safe_path = validate_text_file_for_open(path)
    return safe_path.read_text(encoding="utf-8")


def write_sample_file(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("Fictional support note\\nFollow up on training laptop setup.\\n", encoding="utf-8")


def main() -> None:
    sample_path = Path(".generated-desktop-gui-month05") / "support-note.txt"
    write_sample_file(sample_path)
    print(read_small_text(sample_path).splitlines()[0])


if __name__ == "__main__":
    main()