# 06 - File Integrity Monitor Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local file integrity monitor.
- Create and compare baseline manifests.
- Enforce workspace, suffix, size, and output boundaries.
- Generate JSON evidence for review.
- Test changed, added, deleted, and unsafe path cases.

## 🧠 Layman Explanation

This capstone is the full packing-list workflow. First, the tool records what approved files look like. Later, it checks the shelf again and writes what changed.

The monitor does not decide guilt. It creates reliable local evidence for a teammate to review.

> Mental model: an integrity monitor is a repeatable before-and-after comparison for approved files.

## 🌍 Why This Matters

This project is realistic portfolio evidence. It shows safe file handling, hashing, JSON manifests, careful security language, testing, command-line design, and bounded runtime behavior.

It is intentionally local-only. It does not monitor the whole operating system, inspect other users' data, install hooks, or claim to replace professional endpoint security tools.

## 📚 Concept Walkthrough

| Component | Responsibility | Safety Rule |
|---|---|---|
| Discovery | Find approved files | Stay under workspace and suffix allowlist |
| Digesting | Hash file bytes | Stream in chunks |
| Baseline | Save trusted snapshot | Keep output outside workspace |
| Check | Compare current snapshot | Report facts, not accusations |
| Tests | Prove behavior | Use local fixtures only |

The capstone has two modes: `baseline` creates the first manifest, and `check` compares a current snapshot against an existing baseline.

## 💻 Code Example

```python
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import shutil
import sys
import unittest
from dataclasses import asdict, dataclass
from pathlib import Path


ALLOWED_SUFFIXES = {".py", ".txt", ".json", ".md"}
MAX_FILE_SIZE = 1_000_000
CHUNK_SIZE = 1024 * 1024


@dataclass(frozen=True)
class ManifestEntry:
    relative_path: str
    size_bytes: int
    sha256: str


@dataclass(frozen=True)
class IntegrityFinding:
    relative_path: str
    status: str
    message: str


def ensure_output_outside_workspace(workspace: Path, destination: Path) -> None:
    root = workspace.resolve()
    output = destination.resolve()
    if output == root or root in output.parents:
        raise ValueError("output must not live inside the monitored workspace")


def sha256_for_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(CHUNK_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest()


def discover_files(workspace: Path) -> list[Path]:
    root = workspace.resolve()
    files: list[Path] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        resolved = path.resolve()
        if root not in resolved.parents:
            continue
        if resolved.suffix.lower() not in ALLOWED_SUFFIXES:
            continue
        if resolved.stat().st_size > MAX_FILE_SIZE:
            continue
        files.append(resolved)
    return files


def build_manifest(workspace: Path) -> list[ManifestEntry]:
    root = workspace.resolve()
    entries: list[ManifestEntry] = []
    for path in discover_files(root):
        entries.append(
            ManifestEntry(
                relative_path=path.relative_to(root).as_posix(),
                size_bytes=path.stat().st_size,
                sha256=sha256_for_file(path),
            )
        )
    return entries


def write_manifest(entries: list[ManifestEntry], destination: Path) -> None:
    payload = {
        "generated_by": "training-file-integrity-monitor",
        "algorithm": "sha256",
        "entries": [asdict(entry) for entry in entries],
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def read_manifest(path: Path) -> list[ManifestEntry]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("algorithm") != "sha256":
        raise ValueError("unsupported baseline algorithm")
    return [ManifestEntry(**item) for item in payload["entries"]]


def compare_entries(baseline: list[ManifestEntry], current: list[ManifestEntry]) -> list[IntegrityFinding]:
    baseline_by_path = {entry.relative_path: entry for entry in baseline}
    current_by_path = {entry.relative_path: entry for entry in current}
    findings: list[IntegrityFinding] = []
    for relative_path in sorted(baseline_by_path | current_by_path):
        old = baseline_by_path.get(relative_path)
        new = current_by_path.get(relative_path)
        if old is None and new is not None:
            findings.append(IntegrityFinding(relative_path, "added", "file is new in current snapshot"))
        elif old is not None and new is None:
            findings.append(IntegrityFinding(relative_path, "deleted", "baseline file is missing"))
        elif old is not None and new is not None:
            same_size = old.size_bytes == new.size_bytes
            same_digest = hmac.compare_digest(old.sha256, new.sha256)
            status = "unchanged" if same_size and same_digest else "changed"
            message = "file matches baseline" if status == "unchanged" else "file differs from baseline"
            findings.append(IntegrityFinding(relative_path, status, message))
    return findings


def write_findings(findings: list[IntegrityFinding], destination: Path) -> None:
    payload = {
        "summary": {
            status: sum(1 for finding in findings if finding.status == status)
            for status in ("added", "changed", "deleted", "unchanged")
        },
        "findings": [asdict(finding) for finding in findings],
        "note": "This local report shows file differences only. Human review decides meaning.",
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def create_baseline(workspace: Path, output: Path) -> int:
    ensure_output_outside_workspace(workspace, output)
    write_manifest(build_manifest(workspace), output)
    return 0


def check_workspace(workspace: Path, baseline_path: Path, output: Path) -> int:
    ensure_output_outside_workspace(workspace, output)
    baseline = read_manifest(baseline_path)
    current = build_manifest(workspace)
    findings = compare_entries(baseline, current)
    write_findings(findings, output)
    return 1 if any(finding.status in {"added", "changed", "deleted"} for finding in findings) else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="file-integrity-monitor", suggest_on_error=True)
    subparsers = parser.add_subparsers(dest="command", required=True)

    baseline = subparsers.add_parser("baseline")
    baseline.add_argument("--workspace", required=True)
    baseline.add_argument("--output", required=True)

    check = subparsers.add_parser("check")
    check.add_argument("--workspace", required=True)
    check.add_argument("--baseline", required=True)
    check.add_argument("--output", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "baseline":
        return create_baseline(Path(args.workspace), Path(args.output))
    if args.command == "check":
        return check_workspace(Path(args.workspace), Path(args.baseline), Path(args.output))
    raise AssertionError("unreachable command")


class FileIntegrityMonitorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = Path(".verification-temp/cyber-month02-capstone")
        if self.base.exists():
            shutil.rmtree(self.base)
        self.workspace = self.base / "workspace"
        self.output = self.base / "output"
        self.workspace.mkdir(parents=True)
        self.output.mkdir(parents=True)
        (self.workspace / "app.py").write_text("print('version 1')\n", encoding="utf-8")
        (self.workspace / "config.json").write_text('{"debug": false}\n', encoding="utf-8")

    def test_baseline_and_clean_check(self) -> None:
        baseline = self.output / "baseline.json"
        report = self.output / "report.json"
        self.assertEqual(create_baseline(self.workspace, baseline), 0)
        self.assertEqual(check_workspace(self.workspace, baseline, report), 0)
        payload = json.loads(report.read_text(encoding="utf-8"))
        self.assertEqual(payload["summary"]["unchanged"], 2)

    def test_changed_added_and_deleted_files_return_nonzero(self) -> None:
        baseline = self.output / "baseline.json"
        report = self.output / "report.json"
        create_baseline(self.workspace, baseline)
        (self.workspace / "app.py").write_text("print('version 2')\n", encoding="utf-8")
        (self.workspace / "new.md").write_text("# new file\n", encoding="utf-8")
        (self.workspace / "config.json").unlink()
        self.assertEqual(check_workspace(self.workspace, baseline, report), 1)
        statuses = {item["relative_path"]: item["status"] for item in json.loads(report.read_text(encoding="utf-8"))["findings"]}
        self.assertEqual(statuses["app.py"], "changed")
        self.assertEqual(statuses["new.md"], "added")
        self.assertEqual(statuses["config.json"], "deleted")

    def test_rejects_output_inside_workspace(self) -> None:
        with self.assertRaises(ValueError):
            create_baseline(self.workspace, self.workspace / "baseline.json")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        unittest.main(argv=[sys.argv[0]])
    else:
        raise SystemExit(main())
```

