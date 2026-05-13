from __future__ import annotations

import argparse
import json
import re
import stat
import sys
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path
from tempfile import TemporaryDirectory


ALLOWED_SUFFIXES = {".env", ".py", ".json", ".toml", ".yaml", ".yml", ".md"}
SKIP_DIRS = {".git", ".venv", "__pycache__", "node_modules"}
MAX_BYTES = 50_000
SEVERITY_SCORE = {"low": 1, "medium": 2, "high": 3, "critical": 4}
PATTERNS = {
    "api_key": re.compile(r"(?i)\b(api[_-]?key)\s*=\s*['\"]?([a-z0-9_\-]{12,})"),
    "token": re.compile(r"(?i)\b(token)\s*=\s*['\"]?([a-z0-9._\-]{16,})"),
    "password": re.compile(r"(?i)\b(password)\s*=\s*['\"]?([^\s'\"]{8,})"),
    "database_url": re.compile(r"(?i)\b(database_url)\s*=\s*['\"]?([a-z][a-z0-9+.-]+://[^\s'\"]+)"),
}


def workspace_temp_base() -> Path:
    base = Path.cwd() / ".verification-temp" / "month09-secret-workflow-tests"
    base.mkdir(parents=True, exist_ok=True)
    return base


@dataclass(frozen=True)
class Finding:
    finding_id: str
    kind: str
    severity: str
    path: str
    line: int
    evidence: str
    owner: str
    next_step: str


def ensure_inside(root: Path, candidate: Path) -> Path:
    resolved_root = root.resolve()
    resolved_candidate = candidate.resolve()
    if resolved_candidate != resolved_root and resolved_root not in resolved_candidate.parents:
        raise ValueError("path must stay inside approved workspace")
    return resolved_candidate


def redact_line(line: str) -> str:
    redacted = line.strip()
    redacted = re.sub(r"=\s*['\"]?[^'\"\s]+", "= [REDACTED]", redacted)
    redacted = re.sub(r"(?i)(authorization:\s*bearer\s+)[a-z0-9._-]+", r"\1[REDACTED]", redacted)
    return redacted[:300]


def iter_files(root: Path) -> list[Path]:
    root = root.resolve()
    files: list[Path] = []
    for path in root.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if not path.is_file() or path.suffix.lower() not in ALLOWED_SUFFIXES:
            continue
        if path.stat().st_size > MAX_BYTES:
            continue
        files.append(path)
    return sorted(files)


def severity_for(kind: str, path: Path) -> str:
    if kind in {"password", "database_url"}:
        return "critical"
    if path.suffix.lower() in {".env", ".toml", ".yaml", ".yml"}:
        return "high"
    return "medium"


def scan_file(path: Path, root: Path, owner: str) -> list[Finding]:
    path = ensure_inside(root, path)
    relative = str(path.relative_to(root.resolve()))
    findings: list[Finding] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
        for kind, pattern in PATTERNS.items():
            if pattern.search(line):
                index = len(findings) + 1
                findings.append(
                    Finding(
                        finding_id=f"LEAK-{line_number}-{index}",
                        kind=kind,
                        severity=severity_for(kind, path),
                        path=relative,
                        line=line_number,
                        evidence=redact_line(line),
                        owner=owner,
                        next_step="owner review, confirm whether value is live, then rotate or revoke if needed",
                    )
                )
    return findings


def review_permissions(path: Path, root: Path, owner: str) -> list[Finding]:
    path = ensure_inside(root, path)
    mode_text = stat.filemode(path.stat().st_mode)
    relative = str(path.relative_to(root.resolve()))
    if path.suffix.lower() not in {".env", ".pem", ".key"}:
        return []
    if len(mode_text) >= 9 and mode_text[7] == "r":
        return [
            Finding(
                finding_id=f"PERM-{relative}",
                kind="permission",
                severity="high",
                path=relative,
                line=0,
                evidence=f"{relative} mode {mode_text} allows broad read review",
                owner=owner,
                next_step="owner review for least privilege; do not auto-change permissions in this training tool",
            )
        ]
    return []


