from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path


GENERATED_ROOT = Path("generated/month02-package-layout")
EXPECTED_PATHS = (
    "README.md",
    "src/text_cleaner/__init__.py",
    "src/text_cleaner/cleanup.py",
    "tests/test_cleanup.py",
)


@dataclass(frozen=True)
class LayoutCheck:
    project_name: str
    expected_count: int
    missing: tuple[str, ...]
    unexpected_python_at_root: tuple[str, ...]

    @property
    def passed(self) -> bool:
        return not self.missing and not self.unexpected_python_at_root


def safe_project_dir(project_name: str) -> Path:
    if not project_name.replace("_", "").isalnum() or project_name.startswith("."):
        raise ValueError("project_name must use letters, numbers, or underscores")
    root = GENERATED_ROOT.resolve()
    project_dir = (GENERATED_ROOT / project_name).resolve()
    if project_dir != root and root not in project_dir.parents:
        raise ValueError("project directory must stay under generated/month02-package-layout")
    return project_dir


def create_minimal_layout(project_name: str) -> Path:
    project_dir = safe_project_dir(project_name)
    for relative_path in EXPECTED_PATHS:
        file_path = project_dir / relative_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        if relative_path.endswith(".py"):
            file_path.write_text('"""Small package-layout demo file."""\n', encoding="utf-8")
        else:
            file_path.write_text("# Text Cleaner\n\nPackage-shaped demo project.\n", encoding="utf-8")
    return project_dir


def inspect_layout(project_dir: Path) -> LayoutCheck:
    missing = tuple(path for path in EXPECTED_PATHS if not (project_dir / path).exists())
    root_python_files = tuple(sorted(path.name for path in project_dir.glob("*.py")))
    return LayoutCheck(
        project_name=project_dir.name,
        expected_count=len(EXPECTED_PATHS),
        missing=missing,
        unexpected_python_at_root=root_python_files,
    )


def main() -> None:
    project_dir = create_minimal_layout("text_cleaner_project")
    result = inspect_layout(project_dir)
    print(json.dumps(asdict(result) | {"passed": result.passed}, indent=2))


if __name__ == "__main__":
    main()
