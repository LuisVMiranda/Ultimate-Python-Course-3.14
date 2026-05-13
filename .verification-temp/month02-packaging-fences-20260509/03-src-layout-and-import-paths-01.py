from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path("generated/month02-package-layout/src-layout-demo")


@dataclass(frozen=True)
class SrcLayoutReport:
    package_name: str
    has_src_package: bool
    root_python_files: tuple[str, ...]

    @property
    def needs_attention(self) -> bool:
        return not self.has_src_package or bool(self.root_python_files)


def create_demo_project() -> Path:
    package_dir = PROJECT_ROOT / "src" / "invoice_tools"
    package_dir.mkdir(parents=True, exist_ok=True)
    (package_dir / "__init__.py").write_text('"""Invoice utility package."""\n', encoding="utf-8")
    (package_dir / "totals.py").write_text("def add_tax(cents: int) -> int:\n    return int(cents * 1.1)\n", encoding="utf-8")
    (PROJECT_ROOT / "scratch.py").write_text("# This root-level file should not become package logic.\n", encoding="utf-8")
    return PROJECT_ROOT


def inspect_src_layout(project_root: Path, package_name: str) -> SrcLayoutReport:
    src_package = project_root / "src" / package_name
    root_python_files = tuple(sorted(path.name for path in project_root.glob("*.py")))
    return SrcLayoutReport(
        package_name=package_name,
        has_src_package=(src_package / "__init__.py").exists(),
        root_python_files=root_python_files,
    )


def explain_report(report: SrcLayoutReport) -> list[str]:
    messages: list[str] = []
    if not report.has_src_package:
        messages.append(f"Missing src/{report.package_name}/__init__.py")
    if report.root_python_files:
        messages.append(f"Review root-level Python files: {', '.join(report.root_python_files)}")
    if not messages:
        messages.append("Layout is ready for the next packaging step.")
    return messages


def main() -> None:
    project_root = create_demo_project()
    report = inspect_src_layout(project_root, "invoice_tools")
    for message in explain_report(report):
        print(message)


if __name__ == "__main__":
    main()
