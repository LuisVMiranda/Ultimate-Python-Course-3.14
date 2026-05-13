# Publishing Workflow Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain publishing as a sequence of evidence gates, not a single upload command.
- Separate build, test, artifact review, dry-run review, rehearsal, approval, and real publishing.
- Create a local checklist report for a fictional package.
- Explain why a dry-run checklist never means "safe to publish immediately."

## 🧠 Layman Explanation

Publishing a package is like sending a product to a public store. Before it reaches the shelf, someone checks the label, the contents, the version number, the instructions, the test results, and the approval record. The upload is only the final delivery step.

> Key mental model: publishing is the last action after evidence is reviewed, not the first action that creates confidence.

In this course, you will practice the review process locally. The scripts in this month create reports under `generated/`. They do not build, install, upload, publish, contact package indexes, read credentials, or run shell commands.

## 🌍 Why This Matters

Professional teams publish packages for coworkers, customers, automation systems, and open-source users. A rushed publish can release the wrong version, leak private files, overwrite trust, confuse installers, or make rollback difficult. Good maintainers slow down before public release and ask, "What evidence says this package is ready?"

This workflow connects earlier months: project layout, metadata, CLI entry points, artifacts, versions, documentation, dependencies, and tests all become publish evidence.

## 📚 Concept Walkthrough

| Stage | Plain Meaning | Evidence To Review |
|---|---|---|
| Build | Create release files | Wheel and source distribution exist |
| Test | Check behavior | Unit, CLI, metadata, and layout checks pass |
| Inspect | Look inside the release | Artifacts match expected package files |
| Dry-run review | Simulate the decision | Checklist explains ready or blocked |
| Rehearsal | Try the flow on a test index | TestPyPI plan exists, but no real publish here |
| Approval | Human release decision | Reviewer, version, and release notes are recorded |
| Publish | Upload to a real index | Only after all earlier gates pass |

## 💻 Code Example

Run this script from a practice folder. It writes a fictional publish workflow report under `generated/month10-workflow-mental-model/`.

```python
from dataclasses import dataclass
from pathlib import Path
import argparse
import json


@dataclass(frozen=True)
class ReleaseStage:
    name: str
    evidence: str
    complete: bool
    blocks_publish: bool


STAGES = (
    ReleaseStage("build", "wheel and source distribution recorded", True, True),
    ReleaseStage("test", "unit and CLI checks passed", True, True),
    ReleaseStage("inspect", "artifact contents reviewed", True, True),
    ReleaseStage("dry-run", "local checklist generated", True, True),
    ReleaseStage("rehearsal", "TestPyPI plan documented, no upload performed", False, False),
    ReleaseStage("approval", "release owner has not approved yet", False, True),
    ReleaseStage("publish", "production upload intentionally not attempted", False, True),
)


def build_workflow_report(stages: tuple[ReleaseStage, ...]) -> dict[str, object]:
    blocking_gaps = [
        stage.name
        for stage in stages
        if stage.blocks_publish and not stage.complete
    ]
    return {
        "workflow": [
            {
                "stage": stage.name,
                "evidence": stage.evidence,
                "complete": stage.complete,
                "blocks_publish": stage.blocks_publish,
            }
            for stage in stages
        ],
        "ready_for_real_publish": not blocking_gaps,
        "blocking_gaps": blocking_gaps,
        "local_only": True,
    }


def write_report(path: Path, report: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a local publish workflow report.")
    parser.add_argument("--output", default="generated/month10-workflow-mental-model/report.json")
    args = parser.parse_args()

    report = build_workflow_report(STAGES)
    output_path = Path(args.output)
    write_report(output_path, report)
    print(f"Wrote {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

The script exits cleanly because it successfully wrote the report. The report still says the package is not ready for real publishing because approval and publish gates are intentionally incomplete.

## ⚠️ Common Mistakes

- Treating "I can upload" as the same as "I should upload."
- Publishing before artifact inspection because tests passed.
- Skipping release notes because the code change seems small.
- Using a test index result as proof that production users are safe.
- Forgetting that approval is part of engineering quality, not bureaucracy.

## 💡 Reminder

A professional publishing workflow creates evidence first and performs the irreversible public action last.

## 🧼 Clean-Code Lens

- Model release stages as data before formatting reports.
- Keep readiness decisions separate from printing.
- Write reports to predictable local paths.
- Preserve false results instead of forcing success for a nicer demo.
- Avoid hidden credentials, package-index calls, and shell execution in teaching examples.

## 🧪 Practice Tasks

1. Add a `documentation` stage and decide whether it should block publishing.
2. Change the approval stage to complete and predict the report.
3. Add a `security-review` stage for private-marker scanning.
4. Explain why `rehearsal` does not block this local-only report.
5. Write a short release-owner checklist for a package maintainer.

## ✅ Knowledge Check

1. Why is publishing described as the last stage?
2. Which stages in the script block real publishing?
3. Why can the script succeed while the report still blocks publishing?
4. What is the difference between dry-run review and real publish?
5. Why should approval be recorded before public release?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: evidence, irreversible action, user impact
END

QUESTION 2
BEGIN
  CONSIDER: blocks_publish, incomplete stage, approval, publish
END

QUESTION 3
BEGIN
  CONSIDER: report creation, not ready, honest gate
END

QUESTION 4
BEGIN
  CONSIDER: local report, no upload, production index
END

QUESTION 5
BEGIN
  CONSIDER: accountability, release owner, traceability
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Python Packaging User Guide: Packaging and distributing projects](https://packaging.python.org/en/latest/guides/distributing-packages-using-setuptools/)

## 🧭 Takeaways

- Publishing is a workflow of evidence gates.
- A local dry-run report is useful because it can safely say "blocked."
- Real publishing belongs after build, test, inspect, documentation, approval, and release-owner review.
