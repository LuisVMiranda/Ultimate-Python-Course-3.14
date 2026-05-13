from __future__ import annotations

import json
import os
import shutil
from dataclasses import asdict, dataclass
from pathlib import Path


SENSITIVE_WORDS = ("TOKEN", "KEY", "SECRET", "PASSWORD", "CREDENTIAL")


@dataclass(frozen=True)
class EnvironmentFact:
    name: str
    status: str
    display_value: str


def redact_environment_value(name: str, value: str | None) -> EnvironmentFact:
    if value is None:
        return EnvironmentFact(name=name, status="missing", display_value="<missing>")
    upper_name = name.upper()
    if any(word in upper_name for word in SENSITIVE_WORDS):
        return EnvironmentFact(name=name, status="redacted", display_value="<redacted>")
    if name.upper() in {"PATH"}:
        return EnvironmentFact(name=name, status="present", display_value="<present>")
    return EnvironmentFact(name=name, status="present", display_value=value[:40])


def collect_shell_context(required_tools: tuple[str, ...]) -> dict[str, object]:
    shell_name = Path(os.environ.get("SHELL") or os.environ.get("COMSPEC") or "").name
    tool_status = {tool: shutil.which(tool) is not None for tool in required_tools}
    facts = [
        redact_environment_value("PATH", os.environ.get("PATH")),
        redact_environment_value("CI", os.environ.get("CI")),
        redact_environment_value("API_TOKEN", os.environ.get("API_TOKEN")),
    ]
    return {
        "working_directory": Path.cwd().name or str(Path.cwd()),
        "shell": shell_name or "<unknown>",
        "tools": tool_status,
        "environment": [asdict(fact) for fact in facts],
    }


def main() -> None:
    report = collect_shell_context(("python", "git"))
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
