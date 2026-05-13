# Team-Ready Workflow Toolkit Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Assemble a small automation toolkit from validated configuration, planning, applying, evidence, and packaging parts.
- Test dry-run, apply, blocked output, evidence, and bundle behavior.
- Keep destructive behavior behind explicit apply mode.
- Produce portfolio-ready artifacts that a teammate can inspect.
- Explain the tradeoffs and limits of the toolkit honestly.

## 🧠 Layman Explanation

This capstone is the final workshop build. The toolkit inspects one approved workspace, finds generated report files, plans cleanup, optionally applies cleanup, writes evidence, creates a handoff note, and bundles safe handoff files. The tests prove that the tool behaves before anyone trusts it with real work.

> Key mental model: team-ready automation is not one clever script; it is a small system with boundaries, evidence, and proof.

## 🌍 Why This Matters

This project is portfolio-friendly because it mirrors real internal tooling work. It touches files, uses a command contract, creates evidence, avoids private data, supports dry-run review, and includes tests around risky behavior. Those are the habits hiring teams expect from developers who automate office, QA, support, operations, or data-cleanup workflows.

This capstone combines:

- the Automation and Scripting Agent's safe rerun workflow;
- the Testing and Quality Agent's test coverage around side effects;
- the Cybersecurity Agent's path, privacy, and secret-handling safeguards;
- the Performance and Concurrency Agent's bounded scan expectations;
- the Packaging and Distribution Agent's handoff usability review;
- the Proofreading and Learning Experience Agent's clear beginner-facing explanation.

## 📚 Concept Walkthrough

| Toolkit Part | Responsibility | Test Evidence |
|---|---|---|
| `ToolkitConfig` | validated run settings | outside output is blocked |
| `build_plan` | finds generated files safely | dry-run plans without deleting |
| `apply_plan` | changes approved files only | apply deletes generated files only |
| `write_evidence` | records run result | JSON schema is asserted |
| `write_handoff` | gives operator next steps | Markdown file exists |
| `create_bundle` | packages safe handoff files | ZIP excludes unrelated files |

## 💻 Code Example

```python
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
```

The capstone intentionally stays small. It does not try to become a full packaging system, scheduler, or background service. It proves the behavior that matters most for this realm: safe inputs, dry-run first, explicit apply mode, useful evidence, and inspectable handoff artifacts.

## ⚠️ Common Mistakes

- Adding too many features before the safety path is proven.
- Letting output folders get scanned as cleanup input.
- Creating reports but never testing their schema.
- Bundling secrets or private raw inputs.
- Saying "team-ready" without a handoff note or tests.

## 💡 Reminder

A strong capstone is not the biggest project. It is the clearest project that proves professional habits under realistic constraints.

## 🧼 Clean-Code Lens

- Keep configuration validation separate from scanning.
- Keep planning and applying separate.
- Make generated evidence deterministic for tests.
- Exclude output folders from cleanup scans.
- Package only approved handoff artifacts.
- Keep the portfolio README honest about limitations.

## 🧪 Practice Tasks

1. Add a `README.md` generator for the output folder.
2. Add a `tool_version` field to `RunEvidence`.
3. Add a test for `mode="preview"` raising `ValueError`.
4. Add a scan-limit test that produces `plan_status="partial"`.
5. Write a portfolio README section explaining why the tool avoids live services.

## ✅ Knowledge Check

1. Why does the capstone validate output inside the workspace?
2. Why does `build_plan()` skip files in the output folder?
3. What makes the dry-run test more important than the apply test?
4. Why does the ZIP bundle exclude `.env` files?
5. What limitation should the portfolio README mention honestly?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: ToolkitConfig, build_plan, apply_plan, RunEvidence, bundle
  WATCH: output outside workspace, output scan loop, secrets, untested schema
  REVIEW: dry-run, apply, blocked output, JSON evidence, ZIP contents
END
```

## 🔗 Resources

- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 `zipfile` documentation](https://docs.python.org/3.14/library/zipfile.html)
- [Official Python 3.14 `argparse` documentation](https://docs.python.org/3.14/library/argparse.html)

## 🧭 Takeaways

- Team-ready automation combines clear inputs, guarded side effects, evidence, tests, and handoff materials.
- Dry-run behavior is the trust foundation for destructive tools.
- Portfolio projects should state their boundaries and prove their safety claims.
