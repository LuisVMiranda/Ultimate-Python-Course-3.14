# Triage Bundle Collector Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local triage bundle collector CLI.
- Redact evidence before writing shareable artifacts.
- Generate a manifest, timeline, handoff note, and ZIP bundle.
- Test validation, redaction, bounded reads, and bundle contents.

## 🧠 Layman Explanation

This capstone builds the incident folder you would want to hand to a responder: redacted evidence, a table of contents, a timeline, and a packaged archive. It does not connect to live systems. It practices the safer half of incident tooling first.

> Key mental model: a triage bundle should help the next responder trust what was collected, what was skipped, and what still needs review.

## 🌍 Why This Matters

Incident response depends on clear handoffs. A bundle collector can save time, but only if it avoids reading too broadly, leaking private data, or presenting guesses as facts.

This capstone is portfolio-friendly because it combines DevOps habits: CLI design, filesystem boundaries, redaction, manifests, checksums, timelines, ZIP packaging, tests, and cautious operator messaging.

## 📚 Concept Walkthrough

| Component | Responsibility | Risk Controlled |
|---|---|---|
| `CollectorRequest` | Operator intent | Invalid severity or unsafe folder layout |
| `collect_files` | Read allowlisted evidence | Arbitrary reads and huge files |
| `redact_text` | Remove sensitive values | Secret leakage |
| `write_outputs` | Create artifacts | Missing manifest and handoff |
| `create_zip` | Package redacted files | Sharing loose, untracked files |
| Tests | Prove behavior | Silent safety regressions |

## 💻 Code Example

