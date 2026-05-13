from __future__ import annotations

import json
import shutil
import unittest
import zipfile
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path


GENERATED_SUFFIXES = (".generated", ".tmp-report")
ALLOWED_BUNDLE_SUFFIXES = {".md", ".json"}


@dataclass(frozen=True)
class ToolkitConfig:
    workspace: Path
    output: Path
    mode: str
    operator: str
    limit: int = 200


@dataclass(frozen=True)
class PlannedAction:
    path: Path
    display_path: str
    action: str
    result: str


@dataclass(frozen=True)
class WorkflowPlan:
    status: str
    actions: tuple[PlannedAction, ...]
    warning: str = ""


@dataclass(frozen=True)
class RunEvidence:
    schema_version: int
    operator: str
    mode: str
    generated_at: str
    plan_status: str
    planned_count: int
    changed_count: int
    warning: str
    actions: tuple[PlannedAction, ...]


def require_inside(root: Path, candidate: Path) -> Path:
    resolved_root = root.resolve()
    resolved_candidate = candidate.resolve()
    if resolved_root.anchor == str(resolved_root):
        raise ValueError("refusing filesystem root")
    if not resolved_candidate.is_relative_to(resolved_root):
        raise ValueError("path outside approved workspace")
    return resolved_candidate


def validate_config(config: ToolkitConfig) -> ToolkitConfig:
    workspace = require_inside(config.workspace, config.workspace)
    output = require_inside(workspace, config.output)
    if config.mode not in {"dry-run", "apply"}:
        raise ValueError("mode must be dry-run or apply")
    if not config.operator.strip():
        raise ValueError("operator must not be blank")
    if config.limit < 1 or config.limit > 10_000:
        raise ValueError("limit must be between 1 and 10000")
    return ToolkitConfig(
        workspace=workspace,
        output=output,
        mode=config.mode,
        operator=config.operator.strip(),
        limit=config.limit,
    )


def display_path(workspace: Path, file_path: Path) -> str:
    return require_inside(workspace, file_path).relative_to(workspace.resolve()).as_posix()


def is_generated_report(path: Path) -> bool:
    name = path.name.lower()
    return any(name.endswith(suffix) for suffix in GENERATED_SUFFIXES)


def build_plan(config: ToolkitConfig) -> WorkflowPlan:
    safe_config = validate_config(config)
    actions: list[PlannedAction] = []
    scanned = 0
    for item in safe_config.workspace.rglob("*"):
        if not item.is_file():
            continue
        if item.is_relative_to(safe_config.output):
            continue
        scanned += 1
        safe_item = require_inside(safe_config.workspace, item)
        if is_generated_report(safe_item):
            actions.append(
                PlannedAction(
                    path=safe_item,
                    display_path=display_path(safe_config.workspace, safe_item),
                    action="delete",
                    result="planned",
                )
            )
        if scanned >= safe_config.limit:
            return WorkflowPlan("partial", tuple(actions), "scan limit reached")
    return WorkflowPlan("ready", tuple(actions))


def apply_plan(plan: WorkflowPlan, mode: str) -> int:
    if mode != "apply":
        return 0
    changed = 0
    for action in plan.actions:
        if action.action == "delete" and action.path.is_file():
            action.path.unlink()
            changed += 1
    return changed


def write_evidence(evidence: RunEvidence, output: Path) -> Path:
    output.mkdir(parents=True, exist_ok=True)
    evidence_path = output / "run-evidence.json"
    payload = asdict(evidence)
    payload["actions"] = [
        {
            "display_path": action.display_path,
            "action": action.action,
            "result": action.result,
        }
        for action in evidence.actions
    ]
    evidence_path.write_text(
        json.dumps(payload, indent=2, sort_keys=True),
        encoding="utf-8",
        newline="\n",
    )
    return evidence_path


def write_handoff(evidence: RunEvidence, output: Path) -> Path:
    handoff_path = output / "HANDOFF.md"
    lines = [
        "# Workflow Toolkit Handoff",
        "",
        f"- Operator: {evidence.operator}",
        f"- Mode: {evidence.mode}",
        f"- Plan status: {evidence.plan_status}",
        f"- Planned actions: {evidence.planned_count}",
        f"- Changed files: {evidence.changed_count}",
        f"- Warning: {evidence.warning or 'none'}",
        "",
        "Run dry-run first, review `run-evidence.json`, then use apply mode only when approved.",
    ]
    handoff_path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return handoff_path


