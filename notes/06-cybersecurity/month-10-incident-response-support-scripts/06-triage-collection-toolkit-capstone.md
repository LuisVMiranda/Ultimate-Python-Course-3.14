# 06 - Triage Collection Toolkit Capstone

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Build a local triage collection toolkit for fictional incident fixtures.
- Validate approved collection and output boundaries.
- Copy allowed evidence files into a bundle without mutating originals.
- Hash collected files and produce redacted JSON and Markdown reports.
- Test boundary checks, collection rules, redaction, hashing, and report output.

## 🧠 Layman Explanation

This capstone is a careful support bundle builder. It reads a local training plan, checks that the plan has an approver, collects only approved files, makes copies, records hashes, redacts sensitive preview text, and writes handoff reports.

It does not inspect a real machine. It does not collect browser history, memory, private user folders, or live network data. It practices the discipline that makes real incident support safer.

> Mental model: collect the minimum approved facts, preserve the originals, redact the handoff, and leave a testable trail.

## 🌍 Why This Matters

Professional incident response needs calm repeatability. A small Python toolkit can reduce missed files, inconsistent hashes, unclear notes, and accidental secret exposure. The same design habits apply to SOC support, DevOps incident response, application security triage, and compliance evidence preparation.

This capstone emphasizes constraints: local fixtures, explicit scope, deterministic output, and tests.

## 📚 Concept Walkthrough

| Component | Responsibility | Safety Rule |
|---|---|---|
| Plan loader | Read incident ID, approver, roots, and allowed labels | Reject missing approval |
| Boundary guard | Keep paths inside approved roots | Reject outside paths |
| Collector | Copy approved files into a bundle | Do not mutate source files |
| Hasher | Record SHA-256 for collected copies | Use strong integrity notes |
| Redactor | Remove common sensitive values from previews | Redact before report output |
| Reporter | Write JSON and Markdown handoff | Keep outputs deterministic |
| Tests | Prove guardrails | Use fictional local fixtures |

## 💻 Code Example

