from __future__ import annotations

import argparse
import json
import re
import shutil
import unittest
from dataclasses import dataclass
from pathlib import Path


SECRET_KEYS = ("TOKEN", "SECRET", "PASSWORD", "API_KEY")
ALLOWED_COMMANDS = {"python", "pytest", "ruff"}
BLOCKED_COMMAND_TEXT = (";", "&&", "||", "|", "`", "$(", ">", "<")
EXPECTED_PACKAGES = {"pytest", "ruff", "requests"}


@dataclass(frozen=True)
class Finding:
    category: str
    severity: str
    message: str
    evidence: str


def has_shell_syntax(value: str) -> bool:
    return any(token in value for token in BLOCKED_COMMAND_TEXT)


def redact(value: str) -> str:
    if len(value) <= 4:
        return "<redacted>"
    return value[:2] + "...<redacted>..." + value[-2:]


def review_env(path: Path) -> list[Finding]:
    findings: list[Finding] = []
    if not path.exists():
        return [Finding("secrets", "medium", "environment review file is missing", str(path))]
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if "=" not in line or line.strip().startswith("#"):
            continue
        key, value = line.split("=", 1)
        if any(keyword in key.upper() for keyword in SECRET_KEYS):
            findings.append(
                Finding(
                    "secrets",
                    "high",
                    f"secret-like key found: {key}",
                    f"line {line_number}: {key}={redact(value)}",
                )
            )
    return findings


def review_command_plan(path: Path, workspace: Path) -> list[Finding]:
    if not path.exists():
        return [Finding("commands", "medium", "command plan is missing", str(path))]
    payload = json.loads(path.read_text(encoding="utf-8"))
    command = str(payload.get("command", ""))
    args = [str(item) for item in payload.get("args", [])]
    working_dir = (workspace / str(payload.get("working_dir", "."))).resolve()
    root = workspace.resolve()
    findings: list[Finding] = []
    if command not in ALLOWED_COMMANDS:
        findings.append(Finding("commands", "high", f"command not allowlisted: {command}", path.name))
    for arg in args:
        if has_shell_syntax(arg):
            findings.append(Finding("commands", "high", "argument contains shell syntax", arg))
    if working_dir != root and root not in working_dir.parents:
        findings.append(Finding("commands", "high", "working directory escapes review folder", str(working_dir)))
    timeout = int(payload.get("timeout_seconds", 0))
    if timeout < 1 or timeout > 120:
        findings.append(Finding("commands", "medium", "timeout must be between 1 and 120 seconds", str(timeout)))
    return findings


def review_requirements(path: Path) -> list[Finding]:
    if not path.exists():
        return [Finding("dependencies", "medium", "requirements file is missing", str(path))]
    findings: list[Finding] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        cleaned = line.strip()
        if not cleaned or cleaned.startswith("#"):
            continue
        name = re.split(r"[=<>!~\s]", cleaned, maxsplit=1)[0].lower().replace("_", "-")
        if name not in EXPECTED_PACKAGES:
            findings.append(Finding("dependencies", "high", f"unexpected package: {name}", f"line {line_number}"))
        if "==" not in cleaned:
            findings.append(Finding("dependencies", "medium", f"dependency is not pinned: {name}", f"line {line_number}"))
    return findings


def review_policy(path: Path) -> list[Finding]:
    if not path.exists():
        return [Finding("permissions", "medium", "policy file is missing", str(path))]
    payload = json.loads(path.read_text(encoding="utf-8"))
    actions = {str(action) for action in payload.get("actions", [])}
    resources = {str(resource) for resource in payload.get("resources", [])}
    findings: list[Finding] = []
    if "*" in actions:
        findings.append(Finding("permissions", "high", "wildcard action is too broad", "actions: *"))
    if any(action.endswith(".delete") for action in actions):
        findings.append(Finding("permissions", "medium", "delete action needs explicit approval", ", ".join(sorted(actions))))
    if "*" in resources:
        findings.append(Finding("permissions", "medium", "resource wildcard needs review", "resources: *"))
    return findings


