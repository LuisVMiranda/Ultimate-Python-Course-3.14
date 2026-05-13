# Risk Models For Testing Automation

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why automation tests need a risk model before code is written.
- Classify side effects by blast radius.
- Separate planning behavior from applying behavior.
- Design tests for dry-run, apply, blocked, and evidence paths.
- Spot common automation test gaps before they reach real users.

## 🧠 Layman Explanation

Testing automation is like practicing a warehouse move with empty boxes before moving real inventory. You want to know which shelves the worker would touch, which labels they would print, and which doors they would open before anything valuable moves.

> Key mental model: before testing automation, list what the script can change, who could be affected, and how you would prove it stayed inside the safe area.

## 🌍 Why This Matters

Automation scripts often touch files, reports, email, APIs, scheduled jobs, shell commands, and team workflows. A small bug can overwrite a folder, resend private alerts, duplicate a payment-like report, or hide useful evidence. Professional teams expect automation tests to prove that dangerous paths are blocked and normal paths are repeatable.

This lesson uses the Automation and Scripting Agent's dry-run-first mindset, the Cybersecurity Agent's side-effect review, the Testing and Quality Agent's boundary testing discipline, and the Performance Agent's preference for fast, focused tests.

## 📚 Concept Walkthrough

| Risk Area | Plain Meaning | Example Test Question |
|---|---|---|
| Side effect | Something outside memory changes | Did the script write only the expected report? |
| Blast radius | How much damage a mistake can cause | Could this path delete a whole drive? |
| Dry run | A preview that does not mutate | Does preview match apply intent? |
| Apply gate | Explicit permission for mutation | Is apply impossible by accident? |
| Evidence | Proof of what happened | Can a teammate audit the run later? |

A good risk model starts with nouns and verbs:

| Noun | Risky Verb | Safer Test Boundary |
|---|---|---|
| File | delete, move, overwrite | fake manifest or sandbox folder |
| Email | send, attach, disclose | fake transport |
| API | update, retry, charge-like call | fake client |
| Clock | wait, schedule, expire | injected timestamp |
| Shell command | execute, inherit secrets | fake runner |

## 💻 Code Example

```python
from __future__ import annotations

import unittest
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class CleanupRequest:
    workspace: Path
    stale_days: int
    apply: bool = False


@dataclass(frozen=True)
class CleanupPlan:
    status: str
    files_to_remove: tuple[Path, ...]
    reason: str


def build_cleanup_plan(request: CleanupRequest, files: tuple[Path, ...]) -> CleanupPlan:
    if request.stale_days < 1:
        return CleanupPlan("blocked", (), "stale_days must be positive")

    workspace = request.workspace.resolve()
    if workspace.anchor == str(workspace):
        return CleanupPlan("blocked", (), "refusing filesystem root")

    approved: list[Path] = []
    for file_path in files:
        resolved = file_path.resolve()
        if not resolved.is_relative_to(workspace):
            return CleanupPlan("blocked", (), "file outside workspace")
        if resolved.name.endswith(".tmp"):
            approved.append(resolved)

    status = "ready-to-apply" if request.apply else "dry-run"
    return CleanupPlan(status, tuple(approved), "safe preview built")


class RiskModelTests(unittest.TestCase):
    def test_dry_run_does_not_need_apply_permission(self) -> None:
        workspace = Path(".verification-temp") / "month11-risk"
        files = (workspace / "cache.tmp", workspace / "keep.txt")

        plan = build_cleanup_plan(CleanupRequest(workspace, stale_days=7), files)

        self.assertEqual(plan.status, "dry-run")
        self.assertEqual(len(plan.files_to_remove), 1)

    def test_apply_has_explicit_status(self) -> None:
        workspace = Path(".verification-temp") / "month11-risk"
        files = (workspace / "cache.tmp",)

        plan = build_cleanup_plan(CleanupRequest(workspace, stale_days=7, apply=True), files)

        self.assertEqual(plan.status, "ready-to-apply")

    def test_outside_file_blocks_whole_plan(self) -> None:
        workspace = Path(".verification-temp") / "month11-risk"
        outside = Path(".verification-temp") / "other" / "cache.tmp"

        plan = build_cleanup_plan(CleanupRequest(workspace, stale_days=7), (outside,))

        self.assertEqual(plan.status, "blocked")
        self.assertEqual(plan.files_to_remove, ())


if __name__ == "__main__":
    unittest.main()
```

The example does not delete anything. It proves the decision layer first. Once the decision layer is trustworthy, later tests can check the apply layer in a sandbox.

## ⚠️ Common Mistakes

- Testing only the happy path where every file is safe.
- Combining planning and deleting in one function.
- Treating dry-run output as a message instead of a testable data contract.
- Forgetting that a blocked plan should usually block the whole run.
- Using real private folders as test fixtures.

## 💡 Reminder

If a script can mutate the outside world, first test the plan it would follow without performing the mutation.

## 🧼 Clean-Code Lens

- Keep risk checks near the boundary where user input becomes action.
- Return structured plans instead of plain strings.
- Make apply permission explicit and visible in tests.
- Prefer all-or-nothing blocking when mixed safe and unsafe inputs appear.
- Keep path validation separate from file deletion, sending, or API updates.

## 🧪 Practice Tasks

1. Add a `max_files` limit and block plans that exceed it.
2. Add a `reason` that says how many files matched during dry run.
3. Add a test for `stale_days=0`.
4. Add a rule that only removes files inside a `cache` folder.
5. Write a short risk table for an automation script that emails daily reports.

## ✅ Knowledge Check

1. What is the difference between a side effect and a decision?
2. Why should dry-run output be structured?
3. Why does the example block the whole plan when one file is outside the workspace?
4. What risk does `workspace.anchor == str(workspace)` address?
5. Why is `apply` part of the request instead of a hidden global setting?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: side effects, blast radius, dry-run plan, apply gate
  WATCH: root paths, outside paths, hidden mutation, private fixtures
  REVIEW: blocked branch, dry-run branch, apply branch, evidence wording
END
```

## 🔗 Resources

- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 `dataclasses` documentation](https://docs.python.org/3.14/library/dataclasses.html)

## 🧭 Takeaways

- Automation tests should begin with a risk model.
- Planning functions are easier and safer to test than mutation-heavy functions.
- A professional test suite proves blocked behavior, not only successful behavior.
