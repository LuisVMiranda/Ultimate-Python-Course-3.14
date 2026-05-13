# Regression Suites For Automation Workflows

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a regression test protects.
- Build a small suite around an automation workflow contract.
- Test report schemas, idempotency, and blocked behavior.
- Keep tests fast enough for every change.
- Choose focused cases instead of testing every possible permutation.

## 🧠 Layman Explanation

A regression suite is a checklist that catches old mistakes before they return. If a script once sent duplicate alerts or wrote a report without required fields, a regression test keeps that mistake from quietly coming back later.

> Key mental model: every automation bug that could hurt real work should become a small repeatable test.

## 🌍 Why This Matters

Automation scripts evolve. A teammate adds a new output field, changes a retry rule, or refactors path handling. Without regression tests, a previously fixed safety rule can disappear. Professional automation suites protect the workflow contract: inputs, decisions, side effects, evidence, and failure behavior.

## 📚 Concept Walkthrough

| Regression Target | What It Protects | Example Assertion |
|---|---|---|
| Report schema | Downstream readers | `schema_version` is present |
| Idempotency | Safe reruns | same input produces same fingerprint |
| Blocked path | Safety guard | outside paths never apply |
| Failure evidence | Debugging | report explains why run failed |
| Runtime scope | Developer feedback | suite finishes quickly |

A good regression suite is not a giant pile of tests. It is a curated set of cases for behavior that must not drift.

## 💻 Code Example

```python
from __future__ import annotations

import hashlib
import json
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class WorkflowInput:
    workspace: Path
    records: tuple[str, ...]


@dataclass(frozen=True)
class WorkflowReport:
    status: str
    processed_records: int
    fingerprint: str
    schema_version: int = 1


def fingerprint_records(records: tuple[str, ...]) -> str:
    payload = "\n".join(sorted(records)).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def run_report_workflow(workflow_input: WorkflowInput) -> WorkflowReport:
    workspace = workflow_input.workspace.resolve()
    if workspace.anchor == str(workspace):
        return WorkflowReport("blocked", 0, fingerprint_records(()))
    if any(record.strip() == "" for record in workflow_input.records):
        return WorkflowReport("blocked", 0, fingerprint_records(workflow_input.records))
    return WorkflowReport(
        status="ready",
        processed_records=len(workflow_input.records),
        fingerprint=fingerprint_records(workflow_input.records),
    )


def serialize_report(report: WorkflowReport) -> str:
    return json.dumps(asdict(report), indent=2, sort_keys=True)


class RegressionSuiteTests(unittest.TestCase):
    def test_report_schema_keeps_required_fields(self) -> None:
        report = run_report_workflow(
            WorkflowInput(Path(".verification-temp") / "month11-regression", ("alpha", "beta"))
        )
        loaded = json.loads(serialize_report(report))

        self.assertEqual(loaded["schema_version"], 1)
        self.assertEqual(loaded["status"], "ready")
        self.assertIn("fingerprint", loaded)

    def test_fingerprint_is_stable_for_same_records_in_different_order(self) -> None:
        first = run_report_workflow(WorkflowInput(Path(".verification-temp") / "month11-regression", ("a", "b")))
        second = run_report_workflow(WorkflowInput(Path(".verification-temp") / "month11-regression", ("b", "a")))

        self.assertEqual(first.fingerprint, second.fingerprint)

    def test_blank_record_regression_stays_blocked(self) -> None:
        report = run_report_workflow(
            WorkflowInput(Path(".verification-temp") / "month11-regression", ("alpha", " "))
        )

        self.assertEqual(report.status, "blocked")
        self.assertEqual(report.processed_records, 0)


if __name__ == "__main__":
    unittest.main()
```

This suite protects a few important contracts: the report schema stays readable, fingerprints stay stable, and invalid records do not slip into processed output.

## ⚠️ Common Mistakes

- Adding many brittle tests for implementation details.
- Forgetting to test the exact bug that was fixed.
- Letting report schemas change without a test failure.
- Making regression suites slow by using real sleeps, networks, or huge folders.
- Treating idempotency as a comment instead of an assertion.

## 💡 Reminder

When an automation bug is fixed, keep a test that would fail if the bug returned.

## 🧼 Clean-Code Lens

- Test public workflow contracts instead of private helper order.
- Keep fixtures small and named after the behavior they protect.
- Use stable hashes only for non-secret test data.
- Add schema versions to machine-readable reports.
- Prefer a few high-value regression tests over broad unfocused coverage.

## 🧪 Practice Tasks

1. Add a regression test for duplicate records.
2. Add a `warning` field to the report and assert it exists.
3. Add a test that proves empty input is skipped rather than ready.
4. Add a case name comment explaining which prior bug each test protects.
5. Measure whether the suite still feels fast enough to run after every edit.

## ✅ Knowledge Check

1. What does a regression test protect?
2. Why should report schemas be tested?
3. Why does the fingerprint sort records before hashing?
4. What makes a regression test brittle?
5. Why should automation regression tests avoid real networks and sleeps?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: schema_version, stable fingerprint, blocked invalid input, fast suite
  WATCH: private implementation detail, slow dependency, missing bug case
  REVIEW: ready report, repeated order, blank record regression
END
```

## 🔗 Resources

- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 `hashlib` documentation](https://docs.python.org/3.14/library/hashlib.html)
- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)

## 🧭 Takeaways

- Regression tests turn past bugs into permanent safety checks.
- Automation suites should protect report contracts and rerun behavior.
- Fast focused tests are more useful than slow tests that developers avoid.
