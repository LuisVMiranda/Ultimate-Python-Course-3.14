from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ProjectConfig:
    project_root: Path
    source_root: Path
    report_root: Path
    allowed_suffixes: tuple[str, ...]
    max_file_bytes: int


def ensure_inside(root: Path, candidate: Path) -> Path:
    resolved_root = root.resolve()
    resolved_candidate = candidate.resolve()
    if resolved_candidate != resolved_root and resolved_root not in resolved_candidate.parents:
        raise ValueError("path must stay inside the approved root")
    return resolved_candidate


def build_config(project_root: Path) -> ProjectConfig:
    root = project_root.resolve()
    return ProjectConfig(
        project_root=root,
        source_root=ensure_inside(root, root / "fixtures"),
        report_root=ensure_inside(root, root / "reports"),
        allowed_suffixes=(".txt", ".log", ".json"),
        max_file_bytes=20_000,
    )


def describe_layout(config: ProjectConfig) -> list[str]:
    folders = {
        "source package": config.project_root / "src" / "defensive_capstone",
        "tests": config.project_root / "tests",
        "fixtures": config.source_root,
        "reports": config.report_root,
    }
    return [f"{label}: {path}" for label, path in folders.items()]


if __name__ == "__main__":
    config = build_config(Path.cwd() / ".verification-temp" / "month12-layout-demo")
    for line in describe_layout(config):
        print(line)