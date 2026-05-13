# Release Helper CLI Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a small release helper CLI around plan, health-gate, evidence, and rollback behavior.
- Test release decisions with fake checks instead of real infrastructure.
- Refuse unsafe production apply mode.
- Write reviewable JSON and Markdown artifacts.

## 🧠 Layman Explanation

This capstone turns the month into one tool. The CLI receives release intent, validates the risky parts, runs fake checks, and writes evidence a teammate could review. It still does not deploy real code.

> Key mental model: before a tool can deploy safely, it must be able to explain, block, and roll back safely.

The goal is not to mimic a full deployment platform. The goal is to practice the engineering boundaries that real platforms need.

## 🌍 Why This Matters

Junior DevOps and platform engineers are often asked to support releases before they own full infrastructure. A portfolio-ready release helper shows that you understand deployment risk, dry-run workflows, evidence, rollback thinking, tests, and operator ergonomics.

This capstone uses the standard library so learners can focus on durable concepts: data modeling, validation, CLI design, JSON output, Markdown handoff, and tests.

## 📚 Concept Walkthrough

| Component | Responsibility | Testing Strategy |
|---|---|---|
| `ReleaseRequest` | Holds operator intent | Construct valid and invalid examples |
| `validate_request` | Blocks unsafe release inputs | Assert exact error messages |
| `run_health_gate` | Decides ready or blocked | Use fake check results |
| `write_artifacts` | Creates evidence and rollback notes | Write to a local fixture folder |
| `main` | Connects parser, validation, checks, and output | Call with fake `argv` |

The capstone keeps "apply" fake. In a later real system, the apply function would call a deployment platform behind another carefully tested boundary.

## 💻 Code Example

```python
from __future__ import annotations

import argparse
import hashlib
import json
import unittest
from dataclasses import dataclass
from pathlib import Path


ENVIRONMENTS = {"dev", "staging", "production"}


@dataclass(frozen=True)
class ReleaseRequest:
    service: str
    version: str
    environment: str
    mode: str
    rollback_version: str
    approval: str
    output_dir: Path


@dataclass(frozen=True)
class CheckResult:
    name: str
    ok: bool
    detail: str


def validate_request(request: ReleaseRequest) -> list[str]:
    errors: list[str] = []
    if not request.service.replace("-", "").isalnum():
        errors.append("service must use letters, numbers, and hyphens")
    if request.environment not in ENVIRONMENTS:
        errors.append("environment must be dev, staging, or production")
    if request.mode not in {"plan", "apply"}:
        errors.append("mode must be plan or apply")
    if request.environment == "production" and request.version == "latest":
        errors.append("production requires a pinned version")
    if request.environment == "production" and not request.rollback_version:
        errors.append("production requires a rollback version")
    if request.environment == "production" and request.mode == "apply":
        expected = f"APPROVE-{request.service}-{request.version}"
        if request.approval != expected:
            errors.append("production apply requires exact approval")
    return errors


def run_health_gate(expected_version: str, checks: list[CheckResult]) -> tuple[str, list[str]]:
    problems: list[str] = []
    for check in checks:
        if not check.ok:
            problems.append(f"{check.name}:{check.detail}")
    version_checks = [check for check in checks if check.name == "version"]
    if version_checks and version_checks[0].detail != expected_version:
        problems.append("version:unexpected artifact")
    if problems:
        return "blocked", problems
    return "ready", []


def build_evidence(
    request: ReleaseRequest,
    status: str,
    checks: list[CheckResult],
    problems: list[str],
) -> dict[str, object]:
    return {
        "service": request.service,
        "version": request.version,
        "environment": request.environment,
        "mode": request.mode,
        "status": status,
        "checks": [{"name": check.name, "ok": check.ok} for check in checks],
        "problems": problems,
        "rollback_version": request.rollback_version,
    }


def write_artifacts(evidence: dict[str, object], output_dir: Path) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(evidence, indent=2, sort_keys=True)
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]
    evidence_with_hash = dict(evidence)
    evidence_with_hash["evidence_hash"] = digest

    evidence_path = output_dir / "release-evidence.json"
    evidence_path.write_text(
        json.dumps(evidence_with_hash, indent=2, sort_keys=True),
        encoding="utf-8",
    )

    rollback_path = output_dir / "rollback-note.md"
    rollback_path.write_text(
        "\n".join(
            [
                "# Rollback Note",
                "",
                f"- Service: {evidence['service']}",
                f"- Current version: {evidence['version']}",
                f"- Rollback version: {evidence['rollback_version'] or 'not provided'}",
                f"- Status: {evidence['status']}",
                "",
                "Operator checklist:",
                "1. Confirm incident commander approval.",
                "2. Promote the rollback version through the normal release path.",
                "3. Re-run smoke checks and attach the new evidence.",
            ]
        ),
        encoding="utf-8",
    )
    return evidence_path, rollback_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="release-helper")
    parser.add_argument("--service", required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--environment", choices=sorted(ENVIRONMENTS), required=True)
    parser.add_argument("--mode", choices=["plan", "apply"], default="plan")
    parser.add_argument("--rollback-version", default="")
    parser.add_argument("--approval", default="")
    parser.add_argument("--output-dir", default=".verification-temp/month09-release-helper")
    return parser


def request_from_args(argv: list[str]) -> ReleaseRequest:
    args = build_parser().parse_args(argv)
    return ReleaseRequest(
        service=args.service,
        version=args.version,
        environment=args.environment,
        mode=args.mode,
        rollback_version=args.rollback_version,
        approval=args.approval,
        output_dir=Path(args.output_dir),
    )


def run_release_helper(argv: list[str], checks: list[CheckResult]) -> int:
    request = request_from_args(argv)
    validation_errors = validate_request(request)
    if validation_errors:
        evidence = build_evidence(request, "blocked", checks, validation_errors)
        write_artifacts(evidence, request.output_dir)
        return 2

    status, problems = run_health_gate(request.version, checks)
    if request.mode == "plan" and status == "ready":
        status = "planned"
    evidence = build_evidence(request, status, checks, problems)
    write_artifacts(evidence, request.output_dir)
    return 0 if status in {"planned", "ready"} else 3


class ReleaseHelperTests(unittest.TestCase):
    def test_production_apply_requires_exact_approval(self) -> None:
        request = ReleaseRequest(
            service="orders-api",
            version="2026.05.04",
            environment="production",
            mode="apply",
            rollback_version="2026.04.28",
            approval="wrong",
            output_dir=Path("unused"),
        )
        self.assertIn("production apply requires exact approval", validate_request(request))

    def test_health_gate_blocks_failed_check(self) -> None:
        status, problems = run_health_gate(
            "2026.05.04",
            [CheckResult("startup", False, "process did not answer")],
        )
        self.assertEqual(status, "blocked")
        self.assertEqual(problems, ["startup:process did not answer"])

    def test_plan_mode_writes_evidence(self) -> None:
        output_dir = Path(".verification-temp/month09-capstone-test")
        exit_code = run_release_helper(
            [
                "--service", "orders-api",
                "--version", "2026.05.04",
                "--environment", "staging",
                "--output-dir", str(output_dir),
            ],
            [CheckResult("version", True, "2026.05.04")],
        )
        self.assertEqual(exit_code, 0)
        evidence = json.loads((output_dir / "release-evidence.json").read_text(encoding="utf-8"))
        self.assertEqual(evidence["status"], "planned")
        self.assertIn("evidence_hash", evidence)


if __name__ == "__main__":
    unittest.main()
```

