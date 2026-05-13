from dataclasses import dataclass, asdict
from pathlib import Path
import json
import shutil
import unittest


WORKFLOW_TEXT = """name: Python quality gates

on:
  pull_request:
  push:
    branches: [main]

permissions:
  contents: read

jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - name: Check out repository
        uses: actions/checkout@v4
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.14"
      - name: Run unit tests
        run: python -m unittest discover
"""


@dataclass(frozen=True)
class PipelineSummary:
    project_name: str
    required_gates: list[str]
    workflow_path: str
    triage_doc: str


def reset_output(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True)


def write_pipeline_kit(root: Path, project_name: str) -> PipelineSummary:
    workflow = root / ".github" / "workflows" / "python-quality.yml"
    docs = root / "docs"
    tools = root / "tools"
    workflow.parent.mkdir(parents=True, exist_ok=True)
    docs.mkdir(parents=True, exist_ok=True)
    tools.mkdir(parents=True, exist_ok=True)

    workflow.write_text(WORKFLOW_TEXT, encoding="utf-8")
    triage = docs / "pipeline-triage.md"
    triage.write_text(
        "# Pipeline Triage\n\n"
        "- Start with the failed gate name.\n"
        "- Read the command and exit code.\n"
        "- Check whether the failure is deterministic.\n"
        "- Do not paste secrets or full environment output into tickets.\n",
        encoding="utf-8",
    )
    summary = PipelineSummary(
        project_name=project_name,
        required_gates=["unit-tests", "workflow-review"],
        workflow_path=str(workflow.relative_to(root)),
        triage_doc=str(triage.relative_to(root)),
    )
    (tools / "pipeline_summary.json").write_text(
        json.dumps(asdict(summary), indent=2, sort_keys=True),
        encoding="utf-8",
    )
    return summary


def validate_workflow(text: str) -> list[str]:
    findings: list[str] = []
    required = ["contents: read", "timeout-minutes:", "python -m unittest discover"]
    for marker in required:
        if marker not in text:
            findings.append(f"missing required marker: {marker}")
    risky = ["permissions: write-all", "echo ${{ secrets.", "pull_request_target"]
    for marker in risky:
        if marker in text:
            findings.append(f"risky marker present: {marker}")
    return findings


class PipelineKitTests(unittest.TestCase):
    def test_generated_workflow_is_conservative(self) -> None:
        root = Path(".verification-temp") / "pipeline-capstone"
        reset_output(root)
        summary = write_pipeline_kit(root, "support-service")
        workflow_text = (root / summary.workflow_path).read_text(encoding="utf-8")
        self.assertEqual(validate_workflow(workflow_text), [])
        self.assertIn("unit-tests", summary.required_gates)

    def test_summary_uses_relative_paths(self) -> None:
        root = Path(".verification-temp") / "pipeline-capstone-summary"
        reset_output(root)
        write_pipeline_kit(root, "support-service")
        payload = json.loads((root / "tools" / "pipeline_summary.json").read_text(encoding="utf-8"))
        self.assertFalse(Path(payload["workflow_path"]).is_absolute())
        self.assertFalse(Path(payload["triage_doc"]).is_absolute())


if __name__ == "__main__":
    unittest.main()