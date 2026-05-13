from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import unittest
import zipfile
from dataclasses import dataclass
from pathlib import Path


APPROVED_BUNDLE_FILES = {
    "cloud-ops-report.md",
    "cloud-ops-report.json",
    "sanitized-run.log",
    "manifest.json",
}

SECRET_PATTERNS = [
    re.compile(r"(?i)((?:token|secret|password|api_key)=)([^\s]+)"),
    re.compile(r"(?i)(authorization:\s*bearer\s+)([^\s]+)"),
]


@dataclass(frozen=True)
class ToolkitConfig:
    environment: str
    service_name: str
    timeout_seconds: int
    max_resources: int


@dataclass(frozen=True)
class Resource:
    resource_id: str
    kind: str
    owner: str
    public: bool


@dataclass(frozen=True)
class HealthCheck:
    name: str
    ok: bool
    latency_ms: int


@dataclass(frozen=True)
class Finding:
    severity: str
    category: str
    message: str
    evidence: str


def redact_text(text: str) -> str:
    redacted = text
    for pattern in SECRET_PATTERNS:
        redacted = pattern.sub(lambda match: f"{match.group(1)}<redacted>", redacted)
    return redacted


def load_config(path: Path) -> ToolkitConfig:
    payload = json.loads(path.read_text(encoding="utf-8"))
    config = ToolkitConfig(
        environment=str(payload.get("environment", "")),
        service_name=str(payload.get("service_name", "")),
        timeout_seconds=int(payload.get("timeout_seconds", 0)),
        max_resources=int(payload.get("max_resources", 0)),
    )
    errors = validate_config(config)
    if errors:
        raise ValueError("; ".join(errors))
    return config


def validate_config(config: ToolkitConfig) -> list[str]:
    errors: list[str] = []
    if config.environment not in {"dev", "staging", "prod-preview"}:
        errors.append("unknown environment")
    if not config.service_name.replace("-", "").isalnum():
        errors.append("service name must use letters, numbers, and hyphens")
    if config.timeout_seconds < 1 or config.timeout_seconds > 120:
        errors.append("timeout must be between 1 and 120 seconds")
    if config.max_resources < 1 or config.max_resources > 500:
        errors.append("max_resources must be between 1 and 500")
    return errors


def validate_paths(input_dir: Path, output_dir: Path) -> None:
    input_root = input_dir.resolve()
    output_root = output_dir.resolve()
    if not input_root.exists():
        raise ValueError("input directory does not exist")
    if output_root == input_root or input_root in output_root.parents:
        raise ValueError("output directory must not be inside input directory")


def load_resources(path: Path, max_resources: int) -> list[Resource]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, list):
        raise ValueError("resources file must contain a JSON list")
    if len(payload) > max_resources:
        raise ValueError("resource count exceeds configured maximum")
    return [
        Resource(
            resource_id=str(item["resource_id"]),
            kind=str(item["kind"]),
            owner=str(item.get("owner", "unknown")),
            public=bool(item.get("public", False)),
        )
        for item in payload
    ]


def load_health_checks(path: Path) -> list[HealthCheck]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return [
        HealthCheck(
            name=str(item["name"]),
            ok=bool(item["ok"]),
            latency_ms=int(item.get("latency_ms", 0)),
        )
        for item in payload
    ]


def build_findings(resources: list[Resource], checks: list[HealthCheck]) -> list[Finding]:
    findings: list[Finding] = []
    for resource in resources:
        if resource.public:
            findings.append(
                Finding("medium", "inventory", "public resource needs review", resource.kind)
            )
        if resource.owner == "unknown":
            findings.append(
                Finding("low", "inventory", "resource owner is missing", resource.kind)
            )
    for check in checks:
        if not check.ok:
            findings.append(Finding("high", "health", "health check failed", check.name))
        elif check.latency_ms > 1_000:
            findings.append(Finding("medium", "health", "health check is slow", check.name))
    return findings


def summarize_status(findings: list[Finding], resources: list[Resource]) -> dict[str, object]:
    severities = {finding.severity for finding in findings}
    if "high" in severities:
        status = "unhealthy"
    elif "medium" in severities:
        status = "degraded"
    else:
        status = "healthy"
    return {
        "status": status,
        "resource_count": len(resources),
        "finding_count": len(findings),
        "findings": [finding.__dict__ for finding in findings],
    }


