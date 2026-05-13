from dataclasses import dataclass, asdict
from pathlib import Path
import json
import shutil
import unittest


@dataclass(frozen=True)
class RunMetadata:
    account_alias: str
    account_id: str
    region: str
    service: str
    mode: str


@dataclass(frozen=True)
class RunSummary:
    planned_updates: int
    planned_no_ops: int
    applied_updates: int
    skipped: int
    failed: int


def reset_output(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True)


def mask_account_id(account_id: str) -> str:
    if len(account_id) < 4:
        return "***"
    return f"***{account_id[-4:]}"


def build_evidence(metadata: RunMetadata, summary: RunSummary) -> dict[str, object]:
    if metadata.mode not in {"dry-run", "apply"}:
        raise ValueError("mode must be dry-run or apply")
    return {
        "metadata": {
            "account_alias": metadata.account_alias,
            "account_id": mask_account_id(metadata.account_id),
            "region": metadata.region,
            "service": metadata.service,
            "mode": metadata.mode,
        },
        "summary": asdict(summary),
        "next_review": "inspect failed items before rerun" if summary.failed else "review evidence and keep with change ticket",
    }


def write_evidence_bundle(output_dir: Path, metadata: RunMetadata, summary: RunSummary) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    payload = build_evidence(metadata, summary)
    (output_dir / "run-evidence.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    handoff = (
        f"{metadata.mode} {metadata.service} tag run in {metadata.account_alias}/{metadata.region}\n"
        f"planned_updates={summary.planned_updates}; applied_updates={summary.applied_updates}; failed={summary.failed}\n"
        f"next_review={payload['next_review']}\n"
    )
    (output_dir / "handoff.txt").write_text(handoff, encoding="utf-8")
    return payload


class EvidenceBundleTests(unittest.TestCase):
    def test_writes_redacted_json_and_handoff(self) -> None:
        root = Path(".verification-temp") / "tag-evidence"
        reset_output(root)
        metadata = RunMetadata("dev-platform", "123456789012", "us-east-1", "compute", "dry-run")
        summary = RunSummary(2, 1, 0, 0, 0)
        payload = write_evidence_bundle(root, metadata, summary)
        saved = json.loads((root / "run-evidence.json").read_text(encoding="utf-8"))
        handoff = (root / "handoff.txt").read_text(encoding="utf-8")
        self.assertEqual(saved, payload)
        self.assertEqual(saved["metadata"]["account_id"], "***9012")
        self.assertNotIn("123456789012", handoff)
        self.assertIn("planned_updates=2", handoff)

    def test_invalid_mode_is_rejected(self) -> None:
        metadata = RunMetadata("dev", "1234", "us-east-1", "compute", "force")
        summary = RunSummary(0, 0, 0, 0, 0)
        with self.assertRaises(ValueError):
            build_evidence(metadata, summary)


if __name__ == "__main__":
    unittest.main()
