# Workflow Planning, Safety Reviews, And Dry Runs

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a cleanup plan without mutating files.
- Validate candidate paths against a workspace boundary.
- Approve only generated files with expected suffixes.
- Apply a plan only when the mode is explicit.
- Explain how dry-run evidence protects teams.

## 🧠 Layman Explanation

A dry run is a rehearsal. The toolkit walks through the work, writes down what it would do, and stops before changing anything. Only after a human reviews the plan should the script move into apply mode.

> Key mental model: planning answers "what would happen?" while applying answers "what changed?"

## 🌍 Why This Matters

Automation that touches files must be boringly predictable. A cleanup script that deletes too much can damage reports, customer exports, or investigation evidence. A professional workflow builds a plan first, limits what can be approved, and makes destructive behavior impossible unless the operator asks for it.

This is where the Cybersecurity Agent's path boundary review, the Testing and Quality Agent's dry-run tests, and the Performance Agent's bounded scanning rules meet.

## 📚 Concept Walkthrough

| Step | Job | Safety Rule |
|---|---|---|
| scan | find candidate files | stop after a configured limit |
| review | classify files | approve generated suffixes only |
| plan | produce intended actions | no mutation allowed |
| apply | perform approved actions | only in `apply` mode |
| report | explain result | count planned and changed files |

## 💻 Code Example

```python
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
```

The example creates synthetic files inside `.verification-temp`, plans one deletion, and changes nothing because the mode is `dry-run`.

## ⚠️ Common Mistakes

- Calling `unlink()` while scanning.
- Approving files by vague name fragments instead of explicit suffix rules.
- Letting outside paths continue after one validation failure.
- Treating a partial scan as the same as a complete scan.
- Forgetting to test that dry-run mode changes zero files.

## 💡 Reminder

A plan is a promise to the operator. It should be specific enough to review and strict enough to test.

## 🧼 Clean-Code Lens

- Keep path validation in one small function.
- Store planned actions as data before applying them.
- Use a tuple for the final action list so later code cannot mutate the plan accidentally.
- Return counts from apply logic instead of printing inside it.
- Make partial scans visible in the plan status.

## 🧪 Practice Tasks

1. Add a `skip` action for files that look generated but are too large.
2. Add a `max_actions` guard separate from the scan limit.
3. Add a test that proves `important.txt` is never deleted.
4. Add a blocked status when `limit < 1`.
5. Change the plan to store display paths relative to the workspace.

## ✅ Knowledge Check

1. Why should planning avoid file mutation?
2. What makes suffix approval safer than broad text matching?
3. Why is `mode="dry-run"` checked inside `apply_plan()`?
4. What does a partial plan tell the operator?
5. Why should path validation happen before approving an action?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: scan, validate, approve, plan, apply
  WATCH: unlink during scan, outside workspace, vague suffix, partial status
  REVIEW: dry-run zero changes, apply explicit, bounded scan
END
```

## 🔗 Resources

- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)

## 🧭 Takeaways

- Dry-run planning is the core safety habit of file automation.
- Destructive behavior should require explicit mode and approved actions.
- Bounded scans and visible partial status protect performance and trust.
