# Testing, Packaging, and Portfolio Handoff

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Identify the tests a DevOps capstone needs most.
- Separate unit tests from command-level smoke tests.
- Write a portfolio handoff that explains scope, evidence, and limitations.
- Package a project without pretending it is production infrastructure.

## 🧠 Layman Explanation

The final polish of a capstone is not decoration. It is the proof that another person can understand, run, and evaluate your work.

Tests show that the tool behaves as promised. Packaging and README notes show how the tool is meant to be used. Handoff notes explain what the project proves and what it does not prove.

> Key mental model: a portfolio project should be easy for a reviewer to run and hard for them to misunderstand.

## 🌍 Why This Matters

In real DevOps work, a tool with no tests and no handoff becomes operational debt. In a job search, that same gap makes the project look like a demo instead of engineering evidence.

You do not need enterprise packaging for this capstone. You do need a clear command, deterministic fixtures, focused tests, and honest documentation.

## 📚 Concept Walkthrough

| Quality Area | What To Prove | Example Test |
|---|---|---|
| Validation | Unsafe inputs are rejected | Output cannot live inside input |
| Collection | Fixture limits are enforced | Too many resources raises an error |
| Status rules | Health decisions are stable | Failed check means unhealthy |
| Redaction | Secrets do not leak | Raw token absent from sanitized output |
| Command surface | CLI calls the right behavior | `check-config` exits cleanly |
| Handoff | Reviewer can understand scope | README states local-fixture-only behavior |

## 💻 Code Example

```python
from __future__ import annotations

import argparse
import json
import shutil
import unittest
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ProjectHandoff:
    name: str
    scope: str
    run_command: str
    evidence_files: tuple[str, ...]
    limitations: tuple[str, ...]


def render_handoff(handoff: ProjectHandoff) -> str:
    lines = [
        f"# {handoff.name}",
        "",
        "## Scope",
        handoff.scope,
        "",
        "## Run",
        f"`{handoff.run_command}`",
        "",
        "## Evidence Files",
    ]
    lines.extend(f"- `{name}`" for name in handoff.evidence_files)
    lines.extend(["", "## Limitations"])
    lines.extend(f"- {item}" for item in handoff.limitations)
    lines.append("")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="portfolio-handoff", suggest_on_error=True)
    parser.add_argument("--output", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    handoff = ProjectHandoff(
        name="Cloud Operations Toolkit",
        scope="Local-fixture DevOps capstone for reports, redaction, bundles, and tests.",
        run_command="python -m cloud_ops_toolkit run --input fixtures --output .generated",
        evidence_files=("cloud-ops-report.md", "cloud-ops-report.json", "cloud-ops-evidence.zip"),
        limitations=("Does not connect to live cloud accounts.", "Does not mutate infrastructure."),
    )
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render_handoff(handoff), encoding="utf-8")
    return 0


class HandoffTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = Path(".verification-temp/month12-lesson05")
        if self.base.exists():
            shutil.rmtree(self.base)
        self.base.mkdir(parents=True)

    def test_handoff_names_scope_and_limitations(self) -> None:
        handoff = ProjectHandoff(
            name="Cloud Operations Toolkit",
            scope="Local-fixture only.",
            run_command="python -m cloud_ops_toolkit run",
            evidence_files=("cloud-ops-report.md",),
            limitations=("No live cloud access.",),
        )
        text = render_handoff(handoff)
        self.assertIn("Local-fixture only.", text)
        self.assertIn("No live cloud access.", text)

    def test_cli_writes_handoff_file(self) -> None:
        output = self.base / "HANDOFF.md"
        exit_code = main(["--output", str(output)])
        self.assertEqual(exit_code, 0)
        payload = output.read_text(encoding="utf-8")
        self.assertIn("Cloud Operations Toolkit", payload)
        self.assertIn("Does not mutate infrastructure.", payload)


if __name__ == "__main__":
    unittest.main()
```

This example writes handoff documentation as part of the project. That may feel unusual at first, but it teaches the habit of making operational work understandable.

## ⚠️ Common Mistakes

- Writing only happy-path tests.
- Testing the CLI while leaving core functions untested.
- Claiming the project is production-ready because it has a ZIP file.
- Forgetting to document local-fixture-only behavior.
- Adding dependencies before the standard library solution is clear.

## 💡 Reminder

The best portfolio README is specific. It says what to run, what evidence appears, and what the project intentionally does not do.

## 🧼 Clean-Code Lens

- Keep tests close to the behavior they prove.
- Test rejection paths and privacy behavior.
- Make generated handoff files deterministic.
- Keep package claims modest and accurate.
- Prefer commands that work from a clean checkout.

## 🧪 Practice Tasks

1. Add a "Review Checklist" section to the handoff.
2. Add a smoke-test command example.
3. Write a test that the limitations section is never empty.
4. Add expected generated folder names to the handoff.
5. Draft three interview talking points based on the capstone.

## ✅ Knowledge Check

1. Why do rejection-path tests matter in DevOps tools?
2. What should a portfolio handoff say about limitations?
3. Why is a deterministic generated file useful?
4. What is the difference between packaging evidence and production readiness?
5. Why should core functions have tests separate from CLI tests?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: unsafe inputs, honest limitations, repeatable output
  CONSIDER: artifact evidence versus production operations, unit tests
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Python Packaging User Guide: writing pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/)
- [GitHub Docs: About READMEs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes)

## 🧭 Takeaways

- Tests and handoff notes are part of the capstone, not extras.
- Honest limitations make a project more credible.
- A reviewer should understand the project without needing a private walkthrough.
