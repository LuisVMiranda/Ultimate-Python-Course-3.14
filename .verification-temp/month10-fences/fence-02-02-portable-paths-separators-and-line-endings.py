from __future__ import annotations

from pathlib import Path


def resolve_inside_workspace(workspace: Path, relative_output: str) -> Path:
    root = workspace.resolve()
    target = (root / relative_output).resolve()
    if root != target and root not in target.parents:
        raise ValueError("output path escapes the workspace")
    return target


def write_text_report(workspace: Path, relative_output: str, lines: list[str]) -> Path:
    target = resolve_inside_workspace(workspace, relative_output)
    target.parent.mkdir(parents=True, exist_ok=True)
    body = "\n".join(lines) + "\n"
    target.write_text(body, encoding="utf-8", newline="\n")
    return target


if __name__ == "__main__":
    workspace = Path(".verification-temp") / "month10-paths"
    workspace.mkdir(parents=True, exist_ok=True)
    report_path = write_text_report(
        workspace,
        "reports/summary.txt",
        ["Cross-platform report", "Status: ok"],
    )
    print(report_path.relative_to(workspace.resolve()))