```python
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import unittest
import zipfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


ALLOWED_FILES = {"service.log", "health.json", "events.jsonl"}
SEVERITIES = {"sev1", "sev2", "sev3", "sev4"}
SECRET_PATTERNS = [
    re.compile(r"Authorization:\s*Bearer\s+[A-Za-z0-9._-]+", re.IGNORECASE),
    re.compile(r"token=([^\s&]+)", re.IGNORECASE),
    re.compile(r"password=([^\s&]+)", re.IGNORECASE),
    re.compile(r"[a-z0-9.-]+\.internal\.example\.com", re.IGNORECASE),
]


@dataclass(frozen=True)
class CollectorRequest:
    incident_id: str
    severity: str
    input_dir: Path
    output_dir: Path
    max_bytes: int


@dataclass(frozen=True)
class Evidence:
    name: str
    redacted_content: str
    redactions: int
    bytes_written: int
    sha256: str


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="triage-collector", suggest_on_error=True)
    parser.add_argument("--incident-id", required=True)
    parser.add_argument("--severity", choices=sorted(SEVERITIES), required=True)
    parser.add_argument("--input-dir", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--max-bytes", type=int, default=65536)
    return parser


def request_from_args(argv: list[str]) -> CollectorRequest:
    args = build_parser().parse_args(argv)
    return CollectorRequest(
        incident_id=args.incident_id,
        severity=args.severity,
        input_dir=Path(args.input_dir),
        output_dir=Path(args.output_dir),
        max_bytes=args.max_bytes,
    )


def validate_request(request: CollectorRequest) -> list[str]:
    errors: list[str] = []
    if not request.incident_id.startswith("INC-"):
        errors.append("incident-id must start with INC-")
    if request.severity not in SEVERITIES:
        errors.append("unsupported severity")
    if request.max_bytes < 1024:
        errors.append("max-bytes must be at least 1024")
    if request.input_dir.resolve() == request.output_dir.resolve():
        errors.append("input and output directories must differ")
    if request.output_dir.resolve() in request.input_dir.resolve().parents:
        errors.append("output directory must not be inside input directory")
    return errors


def redact_text(text: str) -> tuple[str, int]:
    redacted = text
    replacements = 0
    for pattern in SECRET_PATTERNS:
        redacted, count = pattern.subn("<redacted>", redacted)
        replacements += count
    return redacted, replacements


def collect_files(request: CollectorRequest) -> tuple[list[Evidence], list[str]]:
    evidence: list[Evidence] = []
    skipped: list[str] = []
    for name in sorted(ALLOWED_FILES):
        path = request.input_dir / name
        if not path.exists():
            skipped.append(f"{name}: missing")
            continue
        size = path.stat().st_size
        if size > request.max_bytes:
            skipped.append(f"{name}: too large")
            continue
        content = path.read_text(encoding="utf-8")
        redacted, redactions = redact_text(content)
        encoded = redacted.encode("utf-8")
        evidence.append(
            Evidence(
                name=name,
                redacted_content=redacted,
                redactions=redactions,
                bytes_written=len(encoded),
                sha256=hashlib.sha256(encoded).hexdigest(),
            )
        )
    return evidence, skipped


def render_timeline(events_text: str) -> str:
    events: list[dict[str, str]] = []
    for line in events_text.splitlines():
        if line.strip():
            payload = json.loads(line)
            datetime.fromisoformat(payload["timestamp"].replace("Z", "+00:00"))
            events.append(payload)
    events.sort(key=lambda item: item["timestamp"])
    lines = ["# Incident Timeline", ""]
    for event in events:
        lines.append(f"- {event['timestamp']} [{event['type']}] {event['service']}: {event['message']}")
    lines.extend(["", "Caution: timeline order does not prove root cause."])
    return "\n".join(lines) + "\n"


def write_outputs(request: CollectorRequest, evidence: list[Evidence], skipped: list[str]) -> Path:
    if request.output_dir.exists():
        shutil.rmtree(request.output_dir)
    evidence_dir = request.output_dir / "redacted-evidence"
    evidence_dir.mkdir(parents=True, exist_ok=True)

    manifest = {
        "incident_id": request.incident_id,
        "severity": request.severity,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "files": [],
        "skipped": skipped,
    }

    timeline_text = "# Incident Timeline\n\nNo events file collected.\n"
    for item in evidence:
        (evidence_dir / item.name).write_text(item.redacted_content, encoding="utf-8")
        manifest["files"].append(
            {
                "name": item.name,
                "bytes_written": item.bytes_written,
                "sha256": item.sha256,
                "redactions": item.redactions,
            }
        )
        if item.name == "events.jsonl":
            timeline_text = render_timeline(item.redacted_content)

    (request.output_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    (request.output_dir / "timeline.md").write_text(timeline_text, encoding="utf-8")
    (request.output_dir / "handoff.md").write_text(
        "\n".join(
            [
                f"# Incident Handoff: {request.incident_id}",
                "",
                f"- Severity: {request.severity}",
                f"- Redacted files: {len(evidence)}",
                f"- Skipped files: {len(skipped)}",
                "",
                "Review reminders:",
                "1. Confirm the bundle contains no unredacted credentials.",
                "2. Attach only the ZIP file and manifest to shared incident notes.",
                "3. Keep root-cause language separate until review is complete.",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    zip_path = request.output_dir / f"{request.incident_id}-triage-bundle.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(request.output_dir.rglob("*")):
            if path == zip_path or path.is_dir():
                continue
            archive.write(path, path.relative_to(request.output_dir))
    return zip_path


def run_collector(argv: list[str]) -> int:
    request = request_from_args(argv)
    errors = validate_request(request)
    if errors:
        request.output_dir.mkdir(parents=True, exist_ok=True)
        (request.output_dir / "validation-errors.json").write_text(
            json.dumps({"errors": errors}, indent=2),
            encoding="utf-8",
        )
        return 2
    evidence, skipped = collect_files(request)
    write_outputs(request, evidence, skipped)
    return 0


class TriageCollectorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = Path(".verification-temp/month10-capstone")
        self.input_dir = self.base / "input"
        self.output_dir = self.base / "output"
        if self.base.exists():
            shutil.rmtree(self.base)
        self.input_dir.mkdir(parents=True)
        (self.input_dir / "service.log").write_text(
            "ERROR checkout failed Authorization: Bearer abc.def\n"
            "host=api.internal.example.com password=hunter2\n",
            encoding="utf-8",
        )
        (self.input_dir / "health.json").write_text('{"status":"degraded"}\n', encoding="utf-8")
        (self.input_dir / "events.jsonl").write_text(
            '{"timestamp":"2026-05-04T10:05:00Z","type":"symptom","service":"checkout","message":"errors rise"}\n'
            '{"timestamp":"2026-05-04T10:01:00Z","type":"change","service":"checkout","message":"release promoted"}\n',
            encoding="utf-8",
        )

    def test_collector_writes_redacted_bundle(self) -> None:
        exit_code = run_collector(
            [
                "--incident-id", "INC-2026-0504",
                "--severity", "sev2",
                "--input-dir", str(self.input_dir),
                "--output-dir", str(self.output_dir),
            ]
        )
        self.assertEqual(exit_code, 0)
        service_log = (self.output_dir / "redacted-evidence" / "service.log").read_text(encoding="utf-8")
        self.assertNotIn("abc.def", service_log)
        self.assertNotIn("hunter2", service_log)
        manifest = json.loads((self.output_dir / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["files"]), 3)
        self.assertTrue((self.output_dir / "INC-2026-0504-triage-bundle.zip").exists())

    def test_validation_errors_are_recorded(self) -> None:
        exit_code = run_collector(
            [
                "--incident-id", "bad",
                "--severity", "sev3",
                "--input-dir", str(self.input_dir),
                "--output-dir", str(self.output_dir),
                "--max-bytes", "10",
            ]
        )
        self.assertEqual(exit_code, 2)
        errors = json.loads((self.output_dir / "validation-errors.json").read_text(encoding="utf-8"))
        self.assertIn("incident-id must start with INC-", errors["errors"])

    def test_timeline_is_sorted(self) -> None:
        run_collector(
            [
                "--incident-id", "INC-2026-0504",
                "--severity", "sev2",
                "--input-dir", str(self.input_dir),
                "--output-dir", str(self.output_dir),
            ]
        )
        timeline = (self.output_dir / "timeline.md").read_text(encoding="utf-8")
        self.assertLess(timeline.index("10:01:00Z"), timeline.index("10:05:00Z"))


if __name__ == "__main__":
    unittest.main()
```

