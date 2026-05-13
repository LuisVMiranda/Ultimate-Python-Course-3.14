# Examples That Match Package Behavior

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain why README examples must match real package behavior.
- Design examples around stable inputs and predictable outputs.
- Check documented commands against declared CLI names.
- Avoid examples that overpromise features the package does not have.

## 🧠 Layman Explanation

A README example is like a menu photo. If the real meal looks completely different, the customer loses trust. Package examples work the same way: they should show what the tool actually does.

> Key mental model: every example is a tiny contract between the documentation and the code.

For packaging, this matters because examples often show the public interface: import names, CLI commands, file paths, and output shape.

## 🌍 Why This Matters

In professional projects, examples become support evidence. Users copy them into terminals, teammates paste them into issue reports, and reviewers use them to judge whether a release is ready. If examples drift from package behavior, the README becomes a source of bugs.

The fix is not complicated: keep examples small, use fictional sample data, and validate that command names match metadata.

## 📚 Concept Walkthrough

| Example Type | What It Proves | Drift Risk |
|---|---|---|
| CLI command | Console script name and argument shape | Command renamed in metadata |
| Import example | Public module name and callable shape | Distribution name confused with import name |
| File example | Supported input path and format | Missing sample file or real private data |
| Output example | Expected result shape | Code changes but docs stay stale |

## 💻 Code Example

This script compares documented CLI commands with `[project.scripts]` from `pyproject.toml`.

```python
from pathlib import Path
import json
import re
import tomllib


FENCE = "`" * 3
COMMAND_BLOCK_PATTERN = re.compile(rf"{FENCE}console\n(?P<body>.*?){FENCE}", re.DOTALL)


def create_demo_project(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / "pyproject.toml").write_text(
        "[project]\n"
        "name = 'ledger-tools'\n"
        "version = '0.7.0'\n\n"
        "[project.scripts]\n"
        "ledger-tools = 'ledger_tools.cli:main'\n",
        encoding="utf-8",
    )
    (root / "README.md").write_text(
        "# Ledger Tools\n\n"
        "## Quickstart\n\n"
        f"{FENCE}console\n"
        "ledger-tools review examples/sample-ledger.csv\n"
        f"{FENCE}\n",
        encoding="utf-8",
    )


def read_script_names(pyproject_path: Path) -> set[str]:
    data = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    scripts = data.get("project", {}).get("scripts", {})
    if not isinstance(scripts, dict):
        return set()
    return {name for name in scripts if isinstance(name, str)}


def read_documented_command_names(readme_path: Path) -> set[str]:
    text = readme_path.read_text(encoding="utf-8")
    names: set[str] = set()
    for match in COMMAND_BLOCK_PATTERN.finditer(text):
        for line in match.group("body").splitlines():
            parts = line.strip().split()
            if parts:
                names.add(parts[0])
    return names


def compare_readme_to_scripts(root: Path) -> dict[str, object]:
    script_names = read_script_names(root / "pyproject.toml")
    documented_names = read_documented_command_names(root / "README.md")
    return {
        "script_names": sorted(script_names),
        "documented_names": sorted(documented_names),
        "undocumented_scripts": sorted(script_names - documented_names),
        "unknown_documented_commands": sorted(documented_names - script_names),
        "ready_for_example_review": documented_names <= script_names and bool(documented_names),
    }


def main() -> None:
    root = Path("generated/month07-example-match")
    create_demo_project(root)
    print(json.dumps(compare_readme_to_scripts(root), indent=2))


if __name__ == "__main__":
    main()
```

This check does not prove the command runs. It proves the README is talking about a command the package metadata actually declares.

## ⚠️ Common Mistakes

- Documenting `ledger_tools` as a terminal command when the script name is `ledger-tools`.
- Confusing the distribution package name with the import package name.
- Showing output that the current version no longer produces.
- Using real production files in examples.
- Hiding important flags in prose instead of showing them in the command.

## 💡 Reminder

If the public interface changes, update the examples in the same release.

## 🧼 Clean-Code Lens

- Read metadata with `tomllib` instead of fragile line scanning.
- Compare sets when checking documented names.
- Keep validation output sorted for deterministic reports.
- Treat README examples as part of release evidence.
- Avoid real customer files, secrets, and live service dependencies.

## 🧪 Practice Tasks

1. Add a second script name to `pyproject.toml` and update the README.
2. Intentionally document `ledger_tools` instead of `ledger-tools` and inspect the report.
3. Add a check that a README mentions `examples/sample-ledger.csv`.
4. Write an import example for `from ledger_tools.reports import summarize`.

## ✅ Knowledge Check

1. Why should examples match package metadata?
2. What is the difference between a distribution name and a console script name?
3. Why should output examples be kept small?
4. Why should sample files be fictional?
5. What does this script not prove yet?

## 🔑 Answer-Key Pointers

```text
QUESTION 1
BEGIN
  CONSIDER: trust, copy-paste use, release evidence
END

QUESTION 2
BEGIN
  CONSIDER: project metadata name, installed command, [project.scripts]
END

QUESTION 3
BEGIN
  CONSIDER: readability, drift, expected result
END

QUESTION 4
BEGIN
  CONSIDER: privacy, reproducibility, support safety
END

QUESTION 5
BEGIN
  CONSIDER: no install, no execution, metadata consistency only
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: tomllib](https://docs.python.org/3.14/library/tomllib.html)
- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Python Packaging User Guide: pyproject.toml specification](https://packaging.python.org/en/latest/specifications/pyproject-toml/)
- [Python Packaging User Guide: Entry points specification](https://packaging.python.org/en/latest/specifications/entry-points/)

## 🧭 Takeaways

- README examples should describe interfaces the package actually exposes.
- Metadata checks catch documentation drift before users do.
- Example validation is one release gate, not a replacement for install tests.
