from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ToolkitConfig:
    workspace: Path
    output: Path
    mode: str
    operator: str
    limit: int


def validate_workspace(path: Path) -> Path:
    resolved = path.resolve()
    if not resolved.exists():
        raise ValueError("workspace does not exist")
    if not resolved.is_dir():
        raise ValueError("workspace must be a directory")
    if resolved.anchor == str(resolved):
        raise ValueError("refusing filesystem root as workspace")
    return resolved


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="workflow-toolkit",
        description="Plan and apply safe generated-report cleanup inside one workspace.",
    )
    parser.add_argument("--workspace", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--mode", choices=("dry-run", "apply"), default="dry-run")
    parser.add_argument("--operator", required=True)
    parser.add_argument("--limit", type=int, default=200)
    return parser


def parse_config(arguments: list[str]) -> ToolkitConfig:
    namespace = build_parser().parse_args(arguments)
    if namespace.limit < 1 or namespace.limit > 10_000:
        raise ValueError("limit must be between 1 and 10000")
    operator = namespace.operator.strip()
    if not operator:
        raise ValueError("operator must not be blank")
    workspace = validate_workspace(namespace.workspace)
    output = namespace.output.resolve()
    return ToolkitConfig(
        workspace=workspace,
        output=output,
        mode=namespace.mode,
        operator=operator,
        limit=namespace.limit,
    )


def main() -> None:
    demo_workspace = Path(".")
    config = parse_config(
        [
            "--workspace",
            str(demo_workspace),
            "--output",
            ".verification-temp/month12-output",
            "--operator",
            "Course Learner",
            "--limit",
            "50",
        ]
    )
    print(f"{config.mode} by {config.operator} in {config.workspace.name}")


if __name__ == "__main__":
    main()