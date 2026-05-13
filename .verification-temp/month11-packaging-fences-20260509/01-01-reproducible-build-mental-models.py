from pathlib import Path
import hashlib
import json


SOURCE_FILES = {
    "pyproject.toml": """
[project]
name = "receipt-checker"
version = "2.0.0"
requires-python = ">=3.14"
""",
    "src/receipt_checker/__init__.py": '__all__ = ["normalize_total"]\n',
    "src/receipt_checker/totals.py": """
from decimal import Decimal


def normalize_total(value: str) -> Decimal:
    return Decimal(value).quantize(Decimal("0.01"))
""",
}


def write_demo_source(root: Path) -> None:
    for relative_path, content in SOURCE_FILES.items():
        path = root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content.strip() + "\n", encoding="utf-8")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def source_manifest(root: Path) -> list[dict[str, str]]:
    files = sorted(path for path in root.rglob("*") if path.is_file())
    return [
        {
            "path": path.relative_to(root).as_posix(),
            "sha256": sha256_file(path),
        }
        for path in files
    ]


def main() -> None:
    root = Path("generated/month11-mental-models/source")
    report = Path("generated/month11-mental-models/source-manifest.json")
    write_demo_source(root)
    manifest = source_manifest(root)
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Wrote {report}")


if __name__ == "__main__":
    main()