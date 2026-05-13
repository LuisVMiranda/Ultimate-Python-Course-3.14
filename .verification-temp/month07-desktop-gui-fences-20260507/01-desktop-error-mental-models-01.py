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