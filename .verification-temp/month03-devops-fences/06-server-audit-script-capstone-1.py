from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
import argparse
import json
import shutil
import stat
import unittest


SKIP_NAMES = {".git", "__pycache__", "node_modules", ".venv"}
SECRET_HINTS = ("secret", "token", "password", "credential", ".env")


@dataclass(frozen=True)
class AuditEntry:
    relative_path: str
    kind: str
    size_bytes: int
    permission_octal: str
    permission_text: str
    is_symlink: bool


@dataclass(frozen=True)
class AuditFinding:
    relative_path: str
    severity: str
    rule: str
    evidence: str
    suggested_action: str


@dataclass(frozen=True)
class AuditReport:
    root: str
    max_depth: int
    max_entries: int
    scanned_entries: int
    scan_truncated: bool
    project_size_bytes: int
    budget_bytes: int
    over_budget: bool
    entries: list[AuditEntry]
    findings: list[AuditFinding]


def is_inside(path: Path, root: Path) -> bool:
    try:
        path.resolve().relative_to(root.resolve())
    except ValueError:
        return False
    return True


def validate_limits(max_depth: int, max_entries: int, budget_bytes: int) -> None:
    if max_depth < 0:
        raise ValueError("max_depth must be zero or greater")
    if max_entries < 1:
        raise ValueError("max_entries must be at least one")
    if budget_bytes < 1:
        raise ValueError("budget_bytes must be positive")


def depth_from(root: Path, directory: Path) -> int:
    relative = directory.relative_to(root)
    if str(relative) == ".":
        return 0
    return len(relative.parts)


def collect_entry(root: Path, path: Path, kind_hint: str) -> AuditEntry:
    info = path.lstat()
    permissions = stat.S_IMODE(info.st_mode)
    kind = "symlink" if path.is_symlink() else kind_hint
    return AuditEntry(
        relative_path=path.relative_to(root).as_posix(),
        kind=kind,
        size_bytes=info.st_size,
        permission_octal=oct(permissions),
        permission_text=stat.filemode(info.st_mode),
        is_symlink=path.is_symlink(),
    )


def scan_entries(root: Path, max_depth: int, max_entries: int) -> tuple[list[AuditEntry], bool]:
    entries: list[AuditEntry] = []
    resolved_root = root.resolve()
    truncated = False
    for directory, dirnames, filenames in resolved_root.walk(follow_symlinks=False):
        current_depth = depth_from(resolved_root, directory)
        dirnames[:] = [
            name for name in sorted(dirnames)
            if name not in SKIP_NAMES and current_depth < max_depth
        ]
        candidates = [(name, "directory") for name in dirnames]
        candidates.extend((name, "file") for name in sorted(filenames))
        for name, kind_hint in candidates:
            try:
                entries.append(collect_entry(resolved_root, directory / name, kind_hint))
            except OSError:
                continue
            if len(entries) >= max_entries:
                truncated = True
                return entries, truncated
    return entries, truncated


def looks_secret_named(path_text: str) -> bool:
    lowered = path_text.lower()
    return any(hint in lowered for hint in SECRET_HINTS)


def review_entries(entries: list[AuditEntry], large_file_threshold: int) -> list[AuditFinding]:
    findings: list[AuditFinding] = []
    for entry in entries:
        mode = int(entry.permission_octal, 8)
        if mode & stat.S_IWOTH:
            findings.append(AuditFinding(
                entry.relative_path,
                "high",
                "world-writable",
                f"mode={entry.permission_octal}",
                "Review owner and narrow write permission if not required.",
            ))
        if looks_secret_named(entry.relative_path):
            findings.append(AuditFinding(
                entry.relative_path,
                "medium",
                "secret-looking-name",
                "path name contains a sensitive keyword",
                "Do not read contents; review storage location and access policy.",
            ))
        if entry.is_symlink:
            findings.append(AuditFinding(
                entry.relative_path,
                "medium",
                "symlink-present",
                "entry is a symbolic link",
                "Review target before trusting scope or permissions.",
            ))
        if entry.kind == "file" and entry.size_bytes > large_file_threshold:
            findings.append(AuditFinding(
                entry.relative_path,
                "low",
                "large-file",
                f"size_bytes={entry.size_bytes}",
                "Review retention, rotation, or cleanup policy.",
            ))
    return findings


