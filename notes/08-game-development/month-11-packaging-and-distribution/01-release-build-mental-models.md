# Release Build Mental Models

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain what a release build is in everyday language.
- Separate source code, development tools, build artifacts, and player-facing files.
- Identify common release risks before a player sees them.
- Write a small release-readiness checker for a Python game project.

## 🧠 Layman Explanation

A game prototype is like food cooked in your own kitchen: you know where everything is, and you can fix mistakes while you work. A release build is like a packed lunch for someone else. It must contain what the player needs, leave out your private clutter, and be easy to open without you standing beside them.

> Key mental model: a release build is not "my project folder copied somewhere else"; it is a small, intentional package made for someone else to run.

## 🌍 Why This Matters

Professional game teams care about releases because small packaging mistakes break trust. A game can have correct mechanics and still fail if the launch command is unclear, assets are missing, debug files leak, or the build only works on the developer's computer.

| Thing | During development | In a release |
|---|---|---|
| Source files | Edited constantly | Included only when needed |
| Virtual environment | Local and disposable | Recreated from instructions |
| Assets | May be messy | Declared, validated, and included |
| Debug output | Helpful to developers | Limited and privacy-aware |
| Launch path | Flexible | Clear and repeatable |

## 📚 Concept Walkthrough

A release process should answer four questions:

| Question | Good Answer | Risky Answer |
|---|---|---|
| What should launch? | One documented entry point | "Run whatever file seems right" |
| What files are required? | A checked asset list | Manual memory |
| What can be excluded? | Caches, editor files, private reports | Whole project folder |
| How do we verify it? | Smoke tests and checklist | Open it once and hope |

## 💻 Code Example

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class ReleaseProject:
    name: str
    entry_point: str
    required_files: tuple[str, ...]
    excluded_files: tuple[str, ...]


def validate_release_plan(project: ReleaseProject) -> list[str]:
    issues: list[str] = []
    if not project.name.strip():
        issues.append("missing project name")
    if ":" not in project.entry_point:
        issues.append("entry point should look like package.module:function")
    if not project.required_files:
        issues.append("no required files declared")
    for filename in project.excluded_files:
        if filename.endswith((".env", ".sqlite", ".log")):
            continue
        issues.append(f"review excluded file name: {filename}")
    return issues


def main() -> None:
    plan = ReleaseProject(
        name="Star Orchard",
        entry_point="star_orchard.__main__:main",
        required_files=("pyproject.toml", "src/star_orchard/__main__.py", "assets/levels/level01.json"),
        excluded_files=(".env", "debug.log"),
    )
    issues = validate_release_plan(plan)
    print("release plan ready" if not issues else issues)


if __name__ == "__main__":
    main()
```

## ⚠️ Common Mistakes

- Shipping the entire development folder instead of a planned artifact.
- Forgetting that virtual environments are disposable and machine-specific.
- Depending on absolute paths from your own computer.
- Testing only from the source tree, not from the build output.
- Leaving debug logs, secrets, or private profile data near the release.

## 💡 Reminder

Treat release work as engineering, not as a last-minute copy operation.

## 🧼 Clean-Code Lens

- Keep release metadata separate from gameplay logic.
- Name entry points clearly.
- Validate build inputs before creating artifacts.
- Keep release reports small and privacy-aware.
- Prefer repeatable checks over manual memory.

## 🧪 Practice Tasks

1. List the files your current game prototype truly needs to launch.
2. List files that should never be distributed, such as local logs or `.env` files.
3. Write a release checklist with "must pass" and "nice to have" categories.
4. Add one check that would catch a missing entry point.

## ✅ Knowledge Check

1. Why is a release build different from a development folder?
2. What can go wrong if a build depends on an absolute path?
3. Why should debug logs be reviewed before distribution?
4. What is one advantage of a smoke test over manual clicking?

## 🔑 Answer-Key Pointers

```text
CHECK 1
BEGIN
  CONSIDER: player-facing artifact, intentional contents, repeatable launch
END

CHECK 2
BEGIN
  CONSIDER: different machine, privacy, broken file lookup
END

CHECK 3
BEGIN
  CONSIDER: secrets, personal paths, noisy output, player trust
END

CHECK 4
BEGIN
  CONSIDER: quick verification, repeatability, CI-ready habit
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: Software Packaging and Distribution](https://docs.python.org/3.14/library/distribution.html)
- [Python Packaging User Guide: Packaging Python Projects](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Official Python 3.14 documentation: venv](https://docs.python.org/3.14/library/venv.html)

## 🧭 Takeaways

- A release is a planned artifact, not a copied workspace.
- Packaging work protects players from missing files and unclear launch steps.
- Good release habits include validation, smoke checks, and privacy-aware reports.
