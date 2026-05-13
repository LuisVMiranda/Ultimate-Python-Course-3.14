from pathlib import Path


def prepare_notes_path(base_folder: Path, filename: str) -> Path:
    clean_name = filename.strip()
    if not clean_name:
        raise ValueError("Choose a filename.")

    candidate = base_folder / clean_name
    if candidate.name != clean_name:
        raise ValueError("Use a simple filename, not a nested path.")
    if candidate.suffix != ".json":
        raise ValueError("Notes should be saved as a .json file.")

    base_folder.mkdir(parents=True, exist_ok=True)
    return candidate


def describe_path(path: Path) -> str:
    status = "exists" if path.exists() else "will be created"
    return f"{path} ({status})"


def main() -> None:
    notes_path = prepare_notes_path(Path("desktop-app-data"), "notes.json")
    print(describe_path(notes_path))


if __name__ == "__main__":
    main()