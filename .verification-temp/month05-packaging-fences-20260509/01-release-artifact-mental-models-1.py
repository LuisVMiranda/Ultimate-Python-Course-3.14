from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ArtifactSummary:
    name: str
    kind: str
    safe_to_inspect_locally: bool
    note: str


def classify_artifact(path: Path) -> ArtifactSummary:
    name = path.name

    if name.endswith(".whl"):
        return ArtifactSummary(name, "wheel", True, "ZIP-based built distribution")

    if name.endswith(".tar.gz"):
        return ArtifactSummary(name, "sdist", True, "tar archive with source files")

    if name.endswith(".zip"):
        return ArtifactSummary(name, "archive", False, "not every ZIP is a wheel")

    return ArtifactSummary(name, "unknown", False, "not a standard release artifact")


def summarize(paths: list[Path]) -> list[ArtifactSummary]:
    return [classify_artifact(path) for path in paths]


if __name__ == "__main__":
    demo_paths = [
        Path("ledger-tools-0.1.0-py3-none-any.whl"),
        Path("ledger-tools-0.1.0.tar.gz"),
        Path("notes.zip"),
        Path("README.md"),
    ]

    for item in summarize(demo_paths):
        print(f"{item.name}: {item.kind} - {item.note}")