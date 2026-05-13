# Project Structure, Config, and Command Surface

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Design a simple project structure for a DevOps toolkit.
- Load local JSON configuration safely.
- Build a small command surface with `argparse`.
- Keep command parsing separate from operational logic.

## 🧠 Layman Explanation

A command-line tool is easier to trust when its rooms are labeled. Configuration loading belongs in one place. Report writing belongs in another. Tests should know where to find each part.

The command surface is the front door: the flags and subcommands an operator sees. The project structure is the floor plan behind that door.

> Key mental model: a CLI should be thin; the important logic should live in functions that tests can call directly.

## 🌍 Why This Matters

DevOps tools often begin as one large script. That feels fast until the script needs tests, new commands, or safer validation. A small structure helps reviewers understand the project and helps future you change one part without breaking everything else.

For the capstone, use a structure like this:

```text
cloud_ops_toolkit/
  __init__.py
  cli.py
  config.py
  collectors.py
  reports.py
  evidence.py
tests/
fixtures/
README.md
```

## 📚 Concept Walkthrough

| Part | Responsibility | Avoid |
|---|---|---|
| `cli.py` | Parse arguments and call functions | Business logic hidden in parser setup |
| `config.py` | Load and validate run settings | Reading environment secrets silently |
| `collectors.py` | Read local fixtures | Live cloud mutation |
| `reports.py` | Render JSON and Markdown | Mixing formatting with file scanning |
| `evidence.py` | Redact and bundle outputs | Packaging raw secrets |

## 💻 Code Example

```python
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ToolkitConfig:
    environment: str
    service_name: str
    timeout_seconds: int
    max_resources: int


def load_config(path: Path) -> ToolkitConfig:
    payload = json.loads(path.read_text(encoding="utf-8"))
    config = ToolkitConfig(
        environment=str(payload.get("environment", "")),
        service_name=str(payload.get("service_name", "")),
        timeout_seconds=int(payload.get("timeout_seconds", 0)),
        max_resources=int(payload.get("max_resources", 0)),
    )
    errors = validate_config(config)
    if errors:
        raise ValueError("; ".join(errors))
    return config


def validate_config(config: ToolkitConfig) -> list[str]:
    errors: list[str] = []
    if config.environment not in {"dev", "staging", "prod-preview"}:
        errors.append("unknown environment")
    if not config.service_name.replace("-", "").isalnum():
        errors.append("service name must use letters, numbers, and hyphens")
    if config.timeout_seconds < 1 or config.timeout_seconds > 120:
        errors.append("timeout must be between 1 and 120 seconds")
    if config.max_resources < 1 or config.max_resources > 500:
        errors.append("max_resources must be between 1 and 500")
    return errors


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cloud-ops-toolkit",
        description="Review local cloud operations fixtures and write reports.",
        suggest_on_error=True,
    )
    parser.add_argument("command", choices=["check-config"])
    parser.add_argument("--config", required=True, help="Path to local JSON config.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "check-config":
        config = load_config(Path(args.config))
        print(f"config ok: {config.service_name} in {config.environment}")
        return 0
    raise ValueError(f"unsupported command: {args.command}")


if __name__ == "__main__":
    sample_dir = Path(".verification-temp/month12-lesson02")
    sample_dir.mkdir(parents=True, exist_ok=True)
    sample_config = sample_dir / "config.json"
    sample_config.write_text(
        json.dumps({
            "environment": "staging",
            "service_name": "orders-api",
            "timeout_seconds": 30,
            "max_resources": 100,
        }),
        encoding="utf-8",
    )
    raise SystemExit(main(["check-config", "--config", str(sample_config)]))
```

Python 3.14 adds `suggest_on_error` to `argparse.ArgumentParser`, which can make beginner-friendly CLIs more forgiving when users mistype choices. Keep that help feature separate from your validation rules.

## ⚠️ Common Mistakes

- Putting JSON loading, reporting, cloud collection, and CLI parsing in one function.
- Using environment variables for fake secrets when a local fixture would be safer for practice.
- Accepting unlimited resource counts.
- Treating `argparse` type conversion as full validation.
- Printing raw config paths or private service names in public portfolio screenshots.

## 💡 Reminder

Parser code should decide what command was requested. Normal Python functions should decide whether the work is safe and correct.

## 🧼 Clean-Code Lens

- Keep config data immutable with `frozen=True`.
- Convert raw JSON values at the boundary.
- Validate all fields before returning the config.
- Use explicit command choices.
- Return exit codes from `main()`.

## 🧪 Practice Tasks

1. Add a `report_format` field that accepts only `json`, `markdown`, or `both`.
2. Add a `--quiet` flag without changing `load_config()`.
3. Write a test that passes a misspelled environment and expects `ValueError`.
4. Split the example into `config.py` and `cli.py`.
5. Add help text for each CLI argument.

## ✅ Knowledge Check

1. Why should CLI parsing stay thin?
2. Which function turns raw JSON into a typed config object?
3. Why is `max_resources` part of configuration?
4. What does `choices=["check-config"]` protect?
5. Why is `argparse` not a replacement for domain validation?

## 🔑 Answer-Key Pointers

```text
QUESTIONS
BEGIN
  CONSIDER: thin CLI, load_config, bounded scans, explicit choices
  WATCH: parser constraints do not validate every business rule
END
```

## 🔗 Resources

- [Official Python 3.14 documentation: argparse](https://docs.python.org/3.14/library/argparse.html)
- [Official Python 3.14 documentation: json](https://docs.python.org/3.14/library/json.html)
- [Official Python 3.14 documentation: dataclasses](https://docs.python.org/3.14/library/dataclasses.html)
- [Packaging Python Projects: project structure concepts](https://packaging.python.org/en/latest/tutorials/packaging-projects/)

## 🧭 Takeaways

- Project structure is part of the portfolio signal.
- A thin CLI is easier to test and maintain.
- Configuration validation is an operational safety feature.