def render_markdown(config: ToolkitConfig, summary: dict[str, object]) -> str:
    lines = [
        f"# Cloud Operations Report: {config.service_name}",
        "",
        f"- Environment: `{config.environment}`",
        f"- Status: `{summary['status']}`",
        f"- Resources reviewed: `{summary['resource_count']}`",
        f"- Findings: `{summary['finding_count']}`",
        "",
        "## Findings",
    ]
    findings = summary["findings"]
    if not findings:
        lines.append("- No findings detected in local fixtures.")
    else:
        lines.append("| Severity | Category | Message | Evidence |")
        lines.append("|---|---|---|---|")
        for item in findings:
            lines.append(
                f"| {item['severity']} | {item['category']} | {item['message']} | {item['evidence']} |"
            )
    lines.extend([
        "",
        "## Portfolio Note",
        "This toolkit uses local fixtures only. It does not authenticate to cloud accounts or mutate infrastructure.",
        "",
    ])
    return "\n".join(lines)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(64 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_manifest(output_dir: Path) -> Path:
    entries: list[dict[str, str]] = []
    for path in sorted(output_dir.iterdir()):
        if path.name == "manifest.json":
            continue
        if path.name in APPROVED_BUNDLE_FILES and path.is_file():
            entries.append({"name": path.name, "sha256": sha256_file(path)})
    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(json.dumps({"files": entries}, indent=2), encoding="utf-8")
    return manifest_path


def create_bundle(output_dir: Path) -> Path:
    bundle_path = output_dir / "cloud-ops-evidence.zip"
    manifest_path = write_manifest(output_dir)
    bundle_members = [
        path
        for path in sorted(output_dir.iterdir())
        if path.name in APPROVED_BUNDLE_FILES and path.is_file()
    ]
    if manifest_path not in bundle_members:
        bundle_members.append(manifest_path)

    with zipfile.ZipFile(bundle_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in bundle_members:
            if path.parent.resolve() != output_dir.resolve():
                raise ValueError("bundle members must come from the output directory")
            archive.write(path, arcname=path.name)
    return bundle_path


def run_toolkit(input_dir: Path, output_dir: Path, *, bundle: bool) -> dict[str, object]:
    validate_paths(input_dir, output_dir)
    config = load_config(input_dir / "config.json")
    resources = load_resources(input_dir / "resources.json", config.max_resources)
    checks = load_health_checks(input_dir / "health.json")
    findings = build_findings(resources, checks)
    summary = summarize_status(findings, resources)

    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True)
    (output_dir / "cloud-ops-report.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    (output_dir / "cloud-ops-report.md").write_text(
        render_markdown(config, summary),
        encoding="utf-8",
    )
    raw_log = (input_dir / "run.log").read_text(encoding="utf-8") if (input_dir / "run.log").exists() else ""
    (output_dir / "sanitized-run.log").write_text(redact_text(raw_log), encoding="utf-8")
    if bundle:
        create_bundle(output_dir)
    return summary


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="cloud-ops-toolkit", suggest_on_error=True)
    parser.add_argument("command", choices=["run"])
    parser.add_argument("--input-dir", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--bundle", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "run":
        run_toolkit(Path(args.input_dir), Path(args.output_dir), bundle=args.bundle)
        return 0
    raise ValueError(f"unsupported command: {args.command}")


class CloudOperationsToolkitTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = Path(".verification-temp/month12-capstone")
        self.input_dir = self.base / "fixtures"
        self.output_dir = self.base / "generated"
        if self.base.exists():
            shutil.rmtree(self.base)
        self.input_dir.mkdir(parents=True)
        (self.input_dir / "config.json").write_text(
            json.dumps({
                "environment": "staging",
                "service_name": "orders-api",
                "timeout_seconds": 30,
                "max_resources": 10,
            }),
            encoding="utf-8",
        )
        (self.input_dir / "resources.json").write_text(
            json.dumps([
                {"resource_id": "vm-001", "kind": "compute", "owner": "platform", "public": False},
                {"resource_id": "lb-001", "kind": "load-balancer", "owner": "web", "public": True},
            ]),
            encoding="utf-8",
        )
        (self.input_dir / "health.json").write_text(
            json.dumps([
                {"name": "api-ready", "ok": True, "latency_ms": 120},
                {"name": "worker-heartbeat", "ok": False, "latency_ms": 20},
            ]),
            encoding="utf-8",
        )
        (self.input_dir / "run.log").write_text(
            "starting token=abc123 Authorization: Bearer secret-value finished",
            encoding="utf-8",
        )

    def test_run_writes_reports_and_bundle(self) -> None:
        summary = run_toolkit(self.input_dir, self.output_dir, bundle=True)
        self.assertEqual(summary["status"], "unhealthy")
        self.assertTrue((self.output_dir / "cloud-ops-report.md").exists())
        self.assertTrue((self.output_dir / "cloud-ops-report.json").exists())
        self.assertTrue((self.output_dir / "cloud-ops-evidence.zip").exists())

    def test_redaction_removes_raw_token_values(self) -> None:
        run_toolkit(self.input_dir, self.output_dir, bundle=False)
        sanitized = (self.output_dir / "sanitized-run.log").read_text(encoding="utf-8")
        self.assertNotIn("abc123", sanitized)
        self.assertNotIn("secret-value", sanitized)
        self.assertIn("<redacted>", sanitized)

    def test_output_cannot_live_inside_input(self) -> None:
        with self.assertRaises(ValueError):
            run_toolkit(self.input_dir, self.input_dir / "generated", bundle=False)

    def test_resource_limit_is_enforced(self) -> None:
        (self.input_dir / "config.json").write_text(
            json.dumps({
                "environment": "staging",
                "service_name": "orders-api",
                "timeout_seconds": 30,
                "max_resources": 1,
            }),
            encoding="utf-8",
        )
        with self.assertRaises(ValueError):
            run_toolkit(self.input_dir, self.output_dir, bundle=False)


if __name__ == "__main__":
    unittest.main()