def build_audit_report(
    requested_root: Path,
    approved_root: Path,
    max_depth: int,
    max_entries: int,
    budget_bytes: int,
    large_file_threshold: int,
) -> AuditReport:
    validate_limits(max_depth, max_entries, budget_bytes)
    if not is_inside(requested_root, approved_root):
        raise ValueError("requested_root is outside approved_root")
    root = requested_root.resolve()
    entries, truncated = scan_entries(root, max_depth, max_entries)
    project_size = sum(entry.size_bytes for entry in entries if entry.kind == "file")
    findings = review_entries(entries, large_file_threshold)
    return AuditReport(
        root=str(root),
        max_depth=max_depth,
        max_entries=max_entries,
        scanned_entries=len(entries),
        scan_truncated=truncated,
        project_size_bytes=project_size,
        budget_bytes=budget_bytes,
        over_budget=project_size > budget_bytes,
        entries=entries,
        findings=findings,
    )


def write_report(report: AuditReport, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(asdict(report), indent=2, sort_keys=True),
        encoding="utf-8",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Create a read-only server filesystem audit report.")
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--approved-root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--max-depth", type=int, default=3)
    parser.add_argument("--max-entries", type=int, default=500)
    parser.add_argument("--budget-bytes", type=int, default=10_000_000)
    parser.add_argument("--large-file-threshold", type=int, default=1_000_000)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    report = build_audit_report(
        requested_root=args.root,
        approved_root=args.approved_root,
        max_depth=args.max_depth,
        max_entries=args.max_entries,
        budget_bytes=args.budget_bytes,
        large_file_threshold=args.large_file_threshold,
    )
    write_report(report, args.output)
    return 0


class ServerAuditTests(unittest.TestCase):
    def setUp(self) -> None:
        self.approved = Path("server-audit-capstone-lab").resolve()
        if self.approved.exists():
            shutil.rmtree(self.approved)
        (self.approved / "app" / "logs").mkdir(parents=True)
        (self.approved / "app" / "config").mkdir()
        (self.approved / "app" / "logs" / "service.log").write_text("ready\n" * 20, encoding="utf-8")
        secret_file = self.approved / "app" / "config" / "service-token.txt"
        secret_file.write_text("fake-token-placeholder\n", encoding="utf-8")
        public_file = self.approved / "app" / "public.tmp"
        public_file.write_text("temporary\n", encoding="utf-8")
        public_file.chmod(0o666)

    def test_report_flags_secret_name_and_world_writable_file(self) -> None:
        report = build_audit_report(
            requested_root=self.approved / "app",
            approved_root=self.approved,
            max_depth=3,
            max_entries=50,
            budget_bytes=10_000,
            large_file_threshold=50,
        )
        rules = {finding.rule for finding in report.findings}
        self.assertIn("secret-looking-name", rules)
        self.assertIn("world-writable", rules)
        self.assertIn("large-file", rules)

    def test_outside_root_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            build_audit_report(
                requested_root=self.approved.parent,
                approved_root=self.approved,
                max_depth=1,
                max_entries=10,
                budget_bytes=1000,
                large_file_threshold=100,
            )

    def test_cli_writes_json_report(self) -> None:
        output = self.approved / "reports" / "audit.json"
        exit_code = main([
            "--root", str(self.approved / "app"),
            "--approved-root", str(self.approved),
            "--output", str(output),
            "--max-depth", "3",
            "--max-entries", "50",
            "--budget-bytes", "10000",
            "--large-file-threshold", "50",
        ])
        self.assertEqual(exit_code, 0)
        payload = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(payload["scanned_entries"], len(payload["entries"]))
        self.assertTrue(payload["findings"])


if __name__ == "__main__":
    unittest.main()