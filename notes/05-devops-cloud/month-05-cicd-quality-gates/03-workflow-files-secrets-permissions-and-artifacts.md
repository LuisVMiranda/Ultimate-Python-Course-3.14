# Workflow Files, Secrets, Permissions And Artifacts

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why workflow configuration is production code.
- Review secrets, permissions, triggers, and artifacts in a CI workflow.
- Generate a conservative workflow file for a Python project.
- Identify workflow settings that deserve a security review.

## 🧠 Layman Explanation

A workflow file is a recipe that tells another computer what to run. If the recipe is too powerful, too broad, or too noisy, it can leak data or run risky commands at the wrong time.

> Key mental model: a CI workflow can read code, run commands, and upload evidence, so it needs least privilege.

Most hosted CI systems use YAML for workflow configuration. YAML is human-readable, but it is still code-like enough to break production habits when copied blindly.

## 🌍 Why This Matters

Real incidents happen when a workflow prints secrets, grants broad write permissions, uploads private files, or runs unsafe commands from untrusted changes. DevOps engineers review pipelines with the same seriousness they bring to deployment scripts.

| Workflow Area | Risk | Safer Habit |
|---|---|---|
| Triggers | Runs on too many events | Start with pull request and main branch checks |
| Permissions | Token can write more than needed | Set minimal permissions explicitly |
| Secrets | Values appear in logs | Never echo secret values |
| Artifacts | Private files are uploaded | Upload bounded, reviewed outputs |

## 📚 Concept Walkthrough

A beginner-friendly CI workflow should:

- name the pipeline clearly;
- run on pull requests and main branch pushes;
- set explicit minimal permissions;
- install only required dependencies;
- run tests through one reviewed command;
- upload only safe summaries when needed.

GitHub Actions uses `permissions` to define the default token scope for a workflow or job. For a test pipeline, read-only content access is often enough. If a job needs more, add it intentionally and document why.

## 💻 Code Example

This script generates a conservative workflow file and checks it for risky strings. It avoids third-party YAML libraries by writing a small fixed template.

```python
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
```

## ⚠️ Common Mistakes

- Copying a workflow with broad token permissions.
- Using `pull_request_target` without understanding the trust boundary.
- Uploading the whole workspace as an artifact.
- Printing command environments during debugging.

## 💡 Reminder

The workflow file is part of the product. Review it before trusting it.

## 🧼 Clean-Code Lens

- Keep workflow names and step names specific.
- Pin major action versions intentionally and update them on a schedule.
- Use one test command that developers can also run locally.
- Make permissions explicit instead of relying on platform defaults.

## 🧪 Practice Tasks

1. Add a second job named `static-review` to the template.
2. Add an artifact upload step for a single safe report file.
3. Write a finding for any workflow that contains `write-all`.
4. Explain why secrets should be injected only into the step that needs them.

## ✅ Knowledge Check

1. Why are workflow files treated as production code?
2. What does least privilege mean in a CI workflow?
3. Why can artifact uploads create privacy risk?
4. What is one reason to set a job timeout?
5. Why should a team be cautious with workflow triggers?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: workflows run commands on runner machines
  CONSIDER: minimal permissions, step-scoped secrets
  WATCH: artifacts and logs can leak private files
  WATCH: broad triggers can run risky code paths
END
```

## 🔗 Resources

- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)
- [GitHub Actions: Workflow syntax](https://docs.github.com/en/actions/using-workflows/workflow-syntax-for-github-actions)
- [GitHub Actions: Security hardening](https://docs.github.com/en/actions/security-guides/security-hardening-for-github-actions)

## 🧭 Takeaways

- CI workflow files deserve review, tests, and ownership.
- Minimal permissions reduce blast radius.
- Artifacts should be small, intentional, and safe to share.