def review_evidence(path: Path) -> list[Finding]:
    if not path.exists():
        return [Finding("evidence", "low", "evidence file is missing", str(path))]
    payload = json.loads(path.read_text(encoding="utf-8"))
    missing = [field for field in ("owner", "ticket", "review_date") if not payload.get(field)]
    return [
        Finding("evidence", "low", f"missing evidence field: {field}", path.name)
        for field in missing
    ]


def run_review(input_dir: Path, output_dir: Path) -> list[Finding]:
    input_root = input_dir.resolve()
    output_root = output_dir.resolve()
    if output_root == input_root or input_root in output_root.parents:
        raise ValueError("output directory must not be the input directory or inside it")

    findings: list[Finding] = []
    findings.extend(review_env(input_root / ".env.review"))
    findings.extend(review_command_plan(input_root / "command-plan.json", input_root))
    findings.extend(review_requirements(input_root / "requirements.txt"))
    findings.extend(review_policy(input_root / "policy.json"))
    findings.extend(review_evidence(input_root / "evidence.json"))

    if output_root.exists():
        shutil.rmtree(output_root)
    output_root.mkdir(parents=True)
    findings_payload = [finding.__dict__ for finding in findings]
    (output_root / "findings.json").write_text(
        json.dumps(findings_payload, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    (output_root / "least-privilege-review.md").write_text(
        render_markdown(findings),
        encoding="utf-8",
    )
    return findings


def render_markdown(findings: list[Finding]) -> str:
    lines = ["# Least-Privilege Review", ""]
    if not findings:
        lines.append("No findings detected in the local review fixtures.")
    else:
        lines.append("| Severity | Category | Message | Evidence |")
        lines.append("|---|---|---|---|")
        for finding in findings:
            lines.append(f"| {finding.severity} | {finding.category} | {finding.message} | {finding.evidence} |")
    lines.extend(["", "Reminder: this report is local evidence, not a guarantee that live systems are secure.", ""])
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="least-privilege-review", suggest_on_error=True)
    parser.add_argument("--input-dir", required=True)
    parser.add_argument("--output-dir", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    run_review(Path(args.input_dir), Path(args.output_dir))
    return 0


class LeastPrivilegeReviewTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = Path(".verification-temp/month11-capstone")
        self.input_dir = self.base / "input"
        self.output_dir = self.base / "output"
        if self.base.exists():
            shutil.rmtree(self.base)
        self.input_dir.mkdir(parents=True)
        (self.input_dir / ".env.review").write_text("DEPLOY_TOKEN=abc123secret\nREGION=us-east-1\n", encoding="utf-8")
        (self.input_dir / "command-plan.json").write_text(
            json.dumps({"command": "python", "args": ["-m", "unittest"], "working_dir": ".", "timeout_seconds": 30}),
            encoding="utf-8",
        )
        (self.input_dir / "requirements.txt").write_text("pytest==8.3.0\nhelperlib>=1.0\n", encoding="utf-8")
        (self.input_dir / "policy.json").write_text(
            json.dumps({"actions": ["service.read", "*"], "resources": ["*"]}),
            encoding="utf-8",
        )
        (self.input_dir / "evidence.json").write_text(
            json.dumps({"owner": "platform", "ticket": "SEC-101", "review_date": ""}),
            encoding="utf-8",
        )

    def test_review_writes_reports_and_redacts_secret(self) -> None:
        findings = run_review(self.input_dir, self.output_dir)
        self.assertGreaterEqual(len(findings), 4)
        report = (self.output_dir / "least-privilege-review.md").read_text(encoding="utf-8")
        self.assertIn("wildcard action", report)
        self.assertNotIn("abc123secret", report)
        self.assertTrue((self.output_dir / "findings.json").exists())

    def test_command_plan_rejects_shell_syntax(self) -> None:
        (self.input_dir / "command-plan.json").write_text(
            json.dumps({"command": "python", "args": ["deploy.py; rm -rf data"], "working_dir": ".", "timeout_seconds": 30}),
            encoding="utf-8",
        )
        findings = run_review(self.input_dir, self.output_dir)
        self.assertTrue(any(finding.category == "commands" and finding.severity == "high" for finding in findings))

    def test_output_cannot_live_inside_input(self) -> None:
        with self.assertRaises(ValueError):
            run_review(self.input_dir, self.input_dir / "nested-output")


if __name__ == "__main__":
    unittest.main()