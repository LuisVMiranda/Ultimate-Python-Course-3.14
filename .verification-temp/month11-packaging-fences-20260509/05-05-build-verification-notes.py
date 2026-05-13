from pathlib import Path
import json


EVIDENCE = {
    "project": "ticket-notes",
    "version": "0.9.0",
    "source_manifest": {
        "file_count": 4,
        "sha256": "5f70bf18a08600701644c5d3427b7f32002d95d3a96cc8333c96faf880f903c4",
    },
    "environment": {
        "python_version": "3.14",
        "build_backend": "example_backend.build",
        "timestamp_policy": "fixed before real builds",
    },
    "artifacts": [
        {
            "name": "ticket_notes-0.9.0-py3-none-any.whl",
            "sha256": "0d9ffb5ecbfa3f1f2b97e207f8057dc98fce678580a98ca8c889c44c2d2e7a11",
        },
        {
            "name": "ticket_notes-0.9.0.tar.gz",
            "sha256": "50dff6e63816fe3ed2c5f05e03cecd76b31c420d7c92831832e73dd52c301505",
        },
    ],
    "warnings": ["Clean install still needs a separate environment."],
    "blockers": [],
    "remaining_gates": [
        "independent rebuild",
        "clean install test",
        "security review",
        "release-owner approval",
        "post-release monitoring",
    ],
}


def bullet_list(items: list[str]) -> str:
    if not items:
        return "- None recorded\n"
    return "".join(f"- {item}\n" for item in items)


def artifact_table(artifacts: list[dict[str, str]]) -> str:
    lines = ["| Artifact | SHA-256 |", "|---|---|"]
    for artifact in artifacts:
        lines.append(f"| `{artifact['name']}` | `{artifact['sha256']}` |")
    return "\n".join(lines) + "\n"


def build_note(evidence: dict[str, object]) -> str:
    source = evidence["source_manifest"]
    environment = evidence["environment"]
    artifacts = evidence["artifacts"]
    warnings = evidence["warnings"]
    blockers = evidence["blockers"]
    gates = evidence["remaining_gates"]

    if not isinstance(source, dict) or not isinstance(environment, dict):
        raise ValueError("Evidence is missing structured source or environment data")
    if not isinstance(artifacts, list):
        raise ValueError("Evidence artifacts must be a list")

    status = (
        "No local blockers found; release-owner approval still required."
        if blockers == []
        else "Blocked before release-owner approval."
    )

    return (
        f"# Build Verification Notes: {evidence['project']} {evidence['version']}\n\n"
        f"## Status\n\n{status}\n\n"
        "## Source Evidence\n\n"
        f"- Files reviewed: {source['file_count']}\n"
        f"- Source manifest SHA-256: `{source['sha256']}`\n\n"
        "## Environment Record\n\n"
        f"- Python version: {environment['python_version']}\n"
        f"- Build backend: `{environment['build_backend']}`\n"
        f"- Timestamp policy: {environment['timestamp_policy']}\n\n"
        "## Artifact Evidence\n\n"
        f"{artifact_table(artifacts)}\n"
        "## Warnings\n\n"
        f"{bullet_list(warnings)}\n"
        "## Blockers\n\n"
        f"{bullet_list(blockers)}\n"
        "## Remaining Gates\n\n"
        f"{bullet_list(gates)}\n"
        "## Safety Notes\n\n"
        "- No upload was attempted.\n"
        "- No credentials were read or written.\n"
        "- No package index was contacted.\n"
    )


def main() -> None:
    root = Path("generated/month11-build-notes")
    root.mkdir(parents=True, exist_ok=True)
    evidence_path = root / "verification-evidence.json"
    note_path = root / "build-verification-notes.md"
    evidence_path.write_text(json.dumps(EVIDENCE, indent=2), encoding="utf-8")
    note_path.write_text(build_note(EVIDENCE), encoding="utf-8")
    print(f"Wrote {note_path}")


if __name__ == "__main__":
    main()