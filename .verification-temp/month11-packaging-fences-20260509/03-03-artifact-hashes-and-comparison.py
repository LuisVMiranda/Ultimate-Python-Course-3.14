from pathlib import Path
import hashlib
import json


ARTIFACTS_A = {
    "ticket_notes-0.9.0-py3-none-any.whl": "wheel-bytes-v1\n",
    "ticket_notes-0.9.0.tar.gz": "source-bytes-v1\n",
}

ARTIFACTS_B = {
    "ticket_notes-0.9.0-py3-none-any.whl": "wheel-bytes-v1\n",
    "ticket_notes-0.9.0.tar.gz": "source-bytes-v1\n",
}


def write_artifacts(root: Path, artifacts: dict[str, str]) -> None:
    root.mkdir(parents=True, exist_ok=True)
    for filename, content in artifacts.items():
        (root / filename).write_text(content, encoding="utf-8")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def artifact_manifest(root: Path) -> dict[str, dict[str, object]]:
    manifest: dict[str, dict[str, object]] = {}
    for path in sorted(root.iterdir()):
        if path.is_file():
            manifest[path.name] = {
                "size": path.stat().st_size,
                "sha256": sha256_file(path),
            }
    return manifest


def compare_manifests(
    expected: dict[str, dict[str, object]],
    actual: dict[str, dict[str, object]],
) -> dict[str, object]:
    expected_names = set(expected)
    actual_names = set(actual)
    common_names = sorted(expected_names & actual_names)
    changed = [
        name
        for name in common_names
        if expected[name]["sha256"] != actual[name]["sha256"]
    ]

    return {
        "missing": sorted(expected_names - actual_names),
        "unexpected": sorted(actual_names - expected_names),
        "changed": changed,
        "matching": [
            name
            for name in common_names
            if expected[name]["sha256"] == actual[name]["sha256"]
        ],
        "ready_for_review": not changed
        and not (expected_names - actual_names)
        and not (actual_names - expected_names),
    }


def main() -> None:
    base = Path("generated/month11-artifact-comparison")
    expected_root = base / "expected-artifacts"
    actual_root = base / "actual-artifacts"
    report_path = base / "artifact-comparison-report.json"

    write_artifacts(expected_root, ARTIFACTS_A)
    write_artifacts(actual_root, ARTIFACTS_B)
    expected = artifact_manifest(expected_root)
    actual = artifact_manifest(actual_root)
    report = {
        "expected": expected,
        "actual": actual,
        "comparison": compare_manifests(expected, actual),
        "live_publish_attempted": False,
    }
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Wrote {report_path}")


if __name__ == "__main__":
    main()