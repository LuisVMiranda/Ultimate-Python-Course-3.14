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