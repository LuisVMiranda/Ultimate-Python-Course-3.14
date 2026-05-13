from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import tempfile


ALLOWED_RELEASE_ITEMS = ("README.md", "pyproject.toml", "src")
FORBIDDEN_NAMES = {".venv", "__pycache__", ".git", ".generated-data", "private-notes.txt"}


@dataclass(frozen=True)
class ReleaseReport:
    staged_files: tuple[str, ...]
    blocked_items: tuple[str, ...]

    def passed(self) -> bool:
        return not self.blocked_items and bool(self.staged_files)


def create_sample_project(root: Path) -> None:
    package = root / "src" / "deskcheck"
    package.mkdir(parents=True)
    (root / "README.md").write_text("# DeskCheck\n", encoding="utf-8")
    (root / "pyproject.toml").write_text("[project]\nname='deskcheck'\nversion='0.1.0'\n", encoding="utf-8")
    (package / "__init__.py").write_text("", encoding="utf-8")
    (package / "app.py").write_text("def main():\n    return 0\n", encoding="utf-8")
    (root / ".venv").mkdir()
    (root / "private-notes.txt").write_text("do not ship\n", encoding="utf-8")


def stage_release(project_root: Path, release_root: Path) -> ReleaseReport:
    release_root.mkdir(parents=True, exist_ok=True)
    blocked = tuple(
        item.name for item in project_root.iterdir() if item.name in FORBIDDEN_NAMES
    )

    staged: list[str] = []
    for name in ALLOWED_RELEASE_ITEMS:
        source = project_root / name
        if not source.exists():
            continue
        target = release_root / name
        source.copy(target)
        staged.append(name)

    return ReleaseReport(staged_files=tuple(staged), blocked_items=blocked)


def list_release_files(root: Path) -> list[str]:
    return sorted(str(path.relative_to(root)).replace("\\", "/") for path in root.rglob("*") if path.is_file())


def main() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        workspace = Path(temporary)
        project = workspace / "deskcheck"
        release = workspace / "release" / "deskcheck-0.1.0"
        project.mkdir()
        create_sample_project(project)

        report = stage_release(project, release)
        print(f"Blocked source items: {report.blocked_items}")
        print(f"Staged top-level items: {report.staged_files}")
        print("Release files:")
        for file_name in list_release_files(release):
            print(f"- {file_name}")


if __name__ == "__main__":
    main()