# Automated Test Pipeline Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small pipeline kit for a Python project.
- Generate workflow, test, and triage artifacts safely.
- Validate the kit with standard-library tests.
- Explain the project as portfolio evidence for DevOps foundations.

## 🧠 Layman Explanation

The capstone turns the month into a practical toolkit. Instead of only talking about CI, you will generate the files a teammate needs, review the risky parts, and prove the generator works with tests.

> Key mental model: a portfolio pipeline should show both automation and judgment.

The best beginner DevOps projects are not giant cloud demos. They are small, clear systems that prove you can protect a codebase from common failure modes.

## 🌍 Why This Matters

A hiring manager or teammate wants to see more than a screenshot of green checks. They want to see that you understand commands, permissions, evidence, failure triage, and safe defaults. This capstone creates those signals in one focused project.

| Artifact | Purpose | Safety Rule |
|---|---|---|
| Workflow file | Runs required gates | Minimal permissions and timeouts |
| Test command | Blocks regressions | Returns honest exit codes |
| Triage guide | Explains failures | Uses concise evidence |
| Pipeline summary | Helps reviewers | Avoids secrets and private paths |

## 📚 Concept Walkthrough

Your capstone should generate a small `.github/workflows/python-quality.yml`, a `tools/pipeline_summary.json`, and a `docs/pipeline-triage.md`. It should also include a validator that checks the generated workflow for required gates and risky markers.

This is intentionally not a live deployment system. Production deployment adds approvals, environments, credentials, rollback plans, and monitoring. Month 05 focuses on the quality gates that come before that.

## 💻 Code Example

This capstone script creates a pipeline kit in a workspace-local folder and tests the result. It is safe to run because it does not require GitHub, Docker, cloud accounts, or network access.

```python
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
```

## ⚠️ Common Mistakes

- Building a pipeline capstone that only shows a YAML file and no review logic.
- Using absolute paths in generated summaries.
- Teaching deployment before quality gates are stable.
- Copying workflow permissions without documenting why they are needed.

## 💡 Reminder

Capstone quality comes from proof: generated files, tests, review rules, and clear handoff instructions.

## 🧼 Clean-Code Lens

- Keep generated paths relative to the project root.
- Separate generation from validation.
- Test the workflow text for required safety markers.
- Keep output folders easy to delete and recreate.

## 🧪 Practice Tasks

1. Add a `docs/release-readiness.md` file to the generated kit.
2. Add a validator rule that rejects workflow files without `pull_request`.
3. Add a test for the triage guide content.
4. Explain which parts of this capstone are automation and which parts are professional judgment.

## ✅ Knowledge Check

1. Why does the capstone generate both workflow and documentation files?
2. Why should generated summary paths be relative?
3. What risky workflow marker does the validator reject?
4. Why is deployment outside the scope of this month?
5. What makes this project useful as portfolio evidence?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: workflow, summary, triage documentation
  CONSIDER: relative paths protect portability and privacy
  WATCH: write-all, secrets echo, pull_request_target
  WATCH: quality gates before deployment automation
END
```

## 🔗 Resources

- [Official Python 3.14 `unittest` documentation](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 `json` documentation](https://docs.python.org/3.14/library/json.html)
- [GitHub Actions: Workflow syntax](https://docs.github.com/en/actions/using-workflows/workflow-syntax-for-github-actions)

## 🧭 Takeaways

- A strong pipeline capstone proves automation and review judgment together.
- Safe defaults include minimal permissions, timeouts, relative paths, and no secret output.
- Tests should validate generated DevOps files before a team depends on them.
