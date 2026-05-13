from __future__ import annotations

import json
import platform
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class InterpreterReport:
    version: str
    implementation: str
    executable: str
    prefix: str
    base_prefix: str
    virtual_environment_active: bool
    startup_argument_count: int


def display_path(path_text: str) -> str:
    path = Path(path_text)
    if not path_text:
        return "<empty>"
    return f".../{path.name}"


def build_interpreter_report(argv: list[str]) -> InterpreterReport:
    return InterpreterReport(
        version=platform.python_version(),
        implementation=platform.python_implementation(),
        executable=display_path(sys.executable),
        prefix=display_path(sys.prefix),
        base_prefix=display_path(sys.base_prefix),
        virtual_environment_active=sys.prefix != sys.base_prefix,
        startup_argument_count=len(argv),
    )


def main() -> None:
    report = build_interpreter_report(sys.argv)
    print(json.dumps(asdict(report), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
