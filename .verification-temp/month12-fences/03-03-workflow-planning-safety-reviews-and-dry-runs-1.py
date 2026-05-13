from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


GENERATED_SUFFIXES = (".generated", ".tmp-report")


@dataclass(frozen=True)
class PlannedAction:
    path: Path
    action: str
    reason: str


@dataclass(frozen=True)
class WorkflowPlan:
    status: str
    actions: tuple[PlannedAction, ...]
    warning: str = ""


def require_inside(workspace: Path, candidate: Path) -> Path:
    root = workspace.resolve()
    target = candidate.resolve()
    if root.anchor == str(root):
        raise ValueError("refusing filesystem root")
    if not target.is_relative_to(root):
        raise ValueError("candidate outside workspace")
    return target


def is_generated_report(path: Path) -> bool:
    name = path.name.lower()
    return any(name.endswith(suffix) for suffix in GENERATED_SUFFIXES)


def build_plan(workspace: Path, limit: int) -> WorkflowPlan:
    root = require_inside(workspace, workspace)
    actions: list[PlannedAction] = []
    scanned = 0
    for item in root.rglob("*"):
        if not item.is_file():
            continue
        scanned += 1
        safe_item = require_inside(root, item)
        if is_generated_report(safe_item):
            actions.append(
                PlannedAction(
                    path=safe_item,
                    action="delete",
                    reason="generated report suffix",
                )
            )
        if scanned >= limit:
            return WorkflowPlan("partial", tuple(actions), "scan limit reached")
    return WorkflowPlan("ready", tuple(actions))


def apply_plan(plan: WorkflowPlan, mode: str) -> int:
    if mode != "apply":
        return 0
    if plan.status not in {"ready", "partial"}:
        return 0

    changed = 0
    for action in plan.actions:
        if action.action == "delete" and action.path.is_file():
            action.path.unlink()
            changed += 1
    return changed


def main() -> None:
    workspace = Path(".verification-temp") / "month12-planning"
    workspace.mkdir(parents=True, exist_ok=True)
    generated = workspace / "daily.generated"
    keep = workspace / "important.txt"
    generated.write_text("synthetic generated report\n", encoding="utf-8", newline="\n")
    keep.write_text("keep this\n", encoding="utf-8", newline="\n")

    plan = build_plan(workspace, limit=100)
    changed = apply_plan(plan, mode="dry-run")
    print(f"{plan.status}: {len(plan.actions)} planned, {changed} changed")


if __name__ == "__main__":
    main()