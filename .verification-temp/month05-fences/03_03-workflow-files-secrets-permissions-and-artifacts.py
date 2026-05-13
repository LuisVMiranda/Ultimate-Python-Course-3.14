from pathlib import Path


WORKFLOW = """name: Python quality gates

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


def write_workflow(root: Path) -> Path:
    path = root / ".github" / "workflows" / "python-quality.yml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(WORKFLOW, encoding="utf-8")
    return path


def review_workflow(text: str) -> list[str]:
    findings: list[str] = []
    risky_markers = ["permissions: write-all", "echo ${{ secrets.", "pull_request_target"]
    for marker in risky_markers:
        if marker in text:
            findings.append(f"REVIEW: risky workflow marker found: {marker}")
    if "timeout-minutes:" not in text:
        findings.append("REVIEW: add a job timeout")
    if "contents: read" not in text:
        findings.append("REVIEW: set minimal contents permission")
    return findings or ["OK: workflow template is conservative"]


if __name__ == "__main__":
    workflow_path = write_workflow(Path("generated-pipeline"))
    for finding in review_workflow(workflow_path.read_text(encoding="utf-8")):
        print(finding)