The capstone deliberately deletes and recreates only its own output folder. It never scans the whole machine, never calls production services, and writes only redacted artifacts into the ZIP.

## ⚠️ Common Mistakes

- Packaging unredacted files because redaction was treated as a later manual task.
- Letting the output folder live under the input folder and then zipping old bundles on reruns.
- Deleting a folder without first proving it is the intended output folder.
- Failing to include skipped files in the manifest.
- Presenting the timeline as root cause instead of evidence.

## 💡 Reminder

The capstone is successful when another responder can inspect the bundle, understand what was collected, and see what still needs human review.

## 🧼 Clean-Code Lens

- Keep CLI parsing, validation, collection, redaction, rendering, and packaging separate.
- Use deterministic filenames for generated artifacts.
- Hash redacted files so reviewers can detect changes.
- Keep generated handoff text short and operational.
- Test the unsafe paths with the same seriousness as the happy path.

## 🧪 Practice Tasks

1. Add a dry-run mode that writes a planned file list but no ZIP.
2. Add a `--sample-lines` option for large logs.
3. Add a review status field to the manifest.
4. Add a test that proves skipped large files appear in the manifest.
5. Add a second timeline section for unresolved questions.

## ✅ Knowledge Check

1. Why does the capstone package redacted evidence instead of original files?
2. What does the manifest help a reviewer verify?
3. Why should validation errors still write a local artifact?
4. Which function controls the list of files that may be read?
5. Why does the handoff warning separate timeline order from root cause?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: privacy, manifest, skipped files, checksum, redaction counts
  CONSIDER: ALLOWED_FILES and collect_files, validation artifact, root-cause caution
  WATCH: do not add live production calls to a beginner capstone
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python 3.14 documentation: zipfile](https://docs.python.org/3.14/library/zipfile.html)
- [Official Python 3.14 documentation: shutil](https://docs.python.org/3.14/library/shutil.html)
- [Official Python 3.14 documentation: unittest](https://docs.python.org/3.14/library/unittest.html)
- [Google SRE Book: Postmortem Culture](https://sre.google/sre-book/postmortem-culture/)

## 🧭 Takeaways

- Incident bundles are operational artifacts, not just files in a folder.
- Safety boundaries belong in code and tests.
- Good triage automation helps responders move faster without hiding risk.
