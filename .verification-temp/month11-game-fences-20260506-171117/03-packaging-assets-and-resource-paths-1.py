from dataclasses import dataclass
from pathlib import PurePosixPath


ALLOWED_SUFFIXES = {".json", ".png", ".wav", ".txt"}


@dataclass(frozen=True)
class AssetEntry:
    key: str
    path: str


def validate_asset(entry: AssetEntry) -> list[str]:
    issues: list[str] = []
    path = PurePosixPath(entry.path)
    if not entry.key.strip():
        issues.append("asset key is empty")
    if path.is_absolute():
        issues.append("asset path must be relative")
    if ".." in path.parts:
        issues.append("asset path must not climb out of the project")
    if path.suffix.lower() not in ALLOWED_SUFFIXES:
        issues.append(f"unsupported asset suffix: {path.suffix}")
    if len(path.parts) < 2:
        issues.append("asset path should include a category folder")
    return issues


def validate_manifest(entries: tuple[AssetEntry, ...]) -> dict[str, list[str]]:
    return {
        entry.key: problems
        for entry in entries
        if (problems := validate_asset(entry))
    }


def main() -> None:
    manifest = (
        AssetEntry("level-1", "levels/level01.json"),
        AssetEntry("jump", "audio/jump.wav"),
        AssetEntry("bad", "../private/debug.log"),
    )
    print(validate_manifest(manifest))


if __name__ == "__main__":
    main()
