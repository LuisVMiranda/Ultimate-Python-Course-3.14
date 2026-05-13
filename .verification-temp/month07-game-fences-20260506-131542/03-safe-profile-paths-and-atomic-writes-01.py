import json
from pathlib import Path
from tempfile import TemporaryDirectory


def workspace_temp_root() -> Path:
    root = Path(".example-temp")
    root.mkdir(exist_ok=True)
    return root


def resolve_inside(root: Path, relative_name: str) -> Path:
    if not relative_name.endswith(".json"):
        raise ValueError("Save files must use the .json extension.")

    root_resolved = root.resolve()
    candidate = (root_resolved / relative_name).resolve()

    if root_resolved != candidate and root_resolved not in candidate.parents:
        raise ValueError("Save path escapes the profile folder.")
    return candidate


def write_json_safely(path: Path, data: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    text = json.dumps(data, indent=2, sort_keys=True)
    temporary_path.write_text(text, encoding="utf-8")
    temporary_path.replace(path)


def read_json(path: Path) -> dict[str, object]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("Expected a JSON object.")
    return raw


if __name__ == "__main__":
    with TemporaryDirectory(dir=workspace_temp_root()) as folder:
        profile_root = Path(folder) / "profiles"
        save_path = resolve_inside(profile_root, "default/profile.json")
        write_json_safely(save_path, {"schema_version": 1, "best_score": 250})
        print(read_json(save_path))