The tests prove the important behavior: production apply mode needs exact approval, failed checks block release readiness, and plan mode writes evidence.

## ⚠️ Common Mistakes

- Adding real deployment commands before the planning and blocking behavior is tested.
- Writing evidence only when everything succeeds.
- Treating rollback notes as optional for production releases.
- Letting check details contain unredacted URLs, tokens, or customer records.
- Returning the same exit code for blocked, failed, and successful releases.

## 💡 Reminder

The capstone is complete when the release helper can preview, block, explain, and record decisions. Real deployment integration comes later.

## 🧼 Clean-Code Lens

- Keep `run_release_helper` small by delegating validation, health checks, and artifact writing.
- Pass fake checks into the runner instead of calling real services inside tests.
- Keep evidence status values predictable.
- Use stable artifact names so teammates know where to look.
- Make unsafe production paths harder to trigger than safe preview paths.

## 🧪 Practice Tasks

1. Add a `rolled_back` mode that writes rollback evidence without pretending a new deployment happened.
2. Add redaction for check details before they are written to evidence.
3. Add an exit-code table to the generated Markdown note.
4. Add a test that blocks production `latest` releases.
5. Add a fake smoke test for a critical endpoint and decide whether it is required.

## ✅ Knowledge Check

1. Why does the capstone inject fake `CheckResult` objects instead of calling real endpoints?
2. What does exit code `2` represent in this design?
3. Why should blocked releases still write evidence?
4. What makes the approval token exact rather than generic?
5. Which function would you change first to redact check details?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: fake checks, deterministic tests, validation blocked
  CONSIDER: exact service and version approval token
  CONSIDER: build_evidence or pre-write redaction
  WATCH: never add real deploy commands before boundaries are tested
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Google SRE Book: Release Engineering](https://sre.google/sre-book/release-engineering/)

## 🧭 Takeaways

- A useful release helper starts as a safety and evidence tool.
- Tests should cover unsafe approval paths before any real deployment integration exists.
- Rollback thinking turns deployment scripts into operational tools.

