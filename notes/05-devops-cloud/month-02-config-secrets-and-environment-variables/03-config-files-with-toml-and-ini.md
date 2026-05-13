# Config Files With TOML And INI

## 🎯 Learning Outcomes

By the end of this lesson, you will be able to:

- Explain when a config file is clearer than environment-only settings.
- Parse small TOML and INI examples with the Python standard library.
- Merge config-file values with defaults.
- Keep secrets out of committed config files.
- Describe the tradeoff between human-readable files and deployment overrides.

## 🧠 Layman Explanation

A config file is a written checklist. Instead of setting many process variables one by one, the team writes a small file that groups related settings.

The file is convenient because humans can review it. It is risky when people put passwords in it and commit it to source control.

> Key mental model: config files are good for shared non-secret settings, not for hiding secrets.

## 🌍 Why This Matters

DevOps work often uses layered configuration. A default lives in code, a file describes the environment, and environment variables override the final few values during deployment.

Python 3.14 includes `tomllib` for reading TOML and `configparser` for INI-style files. Both are useful for teaching durable parsing concepts before learners meet framework-specific config systems.

## 📚 Concept Walkthrough

| Format | Strength | Common Use |
|---|---|---|
| TOML | Clear typed values and nested tables | app config, tool config, `pyproject.toml` concepts |
| INI | Simple sections and strings | older tools, service files, small operational configs |
| Environment | Easy deployment override | port, region, secret reference |
| CLI flag | One-off operator choice | `--config settings.toml` |

Layering order usually goes from broad to specific:

| Layer | Example | Wins Over |
|---|---|---|
| Code defaults | `port=8080` | nothing |
| Config file | `port=9000` | defaults |
| Environment override | `APP_PORT=9100` | config file and defaults |

## 💻 Code Example

```python
from __future__ import annotations

import configparser
import tomllib
from dataclasses import dataclass, replace
from typing import Any, Mapping


@dataclass(frozen=True)
class FileConfig:
    service_name: str = "inventory-api"
    port: int = 8080
    log_level: str = "INFO"


def from_toml_text(text: str, base: FileConfig = FileConfig()) -> FileConfig:
    parsed: dict[str, Any] = tomllib.loads(text)
    service = parsed.get("service", {})
    return replace(
        base,
        service_name=str(service.get("name", base.service_name)),
        port=int(service.get("port", base.port)),
        log_level=str(service.get("log_level", base.log_level)).upper(),
    )


def from_ini_text(text: str, base: FileConfig = FileConfig()) -> FileConfig:
    parser = configparser.ConfigParser()
    parser.read_string(text)
    section: Mapping[str, str] = parser["service"] if parser.has_section("service") else {}
    return replace(
        base,
        service_name=section.get("name", base.service_name),
        port=int(section.get("port", str(base.port))),
        log_level=section.get("log_level", base.log_level).upper(),
    )


if __name__ == "__main__":
    toml_config = """
    [service]
    name = "billing-worker"
    port = 9000
    log_level = "debug"
    """

    ini_config = """
    [service]
    name = reporting-worker
    port = 9100
    log_level = warning
    """

    print(from_toml_text(toml_config))
    print(from_ini_text(ini_config))
```

This example parses strings so it can run anywhere. Real programs usually read the text from a path passed by a CLI flag or deployment system.

## ⚠️ Common Mistakes

- Putting real passwords in `settings.toml` and committing the file.
- Assuming INI values already have the right type.
- Letting config-file values silently override emergency environment settings.
- Allowing unknown file paths from untrusted users.
- Using a format because it is trendy instead of because the team can operate it safely.

## 💡 Reminder

Config files are excellent for reviewable non-secret settings. Secrets need a stronger boundary.

## 🧼 Clean-Code Lens

- Keep parsing separate from validation.
- Convert file values into a typed config object.
- Keep file examples small enough for operators to review.
- Document the precedence order.
- Treat config-file paths as inputs, especially in automation tools.

## 🧪 Practice Tasks

1. Add a `region` field to `FileConfig`.
2. Add a TOML `[limits]` section with `timeout_seconds`.
3. Add an INI example that omits `log_level` and confirm the default remains.
4. Write a comment explaining why secrets are not in either sample file.
5. Describe which layer should win when TOML and `APP_PORT` disagree.

## ✅ Knowledge Check

1. When is a config file easier to manage than many environment variables?
2. Why does INI parsing usually require manual type conversion?
3. Why should secret values not be committed in config files?
4. What is configuration precedence?
5. Why should parsing and validation be separate steps?

## 🔑 Answer-Key Pointers

```text
TASKS
BEGIN
  CONSIDER: TOML, INI, defaults, override order, non-secret settings
  WATCH: committed secrets, unknown paths, silent type assumptions
  REVIEW: parse first, validate next, apply environment overrides last
END
```

## 🔗 Resources

- [Official Python 3.14 `tomllib` documentation](https://docs.python.org/3.14/library/tomllib.html)
- [Official Python 3.14 `configparser` documentation](https://docs.python.org/3.14/library/configparser.html)
- [Official Python 3.14 `pathlib` documentation](https://docs.python.org/3.14/library/pathlib.html)

## 🧭 Takeaways

- TOML and INI files help teams review non-secret settings.
- Every config value still needs conversion and validation.
- A clear precedence order prevents surprise behavior during deployment.
