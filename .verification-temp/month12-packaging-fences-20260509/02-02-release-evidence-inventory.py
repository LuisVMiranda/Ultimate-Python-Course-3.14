from pathlib import PurePosixPath
import json


REQUIRED_EVIDENCE = {
    "metadata": "pyproject.toml",
    "readme": "README.md",
    "license": "LICENSE",
    "source": "src/ticket_notes/__init__.py",
    "tests": "tests/test_formatting.py",
    "artifact_notes": "release/artifacts.json",
    "reproducibility_notes": "release/reproducibility.json",
    "boundary_note": "release/boundaries.json",
}


def normalize_path(value: str) -> str:
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"Unsafe inventory path: {value}")
    return path.as_posix()


def build_inventory(existing_paths: set[str]) -> dict[str, object]:
    normalized = {normalize_path(path) for path in existing_paths}
    evidence = {
        name: {"path": path, "present": path in normalized}
        for name, path in REQUIRED_EVIDENCE.items()
    }
    missing = [name for name, item in evidence.items() if not item["present"]]
    return {
        "evidence": evidence,
        "missing": missing,
        "package_index_contacted": False,
        "credentials_read": False,
        "upload_attempted": False,
    }


demo_paths = {
    "pyproject.toml",
    "README.md",
    "LICENSE",
    "src/ticket_notes/__init__.py",
    "tests/test_formatting.py",
    "release/boundaries.json",
}

print(json.dumps(build_inventory(demo_paths), indent=2))