def collect_findings(root: Path, owner: str) -> list[Finding]:
    findings: list[Finding] = []
    for path in iter_files(root):
        findings.extend(scan_file(path, root, owner))
        findings.extend(review_permissions(path, root, owner))
    return sorted(findings, key=lambda item: (-SEVERITY_SCORE[item.severity], item.path, item.line, item.kind))


def write_reports(findings: list[Finding], output_dir: Path) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "secret-leak-report.json"
    md_path = output_dir / "secret-leak-report.md"
    json_path.write_text(json.dumps([asdict(item) for item in findings], indent=2), encoding="utf-8")
    lines = ["# Secret Leak Prevention Report", ""]
    if not findings:
        lines.append("No likely secret findings were detected in the approved training scope.")
    for finding in findings:
        location = f"{finding.path}:{finding.line}" if finding.line else finding.path
        lines.extend(
            [
                f"## {finding.finding_id}",
                "",
                f"- Kind: {finding.kind}",
                f"- Severity: {finding.severity}",
                f"- Owner: {finding.owner}",
                f"- Location: {location}",
                f"- Evidence: `{finding.evidence}`",
                f"- Next step: {finding.next_step}",
                "",
            ]
        )
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return json_path, md_path


def run_cli(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Build a local secret leak prevention report.")
    parser.add_argument("workspace", type=Path)
    parser.add_argument("--owner", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    workspace = args.workspace.resolve()
    findings = collect_findings(workspace, args.owner)
    write_reports(findings, args.output)
    print(f"wrote {len(findings)} findings")
    return 0


class SecretLeakWorkflowTests(unittest.TestCase):
    def test_scans_allowed_files_and_redacts_values(self) -> None:
        with TemporaryDirectory(dir=workspace_temp_base()) as tmp:
            root = Path(tmp)
            (root / "settings.env").write_text("API_KEY='abc123456789xyz'\n", encoding="utf-8")
            findings = collect_findings(root, "security-team")
            leak_findings = [item for item in findings if item.kind == "api_key"]
            self.assertEqual(1, len(leak_findings))
            self.assertIn("[REDACTED]", leak_findings[0].evidence)
            self.assertNotIn("abc123456789xyz", leak_findings[0].evidence)

    def test_skips_disallowed_directories_and_suffixes(self) -> None:
        with TemporaryDirectory(dir=workspace_temp_base()) as tmp:
            root = Path(tmp)
            (root / ".git").mkdir()
            (root / ".git" / "config.env").write_text("TOKEN=abc123456789012345\n", encoding="utf-8")
            (root / "image.png").write_text("PASSWORD=longsecretvalue\n", encoding="utf-8")
            self.assertEqual([], collect_findings(root, "security-team"))

    def test_rejects_paths_outside_workspace(self) -> None:
        with TemporaryDirectory(dir=workspace_temp_base()) as tmp:
            root = Path(tmp)
            outside = root.parent / "outside.env"
            with self.assertRaises(ValueError):
                ensure_inside(root, outside)

    def test_writes_reports_without_raw_secret(self) -> None:
        with TemporaryDirectory(dir=workspace_temp_base()) as tmp:
            root = Path(tmp) / "workspace"
            out = Path(tmp) / "reports"
            root.mkdir()
            (root / "settings.env").write_text("PASSWORD=longsecretvalue\n", encoding="utf-8")
            findings = collect_findings(root, "app-team")
            json_path, md_path = write_reports(findings, out)
            self.assertTrue(json_path.exists())
            self.assertTrue(md_path.exists())
            self.assertNotIn("longsecretvalue", json_path.read_text(encoding="utf-8"))
            self.assertNotIn("longsecretvalue", md_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        unittest.main(argv=[sys.argv[0]])
    elif len(sys.argv) == 1:
        unittest.main(argv=[sys.argv[0]], exit=False)
    else:
        raise SystemExit(run_cli(sys.argv[1:]))