from dataclasses import dataclass
from pathlib import Path
import json


@dataclass(frozen=True)
class RepeatabilityEvidence:
    has_pyproject: bool
    has_lock_note: bool
    has_test_note: bool
    claims_lock_proves_security: bool


def create_demo_evidence(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / "pyproject.toml").write_text(
        "[project]\n"
        "name = 'ledger-tools'\n"
        "version = '0.8.0'\n"
        "requires-python = '>=3.14'\n"
        "dependencies = ['python-dateutil>=2.9']\n",
        encoding="utf-8",
    )
    (root / "lock-review.json").write_text(
        json.dumps(
            {
                "tool": "fictional-local-resolver",
                "environment": "python-3.14-training",
                "lock_file_reviewed": True,
                "tests_passed": True,
                "claim": "Lock evidence supports repeatability but does not prove security.",
            },
            indent=2,
        ),
        encoding="utf-8",
    )


def read_evidence(root: Path) -> RepeatabilityEvidence:
    lock_path = root / "lock-review.json"
    lock_text = lock_path.read_text(encoding="utf-8") if lock_path.exists() else ""
    lower_lock_text = lock_text.lower()

    return RepeatabilityEvidence(
        has_pyproject=(root / "pyproject.toml").exists(),
        has_lock_note=lock_path.exists(),
        has_test_note='"tests_passed": true' in lower_lock_text,
        claims_lock_proves_security="proves security" in lower_lock_text,
    )


def review_repeatability(evidence: RepeatabilityEvidence) -> list[str]:
    findings: list[str] = []
    if not evidence.has_pyproject:
        findings.append("missing pyproject.toml")
    if not evidence.has_lock_note:
        findings.append("missing lock review note")
    if not evidence.has_test_note:
        findings.append("missing test evidence note")
    if evidence.claims_lock_proves_security:
        findings.append("lock file claim is too strong")
    return findings


def main() -> None:
    root = Path("generated/month08-repeatability")
    create_demo_evidence(root)
    findings = review_repeatability(read_evidence(root))

    if findings:
        print("\n".join(findings))
    else:
        print("repeatability evidence ready for review")


if __name__ == "__main__":
    main()
