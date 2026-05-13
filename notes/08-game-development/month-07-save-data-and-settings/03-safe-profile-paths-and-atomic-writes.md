# Safe Profile Paths And Atomic Writes

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Choose a local profile directory for game saves.
- Keep save paths inside an allowed folder.
- Write JSON through a temporary file before replacing the save.
- Explain why games should not write to disk every frame.

## 🧠 Layman Explanation

Saving a file should be like putting a note into one labeled drawer. The game should not let a filename sneak into another drawer, and it should not tear up the old note until the new one is ready.

> Key mental model: choose the save folder first, then prove every save path stays inside it.

## 🌍 Why This Matters

Save systems touch the filesystem, so they are security and reliability boundaries. A careless path can write outside the intended folder. A crash during a write can leave a half-written file. Repeated disk writes can cause stutters and unnecessary wear.

## 📚 Concept Walkthrough

| Technique | Purpose | Game Example |
|---|---|---|
| Profile root | One allowed folder for saves | `profiles/default/profile.json` |
| Path resolution | Check final location | Prevent `../outside.json` |
| Temporary file | Write new data separately first | `profile.tmp` |
| Replace operation | Swap complete file into place | Keep old save until new save is ready |

## 💻 Code Example

```python
import json
from pathlib import Path


def workspace_demo_root() -> Path:
    root = Path(".example-temp") / "profile-path-demo" / "profiles"
    root.mkdir(parents=True, exist_ok=True)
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
    profile_root = workspace_demo_root()
    save_path = resolve_inside(profile_root, "default/profile.json")
    write_json_safely(save_path, {"schema_version": 1, "best_score": 250})
    print(read_json(save_path))
```

This example uses a workspace-local throwaway directory for demonstration. A real local game would choose a stable application profile folder, then apply the same boundary checks.

## ⚠️ Common Mistakes

- Joining user-provided filenames directly onto important directories.
- Writing directly over the only save file before the new content is complete.
- Saving every frame instead of saving at checkpoints, menu exits, or meaningful events.
- Printing full local paths in user-facing error messages.

## 💡 Reminder

The save path is part of the input surface. Validate it like a command or setting.

## 🧼 Clean-Code Lens

- Keep path validation separate from JSON serialization.
- Use `Path` objects instead of manual string path manipulation.
- Write through a temporary file, then replace.
- Save on events such as level completion, profile changes, or quit.

## 🧪 Practice Tasks

1. Reject profile names containing path separators.
2. Add a `settings.json` path beside `profile.json`.
3. Describe when your game should save progress.
4. Explain why per-frame saves are inefficient.

## ✅ Knowledge Check

1. Why should a game resolve paths before writing?
2. What problem does a temporary file reduce?
3. Why is `pathlib.Path` preferable to manual path strings?
4. What is one safe moment to save progress?
5. Why should a game avoid exposing full local paths in player messages?

## 🔑 Answer-Key Pointers

```text
TASK 1
BEGIN
  CONSIDER: slash, backslash, empty name, length limit, allowed characters
END

TASK 2
BEGIN
  CONSIDER: same root, fixed filename, resolve_inside check
END

TASK 3
BEGIN
  CONSIDER: checkpoint, level clear, settings apply, graceful quit
END

TASK 4
BEGIN
  CONSIDER: disk cost, stutter, file wear, unnecessary repeated data
END
```

## 🔗 Resources

- [Official Python documentation: pathlib](https://docs.python.org/3.14/library/pathlib.html)
- [Official Python documentation: json](https://docs.python.org/3.14/library/json.html)

## 🧭 Takeaways

- Save files need path boundaries.
- Temporary-file replacement protects against partial writes.
- Save on meaningful events, not every frame.