```python
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
import unittest
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path


ALLOWED_SUFFIXES = {".log", ".txt", ".json", ".csv", ".md"}
SKIP_DIRS = {".git", ".venv", "__pycache__", "node_modules"}
MAX_BYTES = 40_000
TOKEN_RE = re.compile(r"(?i)(token|api[_-]?key|authorization)\s*[:=]\s*['\"]?([a-z0-9._\-]{12,})")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PRIVATE_IP_RE = re.compile(r"\b(?:10|192\.168|172\.(?:1[6-9]|2\d|3[0-1]))(?:\.\d{1,3}){2}\b")


def workspace_temp_base() -> Path:
    base = Path.cwd() / ".verification-temp" / "month10-triage-toolkit-tests"
    base.mkdir(parents=True, exist_ok=True)
    return base


def training_workspace(name: str) -> Path:
    root = workspace_temp_base() / name
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True)
    return root


@dataclass(frozen=True)
class CollectionPlan:
    incident_id: str
    requester: str
    approver: str
    collection_root: Path
    output_root: Path
    allowed_labels: tuple[str, ...]


@dataclass(frozen=True)
class EvidenceRecord:
    incident_id: str
    label: str
    source_path: str
    bundle_path: str
    sha256: str
    byte_size: int
    preview: str
    collected_at_utc: str
    observed_by: str


def ensure_inside(root: Path, candidate: Path) -> Path:
    resolved_root = root.resolve()
    resolved_candidate = candidate.resolve()
    if resolved_candidate != resolved_root and resolved_root not in resolved_candidate.parents:
        raise ValueError("path must stay inside approved root")
    return resolved_candidate


def redact_text(text: str) -> str:
    redacted = TOKEN_RE.sub(lambda match: f"{match.group(1)}=[TOKEN]", text)
    redacted = EMAIL_RE.sub("[EMAIL]", redacted)
    redacted = PRIVATE_IP_RE.sub("[PRIVATE-IP]", redacted)
    return redacted.replace("\n", " ")[:240]


def sha256_file(path: Path) -> str:
    with path.open("rb") as file_obj:
        return hashlib.file_digest(file_obj, "sha256").hexdigest()


def load_plan(path: Path) -> CollectionPlan:
    data = json.loads(path.read_text(encoding="utf-8"))
    plan = CollectionPlan(
        incident_id=str(data["incident_id"]),
        requester=str(data["requester"]),
        approver=str(data["approver"]),
        collection_root=Path(data["collection_root"]),
        output_root=Path(data["output_root"]),
        allowed_labels=tuple(str(label) for label in data["allowed_labels"]),
    )
    issues = validate_plan(plan)
    if issues:
        raise ValueError("; ".join(issues))
    return plan


def validate_plan(plan: CollectionPlan) -> list[str]:
    issues: list[str] = []
    if not plan.incident_id.startswith("IR-"):
        issues.append("incident id must start with IR-")
    if not plan.requester.strip():
        issues.append("requester is required")
    if not plan.approver.strip():
        issues.append("approver is required")
    if not plan.allowed_labels:
        issues.append("at least one label is required")
    if plan.collection_root.resolve() == plan.output_root.resolve():
        issues.append("output root must be separate from collection root")
    if plan.collection_root.resolve() in plan.output_root.resolve().parents:
        issues.append("output root must not be inside collection root")
    return issues


def label_for(path: Path) -> str:
    name = path.name.lower()
    if "auth" in name:
        return "auth-log"
    if "ticket" in name or "note" in name:
        return "support-note"
    if "config" in name:
        return "config"
    return "general"


def is_collectable(path: Path, allowed_labels: tuple[str, ...]) -> bool:
    if not path.is_file():
        return False
    if any(part in SKIP_DIRS for part in path.parts):
        return False
    if path.suffix.lower() not in ALLOWED_SUFFIXES:
        return False
    if path.stat().st_size > MAX_BYTES:
        return False
    return label_for(path) in allowed_labels


def collect_evidence(plan: CollectionPlan) -> list[EvidenceRecord]:
    collection_root = plan.collection_root.resolve()
    bundle_root = plan.output_root.resolve() / plan.incident_id / "bundle"
    bundle_root.mkdir(parents=True, exist_ok=True)
    records: list[EvidenceRecord] = []
    for path in sorted(collection_root.rglob("*")):
        path = ensure_inside(collection_root, path)
        if not is_collectable(path, plan.allowed_labels):
            continue
        relative = path.relative_to(collection_root)
        destination = bundle_root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, destination)
        preview = ""
        if path.suffix.lower() in {".log", ".txt", ".md", ".csv", ".json"}:
            preview = redact_text(path.read_text(encoding="utf-8", errors="replace"))
        records.append(
            EvidenceRecord(
                incident_id=plan.incident_id,
                label=label_for(path),
                source_path=str(relative),
                bundle_path=str(destination.relative_to(plan.output_root.resolve())),
                sha256=sha256_file(destination),
                byte_size=destination.stat().st_size,
                preview=preview,
                collected_at_utc=datetime.now(UTC).isoformat(timespec="seconds"),
                observed_by=plan.requester,
            )
        )
    return sorted(records, key=lambda record: (record.label, record.source_path))


def write_reports(plan: CollectionPlan, records: list[EvidenceRecord]) -> tuple[Path, Path]:
    report_root = plan.output_root.resolve() / plan.incident_id
    report_root.mkdir(parents=True, exist_ok=True)
    json_path = report_root / "triage-report.json"
    md_path = report_root / "triage-report.md"
    payload = {
        "incident_id": plan.incident_id,
        "requester": plan.requester,
        "approver": plan.approver,
        "record_count": len(records),
        "records": [asdict(record) for record in records],
    }
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    lines = [
        f"# Triage Collection Report: {plan.incident_id}",
        "",
        f"- Requester: {plan.requester}",
        f"- Approver: {plan.approver}",
        f"- Records: {len(records)}",
        "",
    ]
    for record in records:
        lines.extend(
            [
                f"## {record.label}: {record.source_path}",
                "",
                f"- Bundle path: `{record.bundle_path}`",
                f"- SHA-256: `{record.sha256}`",
                f"- Bytes: {record.byte_size}",
                f"- Collected at UTC: {record.collected_at_utc}",
                f"- Preview: {record.preview or '[not previewed]'}",
                "",
            ]
        )
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return json_path, md_path


def run_cli(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Build a local incident triage collection bundle.")
    parser.add_argument("plan", type=Path)
    args = parser.parse_args(argv)
    plan = load_plan(args.plan)
    records = collect_evidence(plan)
    write_reports(plan, records)
    print(f"collected {len(records)} records for {plan.incident_id}")
    return 0


class TriageCollectionToolkitTests(unittest.TestCase):
    def make_plan(self, name: str, allowed_labels: tuple[str, ...] = ("auth-log", "support-note")) -> CollectionPlan:
        root = training_workspace(name)
        source = root / "source"
        output = root / "output"
        source.mkdir()
        output.mkdir()
        return CollectionPlan(
            incident_id="IR-2026-0142",
            requester="helpdesk",
            approver="security-manager",
            collection_root=source,
            output_root=output,
            allowed_labels=allowed_labels,
        )

    def test_collects_allowed_files_and_redacts_preview(self) -> None:
        plan = self.make_plan("collects-redacts")
        (plan.collection_root / "auth.log").write_text(
            "alice@example.com failed from 10.1.2.3 token=abc123456789xyz\n",
            encoding="utf-8",
        )
        records = collect_evidence(plan)
        self.assertEqual(1, len(records))
        self.assertEqual("auth-log", records[0].label)
        self.assertIn("[EMAIL]", records[0].preview)
        self.assertIn("[PRIVATE-IP]", records[0].preview)
        self.assertIn("[TOKEN]", records[0].preview)
        self.assertNotIn("abc123456789xyz", records[0].preview)

    def test_skips_disallowed_labels_suffixes_and_directories(self) -> None:
        plan = self.make_plan("skip-rules", allowed_labels=("support-note",))
        (plan.collection_root / "auth.log").write_text("should not collect\n", encoding="utf-8")
        (plan.collection_root / "ticket.md").write_text("approved note\n", encoding="utf-8")
        (plan.collection_root / "memory.bin").write_bytes(b"not allowed")
        git_dir = plan.collection_root / ".git"
        git_dir.mkdir()
        (git_dir / "ticket.md").write_text("hidden note\n", encoding="utf-8")
        records = collect_evidence(plan)
        self.assertEqual(["ticket.md"], [record.source_path for record in records])

    def test_rejects_outside_paths_and_nested_output(self) -> None:
        plan = self.make_plan("boundaries")
        outside = plan.collection_root.parent / "outside.log"
        with self.assertRaises(ValueError):
            ensure_inside(plan.collection_root, outside)
        nested = CollectionPlan(
            incident_id=plan.incident_id,
            requester=plan.requester,
            approver=plan.approver,
            collection_root=plan.collection_root,
            output_root=plan.collection_root / "reports",
            allowed_labels=plan.allowed_labels,
        )
        self.assertTrue(validate_plan(nested))

    def test_writes_reports_without_raw_sensitive_values(self) -> None:
        plan = self.make_plan("report-output")
        (plan.collection_root / "auth.log").write_text(
            "bob@example.com used authorization=abcdef1234567890 from 192.168.1.50\n",
            encoding="utf-8",
        )
        records = collect_evidence(plan)
        json_path, md_path = write_reports(plan, records)
        json_text = json_path.read_text(encoding="utf-8")
        md_text = md_path.read_text(encoding="utf-8")
        self.assertTrue(json_path.exists())
        self.assertTrue(md_path.exists())
        self.assertNotIn("bob@example.com", json_text)
        self.assertNotIn("abcdef1234567890", md_text)
        self.assertIn("SHA-256", md_text)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        unittest.main(argv=[sys.argv[0]])
    elif len(sys.argv) == 1:
        unittest.main(argv=[sys.argv[0]], exit=False)
    else:
        raise SystemExit(run_cli(sys.argv[1:]))
```