Run the file without arguments to execute the built-in tests. In a practice copy, run the CLI with `baseline` first, then `check`.

## ⚠️ Common Mistakes

| Mistake | Why It Hurts | Better Approach |
|---|---|---|
| Writing output inside the monitored workspace | The next scan reviews its own reports | Put baseline and reports outside the workspace |
| Hiding all unchanged files | Reviewers cannot confirm coverage | Include unchanged count |
| Returning success after changes | CI or operators may miss drift | Return non-zero for added, changed, or deleted files |
| Expanding scope silently | Privacy and runtime risk | Keep suffix and workspace policy explicit |
| Claiming the tool proves compromise | Overstates evidence | Say it reports differences for review |

## 💡 Reminder

The capstone is successful when it is boringly repeatable: same files, same baseline, same report.

## 🧼 Clean-Code Lens

- Keep CLI parsing separate from monitor logic.
- Keep baseline creation and checking as small functions.
- Use structured data classes for entries and findings.
- Return meaningful exit codes.
- Test the unsafe boundary, not just the happy path.

## 🧪 Practice Tasks

1. Add a `--suffix` option that can be repeated.
2. Add a skipped-file section for oversized files.
3. Add a Markdown report next to the JSON report.
4. Add a `--fail-on-changed-only` mode that ignores added files.
5. Write a portfolio README paragraph explaining scope, limits, and tests.

## ✅ Knowledge Check

1. What are the two main CLI modes in the capstone?
2. Why must output stay outside the monitored workspace?
3. Why does the check return non-zero after drift?
4. What does the report prove, and what does it not prove?
5. Why are local fixtures enough for this learning project?

## 🔑 Answer-Key Pointers

```text
PRACTICE
BEGIN
  CONSIDER: suffix arguments, skipped files, Markdown rendering, exit-code policy, portfolio scope
  WATCH: no whole-machine monitoring, no full Python solutions in answer key
END

KNOWLEDGE CHECK
BEGIN
  KEYWORDS: baseline and check, rerun boundary, automation signal, differences not motive, safe practice data
END
```

## 🔗 Resources

- [Python 3.14 `argparse`](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `hashlib`](https://docs.python.org/3.14/library/hashlib.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [OWASP Path Traversal](https://owasp.org/www-community/attacks/Path_Traversal)

## 🧭 Takeaways

- A file integrity monitor is a scoped before-and-after comparison.
- Safe boundaries are as important as hashing.
- Baselines and reports should be separate from monitored files.
- Exit codes make integrity drift visible to automation.
- Defensive portfolio tools should state their limits clearly.

