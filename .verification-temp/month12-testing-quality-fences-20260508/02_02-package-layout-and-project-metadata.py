from __future__ import annotations


REQUIRED_FILES = {
    "pyproject.toml",
    "README.md",
    "src/support_tools/__init__.py",
    "tests/test_receipts.py",
    ".github/workflows/quality.yml",
}


def normalize_project_paths(paths: list[str]) -> set[str]:
    cleaned: set[str] = set()
    for path in paths:
        normalized = path.strip().replace("\\", "/")
        if normalized and not normalized.startswith(("/", "../")):
            cleaned.add(normalized)
    return cleaned


def missing_package_files(paths: list[str]) -> list[str]:
    present = normalize_project_paths(paths)
    return sorted(REQUIRED_FILES - present)


def describe_layout(paths: list[str]) -> str:
    missing = missing_package_files(paths)
    if missing:
        return "Missing required files: " + ", ".join(missing)
    return "Package layout has the required portfolio files."


if __name__ == "__main__":
    sample_paths = [
        "pyproject.toml",
        "README.md",
        "src/support_tools/__init__.py",
        "tests/test_receipts.py",
        ".github/workflows/quality.yml",
    ]
    print(describe_layout(sample_paths))