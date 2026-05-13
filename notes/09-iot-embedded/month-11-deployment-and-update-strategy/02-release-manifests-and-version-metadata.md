# Release Manifests and Version Metadata

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a release manifest is in plain language.
- Validate required release metadata from a local JSON file.
- Reject unsafe manifest fields such as secrets, live URLs, and exact device identifiers.
- Convert raw manifest data into a small typed Python object.

## 🧠 Layman Explanation

A release manifest is the label on a carefully packed box. The box might contain software, but the label tells reviewers what version it is, what devices it is meant for, what file should be checked, and what recovery plan exists if something goes wrong.

> Key mental model: a manifest lets people and programs inspect the same release facts before the package moves.

## 🌍 Why This Matters

Without a manifest, deployment review becomes guesswork. A developer may know what changed, but an operator, tester, security reviewer, or future maintainer needs structured facts. JSON is a practical teaching format because it is readable, common, and supported by Python's standard library.

| Manifest field | Why it matters | Example rule |
|---|---|---|
| `version` | Identifies the release | Must not be empty |
| `target_model` | Limits compatible devices | Must be a known teaching model |
| `minimum_python` | Records runtime expectation | Must match the course baseline |
| `package_file` | Points to local artifact | Must be relative |
| `sha256` | Allows integrity check | Must be 64 hex characters |
| `rollback_version` | Names recovery target | Must not be empty |
| `rollout_percent` | Limits first blast radius | Usually small at first |

## 📚 Concept Walkthrough

Manifest validation has two jobs:

1. Shape validation checks whether required keys exist and have usable types.
2. Policy validation checks whether values are acceptable for this release process.

The second job is where safety lives. A string can be valid JSON and still be unsafe. For this course, manifests must not contain credentials, real hostnames, live update URLs, exact device identifiers, or exact locations. Real deployment systems can store sensitive references in controlled infrastructure, but beginner release examples should not normalize secret handling in lesson files.

## 💻 Code Example

```python
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ReleaseManifest:
    version: str
    target_model: str
    minimum_python: str
    package_file: str
    sha256: str
    rollout_percent: int
    rollback_version: str


SENSITIVE_KEY_PARTS = ("password", "secret", "token", "private_key", "url", "hostname", "ip_address", "device_id", "location")


def reject_sensitive_manifest_keys(raw: dict[str, Any]) -> None:
    for key in raw:
        lowered = str(key).lower()
        if any(part in lowered for part in SENSITIVE_KEY_PARTS):
            raise ValueError("manifest contains sensitive or live-infrastructure-looking keys")


def require_text(raw: dict[str, Any], key: str) -> str:
    value = raw.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} must be non-empty text")
    return value.strip()


def validate_sha256(value: str) -> str:
    normalized = value.strip().lower()
    if len(normalized) != 64:
        raise ValueError("sha256 must be 64 hex characters")
    if any(character not in "0123456789abcdef" for character in normalized):
        raise ValueError("sha256 must contain only hex characters")
    return normalized


def validate_manifest(raw: dict[str, Any]) -> ReleaseManifest:
    reject_sensitive_manifest_keys(raw)
    package_file = require_text(raw, "package_file")
    if Path(package_file).is_absolute() or ".." in Path(package_file).parts:
        raise ValueError("package_file must be a safe relative path")

    manifest = ReleaseManifest(
        version=require_text(raw, "version"),
        target_model=require_text(raw, "target_model"),
        minimum_python=require_text(raw, "minimum_python"),
        package_file=package_file,
        sha256=validate_sha256(require_text(raw, "sha256")),
        rollout_percent=int(raw.get("rollout_percent", -1)),
        rollback_version=require_text(raw, "rollback_version"),
    )

    if manifest.minimum_python != "3.14":
        raise ValueError("this course release checklist expects Python 3.14")
    if manifest.target_model not in {"sim-sensor-v1", "sim-gateway-v1"}:
        raise ValueError("unknown teaching target model")
    if not 0 <= manifest.rollout_percent <= 10:
        raise ValueError("first rollout must be between 0 and 10 percent")
    return manifest


def load_manifest(path: Path) -> ReleaseManifest:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("manifest must be a JSON object")
    return validate_manifest(raw)


demo_raw = {
    "version": "2.3.0",
    "target_model": "sim-sensor-v1",
    "minimum_python": "3.14",
    "package_file": "packages/sensor-release.zip",
    "sha256": "a" * 64,
    "rollout_percent": 5,
    "rollback_version": "2.2.1",
}

print(validate_manifest(demo_raw))
```

## ⚠️ Common Mistakes

- Accepting any JSON object just because it parses successfully.
- Allowing absolute paths or `..` path segments in local artifact references.
- Storing real update URLs, tokens, serial numbers, hostnames, or exact locations in learner manifests.
- Treating a version string as enough information to approve a release.
- Forgetting that rollout limits are policy, not just formatting.

## 💡 Reminder

Parsing answers "is this readable JSON?" Validation answers "is this acceptable for our release process?"

## 🧼 Clean-Code Lens

- Keep raw JSON loading separate from manifest validation.
- Use small helper functions for repeated validation rules.
- Return a typed object once data is trusted enough for the next local step.
- Keep policy decisions explicit and easy to test.

## 🧪 Practice Tasks

1. Add a `release_notes` field and reject values longer than 500 characters.
2. Add a `requires_power_check` Boolean field for battery-powered devices.
3. Create one valid manifest and three invalid manifests.
4. Write a short explanation of why `package_file` should be relative in this lesson.

## ✅ Knowledge Check

1. What is the main purpose of a release manifest?
2. Why does the code reject sensitive-looking keys?
3. Why is `json.loads()` not enough validation?
4. Why should `package_file` be a relative path in this course example?
5. What does the rollout percentage protect?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: structured release facts, privacy, parse versus validate, path safety, blast radius
  WATCH: treating JSON syntax as release approval
END

PRACTICE
BEGIN
  CONSIDER: release_notes length, Boolean parsing, valid and invalid fixtures, relative artifact path
  WATCH: adding real URLs, tokens, hostnames, exact device IDs, or absolute paths
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Official Python 3.14 documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- A release manifest makes deployment facts reviewable by people and programs.
- Validation must cover both shape and policy.
- Beginner deployment examples should stay local, relative-path based, and privacy-safe.
