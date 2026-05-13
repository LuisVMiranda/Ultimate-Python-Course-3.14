from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import tempfile


REQUIRED_FILES = (
    "pyproject.toml",
    "README.md",
    "src/desktool/__init__.py",
    "src/desktool/app.py",
    "tests/test_smoke.py",
)


@dataclass(frozen=True)
class PackagingAudit:
    root: Path
    missing_files: tuple[str, ...]
    has_src_layout: bool
    opens_gui_at_import_risk: bool

    def is_ready_for_first_package(self) -> bool:
        return (
            not self.missing_files
            and self.has_src_layout
            and not self.opens_gui_at_import_risk
        )


def contains_top_level_mainloop(source: str) -> bool:
    lines = source.splitlines()
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("#"):
            continue
        if "mainloop()" in stripped and not line.startswith((" ", "\t")):
            return True
    return False


def audit_project(root: Path) -> PackagingAudit:
    missing = tuple(
        relative for relative in REQUIRED_FILES if not (root / relative).exists()
    )
    app_file = root / "src" / "desktool" / "app.py"
    source = app_file.read_text(encoding="utf-8") if app_file.exists() else ""
    return PackagingAudit(
        root=root,
        missing_files=missing,
        has_src_layout=(root / "src" / "desktool").is_dir(),
        opens_gui_at_import_risk=contains_top_level_mainloop(source),
    )


def create_demo_project(root: Path) -> None:
    package_dir = root / "src" / "desktool"
    tests_dir = root / "tests"
    package_dir.mkdir(parents=True)
    tests_dir.mkdir()
    (root / "pyproject.toml").write_text(
        "[project]\nname = 'desktool'\nversion = '0.1.0'\n",
        encoding="utf-8",
    )
    (root / "README.md").write_text("# DeskTool\n", encoding="utf-8")
    (package_dir / "__init__.py").write_text("", encoding="utf-8")
    (package_dir / "app.py").write_text(
        "def main() -> int:\n    return 0\n",
        encoding="utf-8",
    )
    (tests_dir / "test_smoke.py").write_text(
        "def test_imports():\n    import desktool\n",
        encoding="utf-8",
    )


def main() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary) / "desktool-project"
        root.mkdir()
        create_demo_project(root)
        audit = audit_project(root)
        print(f"Missing files: {audit.missing_files}")
        print(f"src layout: {audit.has_src_layout}")
        print(f"GUI import risk: {audit.opens_gui_at_import_risk}")
        print(f"Ready for first package: {audit.is_ready_for_first_package()}")


if __name__ == "__main__":
    main()