def create_bundle(output: Path) -> Path:
    bundle_path = output / "handoff-bundle.zip"
    with zipfile.ZipFile(bundle_path, mode="w", compression=zipfile.ZIP_DEFLATED) as archive:
        for file_path in sorted(output.iterdir()):
            if not file_path.is_file():
                continue
            if file_path.suffix.lower() in ALLOWED_BUNDLE_SUFFIXES:
                archive.write(file_path, arcname=file_path.name)
    return bundle_path


def run_toolkit(config: ToolkitConfig) -> RunEvidence:
    safe_config = validate_config(config)
    plan = build_plan(safe_config)
    changed = apply_plan(plan, safe_config.mode)
    completed_actions = tuple(
        PlannedAction(
            path=action.path,
            display_path=action.display_path,
            action=action.action,
            result="changed" if safe_config.mode == "apply" and not action.path.exists() else action.result,
        )
        for action in plan.actions
    )
    evidence = RunEvidence(
        schema_version=1,
        operator=safe_config.operator,
        mode=safe_config.mode,
        generated_at=datetime(2026, 5, 4, 12, 0, tzinfo=timezone.utc).isoformat(),
        plan_status=plan.status,
        planned_count=len(plan.actions),
        changed_count=changed,
        warning=plan.warning,
        actions=completed_actions,
    )
    write_evidence(evidence, safe_config.output)
    write_handoff(evidence, safe_config.output)
    create_bundle(safe_config.output)
    return evidence


class WorkflowToolkitTests(unittest.TestCase):
    def setUp(self) -> None:
        self.workspace = Path(".verification-temp") / "month12-toolkit"
        if self.workspace.exists():
            shutil.rmtree(self.workspace)
        self.workspace.mkdir(parents=True)
        self.generated = self.workspace / "reports" / "daily.generated"
        self.keep = self.workspace / "reports" / "important.txt"
        self.generated.parent.mkdir(parents=True)
        self.generated.write_text("synthetic generated report\n", encoding="utf-8", newline="\n")
        self.keep.write_text("keep this\n", encoding="utf-8", newline="\n")
        self.output = self.workspace / "toolkit-output"

    def tearDown(self) -> None:
        if self.workspace.exists():
            shutil.rmtree(self.workspace)

    def config(self, mode: str) -> ToolkitConfig:
        return ToolkitConfig(
            workspace=self.workspace,
            output=self.output,
            mode=mode,
            operator="Course Learner",
            limit=100,
        )

    def test_dry_run_writes_evidence_without_deleting(self) -> None:
        evidence = run_toolkit(self.config("dry-run"))
        loaded = json.loads((self.output / "run-evidence.json").read_text(encoding="utf-8"))

        self.assertEqual(evidence.mode, "dry-run")
        self.assertEqual(evidence.changed_count, 0)
        self.assertTrue(self.generated.exists())
        self.assertEqual(loaded["schema_version"], 1)
        self.assertEqual(loaded["actions"][0]["display_path"], "reports/daily.generated")

    def test_apply_deletes_only_generated_file(self) -> None:
        evidence = run_toolkit(self.config("apply"))

        self.assertEqual(evidence.changed_count, 1)
        self.assertFalse(self.generated.exists())
        self.assertTrue(self.keep.exists())

    def test_output_outside_workspace_is_blocked(self) -> None:
        bad_config = ToolkitConfig(
            workspace=self.workspace,
            output=Path(".verification-temp") / "outside-output",
            mode="dry-run",
            operator="Course Learner",
        )

        with self.assertRaises(ValueError):
            run_toolkit(bad_config)

    def test_handoff_bundle_contains_only_safe_files(self) -> None:
        run_toolkit(self.config("dry-run"))
        (self.output / ".env").write_text("SECRET=never bundle\n", encoding="utf-8", newline="\n")
        bundle = create_bundle(self.output)

        with zipfile.ZipFile(bundle) as archive:
            names = sorted(archive.namelist())

        self.assertEqual(names, ["HANDOFF.md", "run-evidence.json"])


if __name__ == "__main__":
    unittest.main()