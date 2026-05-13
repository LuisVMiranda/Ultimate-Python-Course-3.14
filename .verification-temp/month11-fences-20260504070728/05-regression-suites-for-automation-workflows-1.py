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