The toolkit is intentionally conservative. It collects from local fixtures, uses an allowlist, rejects unsafe output placement, records hashes, redacts previews, and writes deterministic reports.

## ⚠️ Common Mistakes

- Placing the output bundle inside the source folder, then collecting the report as new evidence.
- Previewing raw log text before redaction.
- Assuming copied metadata is complete forensic preservation.
- Treating label guessing as proof of evidence meaning.
- Adding live system collection before the local fixture workflow is tested.

## 💡 Reminder

The capstone succeeds when it makes an authorized handoff clearer and safer. It is not a replacement for an incident commander, legal guidance, or forensic tooling.

## 🧼 Clean-Code Lens

- Keep plan validation, collection, redaction, hashing, and reporting separate.
- Use dataclasses for plan and evidence records.
- Keep output deterministic with stable sorting.
- Fail closed when approval, scope, or boundaries are invalid.
- Test privacy expectations by checking that raw sensitive values are absent.

## 🧪 Practice Tasks

1. Add a `--dry-run` mode that lists planned collection records without copying files.
2. Add `max_records` to the plan and stop collection when the limit is reached.
3. Add a timeline section sorted by `collected_at_utc`.
4. Write a test that proves source files are unchanged after collection.
5. Add a handoff checklist for "owner review," "privacy review," and "escalation decision."

## ✅ Knowledge Check

1. Why must the output folder be separate from the collection folder?
2. Which functions enforce defensive boundaries in the capstone?
3. Why does the report include hashes for copied evidence?
4. What test proves redaction is applied before handoff?
5. Why should live system collection be excluded from this beginner capstone?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: avoid recursive collection, clean source, predictable bundle
END

QUESTION 2
BEGIN
  CONSIDER: validate_plan, ensure_inside, is_collectable, allowed labels
END

QUESTION 3
BEGIN
  CONSIDER: integrity, later comparison, copied bytes, review trail
END

QUESTION 4
BEGIN
  CONSIDER: raw email absent, token absent, placeholders present, JSON and Markdown
END

QUESTION 5
BEGIN
  CONSIDER: authorization, privacy, platform risk, deterministic training fixtures
END
```

## 🔗 Resources

- [Python 3.14 `argparse`](https://docs.python.org/3.14/library/argparse.html)
- [Python 3.14 `hashlib`](https://docs.python.org/3.14/library/hashlib.html)
- [Python 3.14 `json`](https://docs.python.org/3.14/library/json.html)
- [Python 3.14 `pathlib`](https://docs.python.org/3.14/library/pathlib.html)
- [Python 3.14 `re`](https://docs.python.org/3.14/library/re.html)
- [Python 3.14 `shutil`](https://docs.python.org/3.14/library/shutil.html)
- [Python 3.14 `unittest`](https://docs.python.org/3.14/library/unittest.html)
- [NIST SP 800-61 Rev. 2: Computer Security Incident Handling Guide](https://csrc.nist.gov/pubs/sp/800/61/r2/final)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

## 🧭 Takeaways

- Incident support automation is most valuable when it is scoped, boring, and repeatable.
- Evidence bundles should preserve originals and document copied files.
- Redacted previews make handoff safer.
- Tests turn security guardrails into behavior the team can trust.
