# Build Verification Notes

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design build verification notes for a package release.
- Separate facts, warnings, blockers, and remaining approval gates.
- Create a deterministic local Markdown report from JSON evidence.
- Explain why build verification notes are not the same as publishing.

## 🧠 Layman Explanation

Build verification notes are the maintainer's lab notebook. They do not make the package correct by themselves. They record what was checked, what matched, what did not match, and what still needs a person to decide.

> Key mental model: verification notes turn scattered release evidence into a reviewable decision record.

A useful note should be boring and specific. It should name the package, version, source evidence, artifact hashes, archive review result, environment record, warnings, blockers, and remaining gates such as clean install tests, vulnerability review, approval, and post-release monitoring.

## 🌍 Why This Matters

Teams often lose release context in chat messages, terminal scrollback, or local folders. A build verification note makes the review portable. A future maintainer can read it and understand what happened without rerunning every command immediately.

This lesson uses fictional JSON evidence and writes a local Markdown note under `generated/`. It does not build packages, install packages, upload anything, or read credentials.

## 📚 Concept Walkthrough

| Note Section | Purpose | Example Content |
|---|---|---|
| Release identity | Names the package and version | `ticket-notes 0.9.0` |
| Source evidence | Links source manifest to artifact review | Manifest hash and file count |
| Environment | Records context | Python version and build backend |
| Artifact evidence | Shows reviewed outputs | File names and SHA-256 hashes |
| Warnings | Calls for attention | TestPyPI rehearsal still needed |
| Blockers | Stops release movement | Missing source distribution |
| Remaining gates | Keeps humility | Clean install, approval, monitoring |

The note should avoid vague status words. "Ready" is weaker than "No local blockers found; release-owner approval still required."

## 💻 Code Example

This script turns fictional verification evidence into a Markdown note under `generated/month11-build-notes/`.

```python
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
```

The report is meant to be read by a maintainer. It should make the next decision easier, not hide the remaining work.

## ⚠️ Common Mistakes

- Writing "approved" when only local checks passed.
- Mixing warnings and blockers in one vague list.
- Omitting remaining gates after a successful local review.
- Recording hashes without naming the artifact files.
- Including private paths, credentials, or internal index names in public notes.

## 💡 Reminder

A verification note should make the release easier to challenge, not harder.

## 🧼 Clean-Code Lens

- Keep report rendering separate from evidence creation.
- Use tables for artifact hashes so reviewers can scan quickly.
- Use precise status language that preserves approval boundaries.
- Fail clearly when evidence has the wrong shape.
- Record negative safety facts such as no upload and no credential handling.

## 🧪 Practice Tasks

1. Add a blocker and confirm the status changes.
2. Add a third artifact and inspect the table.
3. Add a `reviewer` field and decide where it belongs in the note.
4. Replace one hash with `missing` and write the blocker text.
5. Draft a release-owner comment based only on the generated note.

## ✅ Knowledge Check

1. Why should verification notes separate blockers from warnings?
2. Why should remaining gates appear even when local checks pass?
3. Why is "No local blockers found" better than "Approved"?
4. What makes artifact hashes easier to review in a table?
5. Why should safety notes mention uploads and credentials?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: stop condition, attention item, decision clarity
END

QUESTION 2
BEGIN
  CONSIDER: humility, separate environments, human approval
END

QUESTION 3
BEGIN
  CONSIDER: local evidence, approval boundary, release owner
END

QUESTION 4
BEGIN
  CONSIDER: artifact name, fingerprint, scanning
END

QUESTION 5
BEGIN
  CONSIDER: safety claim, no secrets, no public action
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Python Packaging User Guide: Package formats](https://packaging.python.org/en/latest/discussions/package-formats/)
- [Python Packaging User Guide: build-details.json](https://packaging.python.org/en/latest/specifications/build-details/)
- [Python Packaging User Guide: pylock.toml specification](https://packaging.python.org/en/latest/specifications/pylock-toml/)

## 🧭 Takeaways

- Build verification notes organize release evidence into a readable decision record.
- Good notes distinguish facts, warnings, blockers, and remaining gates.
- Local verification supports professional review but does not publish or approve the package.
